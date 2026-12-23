"""State-machine models of scripts: loading, validation, and `ModelCase`, which runs every transition.

A model is `models/<name>.json`. `load_model` reads it by hand (stdlib only) and rejects any key it does
not know, any missing required key, and any model that is not total: every (state, input) pair is covered by
exactly one transition or one `impossible` entry, and every state is reachable from `initial`.

A test class subclasses `ModelCase`, sets `MODEL`, and defines `state_<id>`, `is_<id>` for each state
and `input_<id>` for each input (a `-` in an id is `_` in the method name). One test per transition and
impl is generated, except that a transition's optional `impls` list (`sh`, `py`) limits its tests to the
impls it names; totality and reachability count every transition either way. `py` runs `<SCRIPTS_DIR>/<py name>.py` and exists only when that file does; `sh` runs
the live `<SCRIPTS_DIR>/<name>.sh` while it exists, else the copy at the model's `origin.commit` in
`HISTORY_REPO`. `SCRIPTS_DIR`, `MODELS_DIR`, and `HISTORY_REPO` may be overridden by a subclass. Before each
run a subclass may override `run_path(impl, path)` to run another file than the one named above, for
example a copy of the plugin's scripts that the state builder has altered.
"""
import dataclasses
import importlib.util
import json
import os
import re
import subprocess
from collections import deque

from fixture import PLUGIN_ROOT, TIMEOUT, Scratch, ScratchCase

BASE_COMMIT = "42dbe684f8ce2fb9f6349991b82937d2ef2b260c"
BASE_NAMES = (
    "agent-cap-guard", "agent-foreground-guard", "agent-phase", "allow", "babysit-start", "batch-risk",
    "checkout", "checks-evidence", "ci-wait", "code-repo", "decided", "design-ahead", "discovery",
    "drive-loop", "fold-knowledge", "graph", "init-state", "locate", "lock", "merge-message", "merge",
    "migrate-state", "migration-check", "mutation-items", "next", "pass-context", "pr-comments", "pr",
    "pull-main", "push", "question-bot", "rebase", "required-checks", "retro-gather", "run", "serve",
    "simplify-proof", "stale-body", "state-version", "test-parallel", "tree-record", "upgrade-plan",
)
KINDS = ("one-shot", "stateful", "loop")
IMPLS = ("sh", "py")
ID = re.compile(r"[a-z][a-z0-9-]*")
COMMIT = re.compile(r"[0-9a-f]{7,40}")


class ModelError(Exception):
    pass


@dataclasses.dataclass(frozen=True)
class Transition:
    id: str
    source: str
    input: str
    target: str
    exit: int
    stdout: tuple
    stderr: tuple
    impls: tuple = IMPLS


@dataclasses.dataclass(frozen=True)
class Impossible:
    source: str
    input: str
    why: str


@dataclasses.dataclass(frozen=True)
class Model:
    path: str
    script: str
    origin_path: str
    origin_commit: str
    kind: str
    exits: tuple
    initial: tuple
    states: dict
    inputs: dict
    transitions: tuple
    impossible: tuple


def _fail(path, where, message):
    raise ModelError(f"{path}: {where or '(root)'}: {message}")


def _join(where, key):
    return f"{where}.{key}" if where else key


def _object(path, where, value, required, optional=()):
    if not isinstance(value, dict):
        _fail(path, where, "must be an object")
    for key in value:
        if key not in required and key not in optional:
            _fail(path, _join(where, key), "unknown key")
    for key in required:
        if key not in value:
            _fail(path, _join(where, key), "missing required key")
    return value


def _list(path, where, value):
    if not isinstance(value, list):
        _fail(path, where, "must be a list")
    return value


def _string(path, where, value):
    if not isinstance(value, str) or not value:
        _fail(path, where, "must be a non-empty string")
    return value


def _ident(path, where, value):
    if not ID.fullmatch(_string(path, where, value)):
        _fail(path, where, f"id {value!r} does not match {ID.pattern}")
    return value


def _int(path, where, value):
    if not isinstance(value, int) or isinstance(value, bool):
        _fail(path, where, "must be an integer")
    return value


def _id_map(path, where, value):
    if not isinstance(value, dict) or not value:
        _fail(path, where, "must be a non-empty object of id to meaning")
    for key, meaning in value.items():
        _ident(path, _join(where, key), key)
        _string(path, _join(where, key), meaning)
    return value


def _patterns(path, where, value):
    for n, pattern in enumerate(_list(path, where, value)):
        _string(path, f"{where}[{n}]", pattern)
        try:
            re.compile(pattern.replace("{script}", re.escape("x.py")))
        except re.error as e:
            _fail(path, f"{where}[{n}]", f"regex does not compile: {e}")
    return tuple(value)


def _impls(path, where, value):
    names = _list(path, where, value)
    if not names:
        _fail(path, where, "must name at least one impl")
    for name in names:
        if name not in IMPLS:
            _fail(path, where, f"{name!r} is not one of {', '.join(IMPLS)}")
    if len(set(names)) != len(names):
        _fail(path, where, "names an impl twice")
    return tuple(names)


def _transition(path, where, raw, states, inputs, exits):
    t = _object(path, where, raw, ("id", "from", "input", "to", "exit", "stdout", "stderr"), ("impls",))
    tid = _ident(path, f"{where}.id", t["id"])
    source = _string(path, f"{where}.from", t["from"])
    if source != "*" and source not in states:
        _fail(path, f"{where}.from", f"transition {tid!r}: {source!r} names no state")
    name = _string(path, f"{where}.input", t["input"])
    if name not in inputs:
        _fail(path, f"{where}.input", f"transition {tid!r}: {name!r} names no input")
    target = _string(path, f"{where}.to", t["to"])
    if target != "=" and target not in states:
        _fail(path, f"{where}.to", f"transition {tid!r}: {target!r} names no state")
    code = _int(path, f"{where}.exit", t["exit"])
    if code not in exits:
        _fail(path, f"{where}.exit", f"transition {tid!r}: exit {code} is not in exits")
    impls = _impls(path, f"{where}.impls", t["impls"]) if "impls" in t else IMPLS
    return Transition(tid, source, name, target, code, _patterns(path, f"{where}.stdout", t["stdout"]),
                      _patterns(path, f"{where}.stderr", t["stderr"]), impls)


def _impossible(path, where, raw, states, inputs):
    entry = _object(path, where, raw, ("from", "input", "why"))
    source = _string(path, f"{where}.from", entry["from"])
    if source != "*" and source not in states:
        _fail(path, f"{where}.from", f"{source!r} names no state")
    name = _string(path, f"{where}.input", entry["input"])
    if name != "*" and name not in inputs:
        _fail(path, f"{where}.input", f"{name!r} names no input")
    return Impossible(source, name, _string(path, f"{where}.why", entry["why"]))


def _check_total(path, states, inputs, transitions, impossible):
    for state in states:
        for name in inputs:
            covers = [f"transition {t.id!r}" for t in transitions
                      if t.input == name and t.source in (state, "*")]
            covers += [f"impossible[{n}]" for n, e in enumerate(impossible)
                       if e.input in (name, "*") and e.source in (state, "*")]
            if not covers:
                _fail(path, "transitions", f"pair ({state}, {name}) is covered by no transition or impossible entry")
            if len(covers) > 1:
                _fail(path, "transitions", f"pair ({state}, {name}) is covered {len(covers)} times: "
                      + ", ".join(covers))


def _check_reachable(path, states, initial, transitions):
    seen = set(initial)
    queue = deque(initial)
    while queue:
        state = queue.popleft()
        for t in transitions:
            if t.source in (state, "*"):
                target = state if t.target == "=" else t.target
                if target not in seen:
                    seen.add(target)
                    queue.append(target)
    lost = [state for state in states if state not in seen]
    if lost:
        _fail(path, "states", f"not reachable from initial: {', '.join(lost)}")


def load_model(path):
    path = os.fspath(path)
    try:
        with open(path) as f:
            data = json.load(f)
    except (OSError, ValueError) as e:
        raise ModelError(f"{path}: cannot read model: {e}") from e
    top = _object(path, "", data, ("script", "origin", "kind", "exits", "initial", "states", "inputs",
                                   "transitions"), ("impossible",))
    script = _ident(path, "script", top["script"])
    origin = _object(path, "origin", top["origin"], ("path", "commit"))
    origin_path = _string(path, "origin.path", origin["path"])
    commit = _string(path, "origin.commit", origin["commit"])
    if not COMMIT.fullmatch(commit):
        _fail(path, "origin.commit", f"{commit!r} is not 7 to 40 lowercase hex digits")
    kind = _string(path, "kind", top["kind"])
    if kind not in KINDS:
        _fail(path, "kind", f"{kind!r} is not one of {', '.join(KINDS)}")
    exits = tuple(_int(path, f"exits[{n}]", code) for n, code in enumerate(_list(path, "exits", top["exits"])))
    states = _id_map(path, "states", top["states"])
    inputs = _id_map(path, "inputs", top["inputs"])
    initial = tuple(_string(path, f"initial[{n}]", s) for n, s in enumerate(_list(path, "initial", top["initial"])))
    if not initial:
        _fail(path, "initial", "must name at least one state")
    for state in initial:
        if state not in states:
            _fail(path, "initial", f"{state!r} names no state")
    transitions = []
    for n, raw in enumerate(_list(path, "transitions", top["transitions"])):
        t = _transition(path, f"transitions[{n}]", raw, states, inputs, exits)
        if any(t.id == other.id for other in transitions):
            _fail(path, f"transitions[{n}].id", f"duplicate transition id {t.id!r}")
        transitions.append(t)
    for code in exits:
        if not any(t.exit == code for t in transitions):
            _fail(path, "exits", f"exit code {code} is used by no transition")
    impossible = [_impossible(path, f"impossible[{n}]", raw, states, inputs)
                  for n, raw in enumerate(_list(path, "impossible", top.get("impossible", [])))]
    _check_total(path, states, inputs, transitions, impossible)
    _check_reachable(path, states, initial, transitions)
    return Model(path, script, origin_path, commit, kind, exits, initial, states, inputs,
                 tuple(transitions), tuple(impossible))


def stream_problem(patterns, text, script):
    """None when the lines of `text` match `patterns` pairwise in order; else what differs. `{script}`
    in a pattern stands for the escaped file name `script`."""
    lines = text.splitlines()
    expanded = [pattern.replace("{script}", re.escape(script)) for pattern in patterns]
    if len(lines) != len(expanded):
        return f"expected {len(expanded)} line(s), got {len(lines)}: {lines!r}"
    for n, (pattern, line) in enumerate(zip(expanded, lines), 1):
        if not re.search(pattern, line):
            return f"line {n} {line!r} does not match {pattern!r}"
    return None


def py_name(name, scripts_dir):
    """The base name of the `.py` port of `name`: `RENAMES` of `<scripts_dir>/plugin.py` when it exists."""
    plugin = os.path.join(scripts_dir, "plugin.py")
    if not os.path.isfile(plugin):
        return name
    spec = importlib.util.spec_from_file_location("_cf_model_plugin", plugin)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.RENAMES.get(name, name)


def missing_models(names, plugin_root):
    """The names whose `scripts/<name>.sh` is gone from `plugin_root` and that have no model file."""
    return [name for name in names
            if not os.path.isfile(os.path.join(plugin_root, "scripts", name + ".sh"))
            and not os.path.isfile(os.path.join(plugin_root, "tests", "acceptance", "models", name + ".json"))]


def in_history(repo, commit):
    done = subprocess.run(["git", "-C", repo, "cat-file", "-e", commit + "^{commit}"], capture_output=True,
                          timeout=TIMEOUT)
    return done.returncode == 0


def require_history(test, repo, commit):
    """Skips `test` when `commit` is not in the history of `repo`; fails it under CI=true."""
    if in_history(repo, commit):
        return
    message = f"commit {commit} is not in the history of {repo}"
    if os.environ.get("CI") == "true":
        test.fail(message)
    test.skipTest(message)


def _method(kind, ident):
    return f"{kind}_{ident.replace('-', '_')}"


def _require_methods(cls, model):
    wanted = [_method(kind, s) for s in model.states for kind in ("state", "is")]
    wanted += [_method("input", i) for i in model.inputs]
    missing = [name for name in wanted if not callable(getattr(cls, name, None))]
    if missing:
        raise ModelError(f"{model.path}: {cls.__name__} lacks {', '.join(missing)}")


def _generate(cls):
    model = load_model(os.path.join(cls.MODELS_DIR, cls.MODEL + ".json"))
    _require_methods(cls, model)
    cls.MODEL_DATA = model
    impls = [("sh", None)]
    py_path = os.path.join(cls.SCRIPTS_DIR, py_name(model.script, cls.SCRIPTS_DIR) + ".py")
    if os.path.isfile(py_path):
        impls.append(("py", py_path))
    for t in model.transitions:
        for impl, path in impls:
            if impl in t.impls:
                setattr(cls, _method(f"test_{impl}", t.id), _make_test(t, impl, path))


def _make_test(transition, impl, path):
    def test(self):
        self._run_transition(transition, impl, path or self._sh_path())
    return test


class ModelCase(ScratchCase):
    MODEL = None
    SCRIPTS_DIR = os.path.join(PLUGIN_ROOT, "scripts")
    MODELS_DIR = os.path.join(PLUGIN_ROOT, "tests", "acceptance", "models")
    HISTORY_REPO = PLUGIN_ROOT

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        if cls.__dict__.get("MODEL") is not None:
            _generate(cls)

    def setUp(self):
        self.s = None

    def _fresh_scratch(self):
        self.s = Scratch(self.with_state)
        self.addCleanup(self.s.cleanup)

    def _sh_path(self):
        model = self.MODEL_DATA
        live = os.path.join(self.SCRIPTS_DIR, model.script + ".sh")
        if os.path.isfile(live):
            return live
        require_history(self, self.HISTORY_REPO, model.origin_commit)
        old = Scratch.old_scripts(model.origin_commit, self.HISTORY_REPO)
        return os.path.join(old, "scripts", model.script + ".sh")

    def run_path(self, impl, path):
        """The file to run for `impl` ("sh" or "py"), called once per state after its builder and input
        method ran; `path` is the default. A subclass overrides it to run a file its builder wrote."""
        return path

    def _call(self, name, *args):
        try:
            return getattr(self, name)(*args)
        except Exception as e:
            raise RuntimeError(f"{name} raised {type(e).__name__}: {e}") from e

    def _input(self, name):
        result = self._call(name)
        if not (isinstance(result, (tuple, list)) and len(result) == 2 and isinstance(result[1], dict)
                and set(result[1]) <= {"env", "stdin"}):
            raise RuntimeError(f"{name} must return (argv, options) with options keys env and stdin, "
                               f"got {result!r}")
        return result

    def _run_transition(self, t, impl, path):
        model = self.MODEL_DATA
        for state in (model.states if t.source == "*" else [t.source]):
            with self.subTest(state=state):
                self._fresh_scratch()
                self._call(_method("state", state))
                if not self._call(_method("is", state)):
                    self.fail(f"{_method('is', state)} is false after {_method('state', state)}")
                argv, options = self._input(_method("input", t.input))
                run = self.run_path(impl, path)
                done = self.s.run(run, *argv, impl=impl, env=options.get("env"),
                                  input=options.get("stdin") or "")
                self.assertEqual(done.returncode, t.exit, f"exit code; stderr: {done.stderr!r}")
                for stream, patterns in (("stdout", t.stdout), ("stderr", t.stderr)):
                    problem = stream_problem(patterns, getattr(done, stream), os.path.basename(run))
                    if problem:
                        self.fail(f"{stream}: {problem}")
                self._assert_state_after(state if t.target == "=" else t.target)

    def _assert_state_after(self, expected):
        true = [s for s in self.MODEL_DATA.states if self._call(_method("is", s))]
        if expected not in true:
            self.fail(f"{_method('is', expected)} is false after the input; true: {true}")
        if true != [expected]:
            self.fail(f"states are not disjoint: {true} are all true")

import copy
import glob
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock

from fixture import PLUGIN_ROOT, TIMEOUT
from modelcheck import (BASE_COMMIT, BASE_NAMES, ModelCase, ModelError, load_model, missing_models,
                        py_name, require_history, stream_problem)

MODELS = os.path.join(PLUGIN_ROOT, "tests", "acceptance", "models")
TOY_TRANSITIONS = 7

BASE = {
    "script": "demo",
    "origin": {"path": "scripts/demo.sh", "commit": "a" * 40},
    "kind": "stateful",
    "exits": [0, 2],
    "initial": ["idle"],
    "states": {"idle": "nothing runs", "busy": "a job runs"},
    "inputs": {"start": "start", "stop": "stop", "bad": "no arguments"},
    "transitions": [
        {"id": "start-idle", "from": "idle", "input": "start", "to": "busy", "exit": 0,
         "stdout": ["^ok$"], "stderr": []},
        {"id": "stop-any", "from": "*", "input": "stop", "to": "idle", "exit": 0, "stdout": [], "stderr": []},
        {"id": "bad-any", "from": "*", "input": "bad", "to": "=", "exit": 2, "stdout": [],
         "stderr": ["^usage: {script}$"]},
    ],
    "impossible": [{"from": "busy", "input": "start", "why": "the second start is refused elsewhere"}],
}


def with_kill_edge(m):
    m["states"]["dead"] = "killed"
    m["inputs"]["kill"] = "kill"
    m["transitions"].append({"id": "kill-any", "from": "*", "input": "kill", "to": "dead", "exit": 0,
                             "stdout": [], "stderr": []})
    m["impossible"].append({"from": "dead", "input": "start", "why": "nothing starts after a kill"})


def with_lost_state(m):
    m["states"]["lost"] = "nothing leads here"
    m["impossible"].append({"from": "lost", "input": "start", "why": "never entered"})


def add_transition(m, **fields):
    m["transitions"].append({"id": "extra", "from": "idle", "input": "stop", "to": "idle", "exit": 0,
                             "stdout": [], "stderr": [], **fields})


def put(path, key, value):
    def apply(m):
        node = m
        for step in path:
            node = node[step]
        node[key] = value
    return apply


def drop(path, key):
    def apply(m):
        node = m
        for step in path:
            node = node[step]
        del node[key]
    return apply


BAD_MODELS = [
    ("unknown key", put([], "extra", 1), "extra: unknown key"),
    ("unknown origin key", put(["origin"], "extra", 1), "origin.extra: unknown key"),
    ("unknown transition key", put(["transitions", 0], "extra", 1), "transitions[0].extra: unknown key"),
    ("impls not a list", put(["transitions", 0], "impls", "py"), "transitions[0].impls: must be a list"),
    ("impls empty", put(["transitions", 0], "impls", []), "transitions[0].impls: must name at least one impl"),
    ("impls unknown name", put(["transitions", 0], "impls", ["bash"]), "transitions[0].impls: 'bash' is not one of"),
    ("impls repeated name", put(["transitions", 0], "impls", ["py", "py"]), "transitions[0].impls: names an impl twice"),
    ("missing key", drop([], "kind"), "kind: missing required key"),
    ("missing transition key", drop(["transitions", 1], "exit"), "transitions[1].exit: missing required key"),
    ("wrong type", put([], "exits", "0"), "exits: must be a list"),
    ("bool exit", put(["transitions", 0], "exit", True), "transitions[0].exit: must be an integer"),
    ("stdout not a list", put(["transitions", 0], "stdout", "x"), "transitions[0].stdout: must be a list"),
    ("kind outside the enum", put([], "kind", "daemon"), "kind: 'daemon' is not one of"),
    ("bad state id", put(["states"], "Idle", "x"), "states.Idle: id 'Idle' does not match"),
    ("bad input id", put(["inputs"], "Go", "x"), "inputs.Go: id 'Go' does not match"),
    ("bad transition id", put(["transitions", 0], "id", "Start"), "transitions[0].id: id 'Start' does not match"),
    ("bad script id", put([], "script", "Demo"), "script: id 'Demo' does not match"),
    ("bad commit", put(["origin"], "commit", "main"), "origin.commit: 'main' is not 7 to 40"),
    ("empty states", put([], "states", {}), "states: must be a non-empty object"),
    ("empty inputs", put([], "inputs", {}), "inputs: must be a non-empty object"),
    ("empty initial", put([], "initial", []), "initial: must name at least one state"),
    ("initial not in states", put([], "initial", ["ghost"]), "initial: 'ghost' names no state"),
    ("duplicate transition id", put(["transitions", 1], "id", "start-idle"), "transitions[1].id: duplicate transition id 'start-idle'"),
    ("from names nothing", put(["transitions", 0], "from", "ghost"), "transitions[0].from: transition 'start-idle': 'ghost' names no state"),
    ("to names nothing", put(["transitions", 0], "to", "ghost"), "transitions[0].to: transition 'start-idle': 'ghost' names no state"),
    ("input names nothing", put(["transitions", 0], "input", "ghost"), "transitions[0].input: transition 'start-idle': 'ghost' names no input"),
    ("exit outside exits", put(["transitions", 0], "exit", 3), "transition 'start-idle': exit 3 is not in exits"),
    ("exit no transition uses", lambda m: m["exits"].append(5), "exits: exit code 5 is used by no transition"),
    ("regex does not compile", put(["transitions", 0], "stdout", ["("]), "transitions[0].stdout[0]: regex does not compile"),
    ("empty why", put(["impossible", 0], "why", ""), "impossible[0].why: must be a non-empty string"),
    ("pair covered by a state and a star", lambda m: add_transition(m), "pair (idle, stop) is covered 2 times"),
    ("pair covered by two states", lambda m: add_transition(m, input="start", to="busy"), "pair (idle, start) is covered 2 times"),
    ("pair covered by a transition and impossible", lambda m: add_transition(m, **{"from": "busy", "input": "start"}),
     "pair (busy, start) is covered 2 times"),
    ("pair not covered", put([], "impossible", []), "pair (busy, start) is covered by no transition"),
    ("state with no inbound edge", with_lost_state, "states: not reachable from initial: lost"),
]


class TempCase(unittest.TestCase):
    def tmp(self):
        d = tempfile.mkdtemp(prefix="cf-modelcheck-")
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        return d

    def write_model(self, data):
        path = os.path.join(self.tmp(), "demo.json")
        with open(path, "w") as f:
            json.dump(data, f)
        return path


class LoadModelTest(TempCase):
    def test_a_valid_model_loads(self):
        model = load_model(self.write_model(BASE))
        self.assertEqual((model.script, model.initial), ("demo", ("idle",)))
        self.assertEqual([t.id for t in model.transitions], ["start-idle", "stop-any", "bad-any"])

    def test_impls_default_to_both_and_a_listed_value_is_kept(self):
        data = copy.deepcopy(BASE)
        data["transitions"][0]["impls"] = ["py"]
        model = load_model(self.write_model(data))
        self.assertEqual([t.impls for t in model.transitions], [("py",), ("sh", "py"), ("sh", "py")])

    def test_a_state_reached_only_by_a_star_edge_is_accepted(self):
        data = copy.deepcopy(BASE)
        with_kill_edge(data)
        self.assertIn("dead", load_model(self.write_model(data)).states)

    def test_each_rule_raises_model_error_naming_the_file_and_the_key(self):
        for name, mutate, expected in BAD_MODELS:
            with self.subTest(name):
                data = copy.deepcopy(BASE)
                mutate(data)
                path = self.write_model(data)
                with self.assertRaises(ModelError) as caught:
                    load_model(path)
                self.assertIn(path, str(caught.exception))
                self.assertIn(expected, str(caught.exception))

    def test_unreadable_files_raise_model_error_naming_the_file(self):
        bad = os.path.join(self.tmp(), "bad.json")
        with open(bad, "w") as f:
            f.write("{")
        for path in (bad, os.path.join(self.tmp(), "absent.json")):
            with self.subTest(path), self.assertRaises(ModelError) as caught:
                load_model(path)
            self.assertIn(path, str(caught.exception))

    def test_every_shipped_model_loads(self):
        paths = glob.glob(os.path.join(MODELS, "*.json"))
        self.assertIn(os.path.join(MODELS, "toy.json"), paths)
        for path in paths:
            with self.subTest(path):
                load_model(path)


class StreamTest(unittest.TestCase):
    def test_lines_pair_with_patterns_in_order(self):
        rows = [
            ("match", ["^a$", "^b$"], "a\nb\n", "x.py", False),
            ("search not fullmatch", ["a"], "xay\n", "x.py", False),
            ("empty stream", [], "", "x.py", False),
            ("different order", ["^b$", "^a$"], "a\nb\n", "x.py", True),
            ("extra line", ["^a$"], "a\nb\n", "x.py", True),
            ("fewer lines", ["^a$", "^b$"], "a\n", "x.py", True),
            ("empty pattern list with output", [], "x\n", "x.py", True),
            ("script name escaped", ["^script: {script}$"], "script: a+b.py\n", "a+b.py", False),
            ("script name is not a regex", ["^script: {script}$"], "script: aab.py\n", "a+b.py", True),
            ("script dot is literal", ["^script: {script}$"], "script: toyXpy\n", "toy.py", True),
        ]
        for name, patterns, text, script, bad in rows:
            with self.subTest(name):
                self.assertEqual(stream_problem(patterns, text, script) is not None, bad)


class MissingModelsTest(TempCase):
    def test_reports_a_name_whose_sh_is_gone_and_whose_model_is_absent(self):
        root = self.tmp()
        os.makedirs(os.path.join(root, "scripts"))
        os.makedirs(os.path.join(root, "tests", "acceptance", "models"))
        for rel in ("scripts/live.sh", "scripts/both.sh", "tests/acceptance/models/both.json",
                    "tests/acceptance/models/ported.json"):
            open(os.path.join(root, rel), "w").close()
        self.assertEqual(missing_models(["live", "both", "ported", "lost"], root), ["lost"])

    def test_this_repo_misses_no_model(self):
        self.assertEqual(missing_models(BASE_NAMES, PLUGIN_ROOT), [])

    def test_the_base_names_are_the_sh_names_at_the_pinned_commit(self):
        require_history(self, PLUGIN_ROOT, BASE_COMMIT)
        listed = subprocess.run(["git", "-C", PLUGIN_ROOT, "ls-tree", "--name-only", BASE_COMMIT, "scripts/"],
                                capture_output=True, text=True, timeout=TIMEOUT, check=True).stdout.split()
        names = {re.sub(r"^scripts/(.*)\.sh$", r"\1", p) for p in listed if p.endswith(".sh")}
        self.assertEqual(len(BASE_NAMES), 42)
        self.assertEqual(set(BASE_NAMES), names)


class CiWorkflowTest(unittest.TestCase):
    def test_every_checkout_step_fetches_full_history(self):
        with open(os.path.join(PLUGIN_ROOT, ".github", "workflows", "ci.yml")) as f:
            text = f.read()
        blocks = re.findall(r"- uses: actions/checkout@\S+\n((?:        .*\n)*)", text)
        self.assertEqual(len(blocks), text.count("actions/checkout"))
        self.assertEqual(len(blocks), 2)
        for block in blocks:
            self.assertIn("fetch-depth: 0", block)


class ToyMethods:
    """The builders, predicates, and inputs of models/toy.json. A concrete class supplies `seen`."""

    def state_off(self):
        self.seen.append((self._testMethodName, "off", self.s.root))

    def state_on(self):
        self.seen.append((self._testMethodName, "on", self.s.root))
        open(os.path.join(self.s.code, "toy-flag"), "w").close()

    def is_off(self):
        return not os.path.exists(os.path.join(self.s.code, "toy-flag"))

    def is_on(self):
        return os.path.exists(os.path.join(self.s.code, "toy-flag"))

    def input_set(self):
        return ["set"], {"env": {"TOY_WORD": "flag"}}

    def input_clear(self):
        return ["clear"], {}

    def input_show(self):
        return ["show"], {}

    def input_put(self):
        return ["put"], {"stdin": "hello\n"}

    def input_bad_args(self):
        return [], {}


def boom(self):
    raise ValueError("boom")


def toy_json():
    with open(os.path.join(MODELS, "toy.json")) as f:
        return json.load(f)


def toy_class(**attrs):
    namespace = {"MODEL": "toy", "SCRIPTS_DIR": MODELS, "with_state": False, "seen": []}
    namespace.update(attrs)
    return type("Toy", (ToyMethods, ModelCase), namespace)


class ToyModel(ToyMethods, ModelCase):
    MODEL = "toy"
    SCRIPTS_DIR = MODELS
    with_state = False
    seen = []


def run_suite(cls):
    result = unittest.TestResult()
    unittest.defaultTestLoader.loadTestsFromTestCase(cls).run(result)
    return result


def generated_names(cls):
    return sorted(n for n in dir(cls) if n.startswith("test_"))


def failed(result):
    return {re.search(r"test_\w+", str(test)).group(0) for test, _ in result.failures}


def errors_of(result):
    return "\n".join(tb for _, tb in result.errors)


def report(result):
    return "\n".join(tb for _, tb in result.failures + result.errors)


class GeneratedTestsTest(TempCase):
    def test_the_toy_is_checked_on_both_impls(self):
        names = generated_names(ToyModel)
        self.assertEqual(len(names), 2 * TOY_TRANSITIONS)
        self.assertIn("test_py_set_off", names)
        self.assertIn("test_sh_set_off", names)

    def test_a_class_without_a_model_generates_nothing(self):
        self.assertEqual(generated_names(type("Bare", (ModelCase,), {})), [])

    def test_a_star_transition_runs_once_per_state_and_every_run_has_a_fresh_scratch(self):
        cls = toy_class()
        result = run_suite(cls)
        self.assertTrue(result.wasSuccessful(), report(result))
        by_test = {}
        for test, state, _ in cls.seen:
            by_test.setdefault(test, []).append(state)
        self.assertEqual(by_test["test_py_show"], ["off", "on"])
        self.assertEqual(by_test["test_sh_usage"], ["off", "on"])
        self.assertEqual(by_test["test_py_set_off"], ["off"])
        roots = [root for _, _, root in cls.seen]
        self.assertEqual(len(set(roots)), len(roots))

    def test_a_missing_method_fails_at_class_creation_naming_it(self):
        for name in ("state_on", "is_off", "input_put"):
            with self.subTest(name), self.assertRaises(ModelError) as caught:
                toy_class(**{name: None})
            self.assertIn(name, str(caught.exception))

    def test_a_broken_toy_method_fails_its_tests(self):
        rows = [
            ("raising predicate", dict(is_on=boom), "error", None, "is_on raised ValueError: boom"),
            ("raising builder", dict(state_off=boom), "error", None, "state_off raised ValueError: boom"),
            ("builder builds nothing", dict(state_on=lambda self: None), "failure", None,
             "is_on is false after state_on"),
            ("two predicates true", dict(is_off=lambda self: True), "failure", "test_py_set_off",
             "states are not disjoint"),
            ("to predicate false", dict(is_on=lambda self: False), "failure", "test_py_set_off",
             "is_on is false after the input"),
            ("unknown option", dict(input_show=lambda self: (["show"], {"cwd": "x"})), "failure", None,
             "input_show must return"),
            ("wrong exit code", dict(input_clear=lambda self: (["show"], {})), "failure",
             "test_py_clear_off", "exit code"),
        ]
        for name, overrides, outcome, failing_test, message in rows:
            with self.subTest(name):
                result = run_suite(toy_class(**overrides))
                text = errors_of(result) if outcome == "error" else report(result)
                self.assertIn(message, text)
                if failing_test:
                    self.assertIn(failing_test, failed(result))

    def edited_models(self, edit):
        data = toy_json()
        edit({t["id"]: t for t in data["transitions"]})
        d = self.tmp()
        with open(os.path.join(d, "toy.json"), "w") as f:
            json.dump(data, f)
        return d

    def test_a_stream_that_differs_from_its_patterns_fails_the_transition(self):
        rows = [
            ("order", lambda t: t["show"].update(stdout=t["show"]["stdout"][::-1]), "show"),
            ("extra line", lambda t: t["show"].update(stdout=t["show"]["stdout"][:1]), "show"),
            ("fewer lines", lambda t: t["show"].update(stdout=t["show"]["stdout"] + ["^more$"]), "show"),
            ("empty stdout", lambda t: t["set-off"].update(stdout=[]), "set_off"),
            ("empty stderr", lambda t: t["clear-off"].update(stderr=[]), "clear_off"),
        ]
        for name, edit, transition in rows:
            with self.subTest(name):
                result = run_suite(toy_class(MODELS_DIR=self.edited_models(edit)))
                self.assertEqual(failed(result), {f"test_py_{transition}", f"test_sh_{transition}"})

    def test_py_tests_exist_only_when_the_py_file_exists(self):
        d = self.tmp()
        shutil.copy(os.path.join(MODELS, "toy.sh"), d)
        self.assertEqual(len(generated_names(toy_class(SCRIPTS_DIR=d))), TOY_TRANSITIONS)
        shutil.copy(os.path.join(MODELS, "toy.py"), d)
        self.assertEqual(len(generated_names(toy_class(SCRIPTS_DIR=d))), 2 * TOY_TRANSITIONS)

    def test_impls_limit_the_generated_tests_of_their_transition_only(self):
        rows = [("py only", ["py"], {"test_py_clear_off"}), ("sh only", ["sh"], {"test_sh_clear_off"}),
                ("both", ["sh", "py"], {"test_py_clear_off", "test_sh_clear_off"})]
        for name, impls, expected in rows:
            with self.subTest(name):
                cls = toy_class(MODELS_DIR=self.edited_models(lambda t: t["clear-off"].update(impls=impls)))
                names = generated_names(cls)
                self.assertEqual(len(names), 2 * TOY_TRANSITIONS - 2 + len(expected))
                self.assertEqual({n for n in names if n.endswith("clear_off")}, expected)
                result = run_suite(cls)
                self.assertTrue(result.wasSuccessful(), report(result))

    def test_the_path_hook_runs_the_file_its_builder_wrote_for_both_impls(self):
        asked, log = [], os.path.join(self.tmp(), "ran")
        marks = {"sh": ("#!/usr/bin/env bash\n", 'echo "$0" >> %s\n'),
                 "py": ("#!/usr/bin/env python3\n", 'open(%r, "a").write(__import__("sys").argv[0] + "\\n")\n')}

        def builder(name):
            def build(self):
                getattr(ToyMethods, name)(self)
                alt = os.path.join(self.s.root, "alt")
                os.makedirs(alt, exist_ok=True)
                for ext, (shebang, mark) in marks.items():
                    with open(os.path.join(MODELS, "toy." + ext)) as f:
                        body = f.read().replace(shebang, "", 1)
                    with open(os.path.join(alt, "toy-copy." + ext), "w") as f:
                        f.write(shebang + mark % log + body)
            return build

        def run_path(self, impl, path):
            asked.append((impl, os.path.basename(path)))
            alt = os.path.join(self.s.root, "alt", "toy-copy." + impl)
            return alt if os.path.exists(alt) else path

        result = run_suite(toy_class(state_off=builder("state_off"), state_on=builder("state_on"),
                                     run_path=run_path))
        self.assertTrue(result.wasSuccessful(), report(result))
        self.assertEqual(set(asked), {("sh", "toy.sh"), ("py", "toy.py")})
        ran = set()
        if os.path.exists(log):
            with open(log) as f:
                ran = {os.path.basename(line.strip()) for line in f}
        self.assertEqual(ran, {"toy-copy.sh", "toy-copy.py"})

    def test_the_py_name_follows_renames_of_the_plugin_module(self):
        d = self.tmp()
        shutil.copy(os.path.join(MODELS, "toy.sh"), d)
        shutil.copy(os.path.join(MODELS, "toy.py"), os.path.join(d, "toy-two.py"))
        with open(os.path.join(d, "plugin.py"), "w") as f:
            f.write('RENAMES = {"toy": "toy-two"}\n')
        self.assertEqual(py_name("toy", d), "toy-two")
        self.assertEqual(py_name("other", d), "other")
        cls = toy_class(SCRIPTS_DIR=d)
        self.assertIn("test_py_show", generated_names(cls))
        result = run_suite(cls)
        self.assertTrue(result.wasSuccessful(), report(result))


class HistoryTest(TempCase):
    def history(self):
        """A repo whose one commit holds scripts/toy.sh, and a models dir whose toy.json names that commit."""
        repo = self.tmp()
        os.makedirs(os.path.join(repo, "scripts"))
        shutil.copy(os.path.join(MODELS, "toy.sh"), os.path.join(repo, "scripts"))
        git = ["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
        for args in (["init", "-q"], ["add", "scripts"], ["commit", "-q", "-m", "toy"]):
            subprocess.run(git + args, check=True, capture_output=True, timeout=TIMEOUT)
        commit = subprocess.run(git + ["rev-parse", "HEAD"], check=True, capture_output=True, text=True,
                                timeout=TIMEOUT).stdout.strip()
        data = toy_json()
        data["origin"]["commit"] = commit
        models = self.tmp()
        with open(os.path.join(models, "toy.json"), "w") as f:
            json.dump(data, f)
        return repo, models

    def test_without_a_live_sh_the_history_copy_runs(self):
        repo, models = self.history()
        result = run_suite(toy_class(SCRIPTS_DIR=self.tmp(), MODELS_DIR=models, HISTORY_REPO=repo))
        self.assertEqual(result.testsRun, TOY_TRANSITIONS)
        self.assertTrue(result.wasSuccessful(), report(result))

    def test_with_a_live_sh_the_live_file_runs_not_the_history_copy(self):
        repo, models = self.history()
        scripts = self.tmp()
        with open(os.path.join(MODELS, "toy.sh")) as f:
            live = f.read().replace('echo "set ${TOY_WORD:-?}"', 'echo "set live"')
        with open(os.path.join(scripts, "toy.sh"), "w") as f:
            f.write(live)
        result = run_suite(toy_class(SCRIPTS_DIR=scripts, MODELS_DIR=models, HISTORY_REPO=repo))
        self.assertEqual(failed(result), {"test_sh_set_off"})

    def test_a_commit_outside_history_skips_and_under_ci_fails(self):
        _, models = self.history()
        cls = toy_class(SCRIPTS_DIR=self.tmp(), MODELS_DIR=models, HISTORY_REPO=self.tmp())
        with mock.patch.dict(os.environ):
            os.environ.pop("CI", None)
            skipped = run_suite(cls)
            os.environ["CI"] = "true"
            strict = run_suite(cls)
        self.assertEqual(len(skipped.skipped), TOY_TRANSITIONS)
        self.assertIn("is not in the history", skipped.skipped[0][1])
        self.assertFalse(strict.skipped)
        self.assertEqual(len(strict.failures), TOY_TRANSITIONS)


if __name__ == "__main__":
    unittest.main()

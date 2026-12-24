"""The total state-machine model of drive-loop (models/drive-loop.json) and the tests around it.

A state is a world the loop starts in or leaves: which locks are held, the drive and rerun marker files,
the last log's lines, how many stub sessions ran. A start world also fixes the stub program (the steps the
claude and pass-driver stubs play) and the loop's configuration, written to `world.json` in the scratch.
Every transition runs the loop to its exit from a per-test copy of the plugin's scripts."""
import ast
import fcntl
import glob
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import unittest

from drive_loop_stubs import DRIVER_STUB, OPEN_PR, RELEASE_LOCK, WRITE_SHIM, archived_bot, discovery_lock, launcher, state_file, stub_env
from fixture import PLUGIN_ROOT, TIMEOUT, Scratch
from modelcheck import ModelCase, load_model

LIVE_LOOP = os.path.join(PLUGIN_ROOT, "scripts", "drive-loop.py")


def resolved(name):
    """The file name of a resolved script in the form the plugin holds: its .py when there is one, else its .sh."""
    return name + ".py" if os.path.isfile(os.path.join(PLUGIN_ROOT, "scripts", name + ".py")) else name + ".sh"


LOCK, GUARD, NEXT = resolved("lock"), resolved("agent-cap-guard"), resolved("next")
LIVE_LOCK = os.path.join(PLUGIN_ROOT, "scripts", LOCK)
CHANGED = {"changed": True}
UNCHANGED = {}
FAILED = {"failed": True}
WAITING = "\n\nnext: Q2\n\n## Q1: q\nkind: decision\n\n### Answer\n"
TUNNEL = "API Error: Unable to connect (ERR_PROXY_TUNNEL: 403 Forbidden)"
FULL_REQUEST = "at=2026-11-18T17:02:11-0800\nsource=Discord\n"
LEAN_REQUEST = "at=2026-11-18T17:02:11-0800\nsource=drive-loop\nlean=yes\n"
SLEEP_SHIM = """#!/usr/bin/env bash
[[ $1 == 20 && -z ${SLOW_RENEW:-} ]] && exec "$REAL_SLEEP" 0.2
exec "$REAL_SLEEP" "$@"
"""
GH_SHIM = """#!/usr/bin/env bash
echo "gh $*" >> "$GH_CALLS"
exit 99
"""
# The wrapper a state puts in place of the lock script, in its form: it runs the real lock, and after an
# acquire removes TARGET.
LOCK_WRAPPER = """#!/usr/bin/env python3
import os, subprocess, sys
rc = subprocess.call([sys.executable, %r, *sys.argv[1:]])
if sys.argv[1:2] == ["acquire"] and os.path.exists(%r):
    os.remove(%r)
sys.exit(rc)
""" if LOCK.endswith(".py") else """#!/usr/bin/env bash
bash %r "$@"
rc=$?
[[ ${1:-} == acquire ]] && rm -f %r
exit $rc
"""
# The log lines the end states read. A line that names another script accepts the .sh and .py spelling.
LOG = {
    "install": r"stopped: the plugin install is incomplete: (\S+( \(\.py or \.sh\))?) is missing from ",
    "updated": r" plugin-updated: (\S+( \(\.py or \.sh\))?) is missing from ",
    "yield": r" stopped before pass \d+: an interactive session is waiting",
    "stop": r" stopped: ",
    "refused": r" stopped: pass failed \(\w+\): the sandbox proxy refused the model API connection; .* "
               r"python3 \S+/allow\.(sh|py) --with-network ",
    "not_run": r" pass \d+ not run: next\.(sh|py) pick (wait|drained) ",
    "pass_cap": r" stopped at the \d+-pass cap$",
    "cap_wait": r" usage cap before pass \d+: .* paused until ",
    "limit_wait": r" pass \d+ hit the usage limit; paused until ",
    "driven": r" pass \d+: ok .* session=driver ",
    "handoff": r" driver: needs-manager ",
    "discovered": r" discovery: ok due=",
    "discovered_error": r" discovery: error due=",
    "discovery_skipped": r" discovery: skipped \(another loop of this repo holds the discovery lock\)$",
    "discovery_due_failed": r" issue: discovery\.(sh|py) due exited \d+; discovery skipped$",
    "twice": r" pass 2: ok ",
    "pass_failed": r" stopped: pass failed \(\w+\); answers are still waiting$",
    "context_capped": r" stopped: two passes in a row hit the context cap without changing state$",
    "forced_twice": r" stopped: two passes in a row changed nothing despite next\.(sh|py) pick ",
    "usage_stuck": r" stopped: usage cap before pass \d+: .* after 3 waits$",
    "discovery_failed": r" stopped: discovery session failed \(\w+\); answers are still waiting$",
}
# The stop a start world ends in: its own log line, and the stub calls made before it (sessions, driver
# calls, usage probes), so a stop that comes one occurrence early or late fails the end state.
STOPS = {
    "fail-twice": ("pass_failed", {"sessions": 2}),
    "noplugin-pass": ("pass_failed", {"sessions": 1}),
    "driver-fails": ("pass_failed", {"driver": 2}),
    "capped-twice": ("context_capped", {"sessions": 2}),
    "backlog-debug": ("forced_twice", {"sessions": 2}),
    "usage-cap-stuck": ("usage_stuck", {"sessions": 0, "probes": 4}),
    "discovery-noplugin": ("discovery_failed", {"sessions": 1}),
    "proxy-refused": ("refused", {"sessions": 1}),
}


def driver_out(result="ok", cost="0.5", reason=None, limit=None):
    lines = ["result: " + result, "changed: no", "cost: " + cost, "headline: h"]
    if reason is not None:
        lines.append("reason: " + reason)
    if limit is not None:
        lines.append("limit: " + limit)
    return "".join(line + "\n" for line in lines)


DRIVER_OK = {"stdout": driver_out()}
DRIVER_LIMIT = {"stdout": driver_out("error", "0.4", "usage-limit", "unknown"), "exit": 1}
DRIVER_HANDOFF = {"stdout": driver_out("needs-manager", reason="r"), "exit": 10}


def usage_event(utilization):
    return json.dumps({"type": "rate_limit_event", "rate_limit_info": {"unifiedWindows": {"five_hour": {
        "utilization": utilization, "resetsAt": 4102444800}}}})


def over_context():
    return {"usage": [[None, {"input_tokens": 125000}]], "check": True}


class Holder:
    """A process in its own process group that holds a flock on a file, until stopped."""

    def __init__(self, case, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        code = ("import fcntl, sys, time\nf = open(sys.argv[1], 'w')\nfcntl.flock(f, fcntl.LOCK_EX)\n"
                "print('held', flush=True)\ntime.sleep(30)\n")
        self.proc = subprocess.Popen([sys.executable, "-c", code, path], stdout=subprocess.PIPE, text=True,
                                     start_new_session=True)
        case.addCleanup(self.stop)
        if self.proc.stdout.readline().strip() != "held":
            case.fail("the lock holder did not start")

    def stop(self):
        try:
            os.killpg(self.proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        self.proc.wait(timeout=TIMEOUT)
        self.proc.stdout.close()
        if self.proc.poll() is None or _alive(self.proc.pid):
            raise AssertionError("the lock holder is still running")


def _alive(pid):
    try:
        with open("/proc/%d/stat" % pid) as f:
            return f.read().rsplit(")", 1)[1].split()[0] != "Z"
    except OSError:
        return False


class World:
    """The scratch of one model run: its stub program, configuration, and plugin copy."""

    def __init__(self, s):
        self.s = s
        self.path = os.path.join(s.root, "world.json")
        self.root = os.path.join(s.root, "plugin")
        self.log_dir = os.path.join(s.project, "reports")
        self._snap = None
        if not os.path.exists(self.path):
            self.save({"name": "", "steps": [], "env": {}, "due": [], "install": {"remove": [], "write": {}}})
            self.install_shims()
            os.makedirs(os.path.dirname(state_file(s, "lock")), exist_ok=True)

    def load(self):
        with open(self.path) as f:
            return json.load(f)

    def save(self, data):
        with open(self.path, "w") as f:
            json.dump(data, f)

    def update(self, **fields):
        data = self.load()
        data.update(fields)
        self.save(data)

    def put(self, name, text, mode=0o755):
        path = os.path.join(self.s.root, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)
        os.chmod(path, mode)
        return path

    def install_shims(self):
        self.put("bin/sleep", SLEEP_SHIM)
        self.put("bin/gh", GH_SHIM)
        for name in ("mv", "ln"):
            self.put("bin/" + name, WRITE_SHIM)

    def edit_install(self, remove=(), write=None):
        data = self.load()
        data["install"]["remove"] += list(remove)
        data["install"]["write"].update(write or {})
        self.save(data)

    def script(self, name):
        return os.path.join(self.root, "scripts", name)

    def copy_plugin(self, path):
        """Makes this run's plugin copy from the scripts directory of `path` and returns the copy's file."""
        scripts = os.path.dirname(path)
        shutil.rmtree(self.root, ignore_errors=True)
        ignore = shutil.ignore_patterns("__pycache__")
        shutil.copytree(scripts, os.path.join(self.root, "scripts"), ignore=ignore)
        bot = os.path.join(os.path.dirname(scripts), "bot")
        if os.path.isdir(bot):
            shutil.copytree(bot, os.path.join(self.root, "bot"), ignore=ignore)
        else:
            archived_bot(load_model(MODEL_FILE).origin_commit, self.root)
        install = self.load()["install"]
        for name in install["remove"]:
            os.remove(self.script(name))
        for name, text in install["write"].items():
            with open(self.script(name), "w") as f:
                f.write(text)
            os.chmod(self.script(name), 0o755)
        return self.script(os.path.basename(path))

    def env(self, **extra):
        data = self.load()
        shim = {
            "REAL_SLEEP": shutil.which("sleep"), "REAL_MV": shutil.which("mv"), "REAL_LN": shutil.which("ln"),
            "REAL_FLOCK": shutil.which("flock"), "REAL_PYTHON3": shutil.which("python3"), "GH_CALLS": os.path.join(self.s.root, "gh-calls"),
            "WATCH_REQUEST": state_file(self.s, "request"), "WATCH_FLOCK": state_file(self.s, "lock"),
            "WATCH_LOCK": LIVE_LOCK, "WATCH_PROJECT": self.s.project,
            "WATCH_LOG": os.path.join(self.s.root, "watch.log"),
            "DRIVER_STEPS": os.path.join(self.s.root, "driver-steps.json"),
            "DRIVER_COUNTER": os.path.join(self.s.root, "driver-counter"),
            "DRIVER_CALLS": os.path.join(self.s.root, "driver-calls.jsonl"),
            "DRIVER_LOCK": state_file(self.s, "lock"),
        }
        return stub_env(self.s, data["steps"], data["due"], STUB_PLUGIN_ROOT=self.root,
                        CODE_FACTORY_LOCK_LEASE="2", CODE_FACTORY_DRIVE_LIMIT_WAIT="1", FAST_RENEW="1",
                        **shim, **{**data["env"], **extra})

    def run(self, path, argv, **extra):
        """Runs the loop file `path` (in a fresh copy) with `argv` and returns the finished process."""
        run = self.copy_plugin(path)
        return self.s.run(run, *argv, env=self.env(**extra))

    # Facts the predicates read.
    def logs(self):
        return sorted(glob.glob(os.path.join(self.log_dir, "drive-*.md")))

    def last_log(self):
        logs = self.logs()
        if not logs:
            return None
        with open(logs[-1]) as f:
            return f.read()

    def flock_held(self):
        path = state_file(self.s, "lock")
        if not os.path.exists(path):
            return False
        with open(path) as f:
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError:
                return True
        return False

    def manager(self, lease=None):
        """The kind of manager holding the lock, None when it is free or its lease (default or `lease`
        seconds) has lapsed."""
        env = {**self.s.env, **({"CODE_FACTORY_LOCK_LEASE": lease} if lease else {})}
        done = subprocess.run([sys.executable if LOCK.endswith(".py") else "bash", LIVE_LOCK, "status", self.s.project], env=env, capture_output=True,
                              text=True, timeout=TIMEOUT)
        return json.loads(done.stdout)["kind"] if done.stdout.strip() else None

    def request(self):
        path = state_file(self.s, "request")
        if not os.path.exists(path):
            return None
        with open(path) as f:
            return "lean" if "lean=yes\n" in f.read() else "full"

    def sessions(self):
        path = os.path.join(self.s.root, "counter")
        if not os.path.exists(path):
            return 0
        with open(path) as f:
            return int(f.read())

    def count(self, name):
        path = os.path.join(self.s.root, name)
        if not os.path.exists(path):
            return 0
        with open(path) as f:
            return len(f.read().splitlines()) if name.endswith(".jsonl") else int(f.read())

    def watched(self):
        path = os.path.join(self.s.root, "watch.log")
        if not os.path.exists(path):
            return []
        with open(path) as f:
            return f.read().splitlines()

    def prompts(self):
        path = os.path.join(self.s.root, "calls.jsonl")
        if not os.path.exists(path):
            return []
        with open(path) as f:
            return [json.loads(line)["argv"][1] for line in f if json.loads(line)["argv"][:1] == ["-p"]]

    def forget(self):
        self._snap = None

    def snap(self):
        """The facts the predicates read, taken once until `forget`."""
        if self._snap is None:
            self.checked()
            self._snap = {
                "log": self.last_log(), "logs": len(self.logs()), "flock": self.flock_held(),
                "manager": self.manager(), "lapsed": self.manager("2"), "request": self.request(), "sessions": self.sessions(),
                "rerun": os.path.exists(state_file(self.s, "rerun")), "watched": self.watched(),
                "lock_file": os.path.exists(state_file(self.s, "lock")), "prompts": self.prompts(),
                "name": self.load()["name"],
                "removed": self.load().get("removed"), "probes": self.count("probes.jsonl"),
                "driver": self.count("driver-counter"),
            }
        return self._snap

    def checked(self):
        """Fails on what no state allows: a gh call, or a loop process left running."""
        if os.path.exists(os.path.join(self.s.root, "gh-calls")):
            raise AssertionError("the loop called gh")
        if loop_pids(self.root):
            raise AssertionError("a loop process is still running")


def loop_pids(root):
    """Pids of live processes running a drive-loop file under `root`, or its launcher there (the loop and
    a shell loop's lock renewer)."""
    found = []
    needles = (os.path.join(root, "scripts", "drive-loop.").encode(), os.path.join(root, "launch", "drive-loop.py").encode())
    for pid in filter(str.isdigit, os.listdir("/proc")):
        try:
            with open("/proc/%s/cmdline" % pid, "rb") as f:
                argv = f.read().split(b"\0")
        except OSError:
            continue
        if any(a.startswith(needles) for a in argv):
            found.append(int(pid))
    return found


def names_removed(f, text):
    """Whether the plugin-updated line names the file the world removed, in either spelling, and no
    pass ran after the removal (pass 1's own, or none when the removal came before it)."""
    if not f["name"]:
        return True
    found = re.search(LOG["updated"], text, re.M).group(1).split()[0]
    expected = 1 if f["name"].startswith("pass1-") else 0
    passes = len(re.findall(r"^\S+ pass \d+: ", text, re.M))
    same = re.sub(r"\.(sh|py)$", "", found) == re.sub(r"\.(sh|py)$", "", f["removed"])
    return same and f["sessions"] == expected and passes == expected


def stopped_as(f, text):
    key, calls = STOPS[f["name"]]
    return re.search(LOG[key], text, re.M) is not None and all(f[k] == n for k, n in calls.items())


def sessions_as(f, name):
    """Sessions an end state of a started world holds (a synthesized world has no name and is not checked)."""
    want = {"not-run": 0, "discovered": 2, "discovered-error": 2}.get(name)
    return not f["name"] or want is None or f["sessions"] == want


def end_kind(w):
    """The name of the end state the last log is in, or None when the world holds no ended loop."""
    f = w.snap()
    text = f["log"]
    if text is None or not text.rstrip().endswith(" ended") or f["flock"] or f["lapsed"]:
        return None

    def has(key):
        return re.search(LOG[key], text, re.M) is not None
    request, rerun = f["request"], f["rerun"]
    if has("install"):
        return "install-incomplete" if not f["lock_file"] and not request else None
    if has("updated") or has("yield"):
        if f["watched"] != ["flock=free manager=free"]:
            return None
        if has("updated"):
            return "updated" if request == "full" and names_removed(f, text) else None
        return {"full": "yielded", "lean": "yielded-lean", None: "yielded-failed"}[request]
    if request:
        return None
    if f["logs"] > 1:
        lean = f["prompts"] and all(p.endswith(" lean") for p in f["prompts"])
        return "restarted-lean" if lean else "restarted"
    if has("stop") and f["name"] in STOPS and not stopped_as(f, text):
        return None
    if has("refused"):
        return "stopped-refused" if rerun else None
    if has("stop"):
        return "stopped-queued" if rerun else "stopped"
    for key, name in (("not_run", "not-run"), ("pass_cap", "capped"), ("cap_wait", "ended-cap-wait"),
                      ("limit_wait", "ended-limit-wait"), ("handoff", "ended-handoff"),
                      ("driven", "ended-driven"), ("discovered_error", "discovered-error"),
                      ("discovered", "discovered"), ("discovery_skipped", "discovery-skipped"),
                      ("discovery_due_failed", "discovery-due-failed"), ("twice", "ended-twice")):
        if has(key):
            return name if not rerun and sessions_as(f, name) else None
    return "ended" if not rerun and "discovery: not due" in text else None


# Each start world is a function of the World: its name, the board and files, the stub program.
def open_pr(w):
    """Gives a lean pass work (so it runs) without forcing the pick (an answered item forces it)."""
    with open(os.path.join(w.s.project, "checkpoint.json"), "w") as f:
        f.write(OPEN_PR)


def program(w, name, steps, board=open_pr, **fields):
    data = {"name": name, "steps": steps}
    data.update(fields)
    if board:
        board(w)
    w.update(**data)


def yield_file(w):
    os.makedirs(os.path.dirname(state_file(w.s, "yield")), exist_ok=True)
    open(state_file(w.s, "yield"), "w").close()


def request_file(w, text):
    os.makedirs(os.path.dirname(state_file(w.s, "request")), exist_ok=True)
    with open(state_file(w.s, "request"), "w") as f:
        f.write(text)


def removes_after_acquire(w, target):
    w.update(removed=target)
    t = w.script(target)
    w.edit_install(write={LOCK: LOCK_WRAPPER % ((LIVE_LOCK, t, t) if LOCK.endswith(".py") else (LIVE_LOCK, t))})


def pass_driver(w, driver_steps, steps):
    path = os.path.join(w.s.factory, "REPO.md")
    with open(path) as f:
        text = f.read()
    with open(path, "w") as f:
        f.write(re.sub(r"(?m)^passDriver:.*$", "passDriver: script", text))
    w.s.add_row(id="ENG-001", title="t", milestone="none", risk="low", status="ready")
    with open(os.path.join(w.s.root, "driver-steps.json"), "w") as f:
        json.dump(driver_steps, f)
    w.edit_install(write={"run-pass.py": DRIVER_STUB})
    w.update(name=w.load()["name"], steps=steps)


def waiting_board(w):
    with open(os.path.join(w.s.project, "checkpoint.json"), "w") as f:
        json.dump({"milestone": {"id": "M2", "step": "1b design approval", "waiting": ["Q1"]}}, f)
    with open(os.path.join(w.s.project, "QUESTIONS.md"), "w") as f:
        f.write(WAITING)


def debug_backlog(w):
    with open(os.path.join(w.s.factory, "BACKLOG.md"), "w") as f:
        f.write("# Backlog\n\n- (debug) page blank\n")


# name -> builder(World, case). The builder fills the scratch; the start world's predicate is its name.
START = {
    "idle": lambda w, c: program(w, "idle", [UNCHANGED]),
    "pass-cap": lambda w, c: program(w, "pass-cap", [CHANGED] * 3, env={"CODE_FACTORY_DRIVE_MAX": "2"}),
    "wait-pick": lambda w, c: program(w, "wait-pick", [CHANGED], board=waiting_board),
    "backlog-debug": lambda w, c: program(w, "backlog-debug", [UNCHANGED] * 3, board=debug_backlog),
    "fail-twice": lambda w, c: program(w, "fail-twice", [FAILED, FAILED, UNCHANGED]),
    "noplugin-pass": lambda w, c: program(w, "noplugin-pass", [{"noplugin": True}, UNCHANGED]),
    "proxy-refused": lambda w, c: program(w, "proxy-refused", [{**FAILED, "result_text": TUNNEL}, UNCHANGED]),
    "limit-pass": lambda w, c: program(w, "limit-pass", [
        {**FAILED, "result_text": "You have hit your usage limit. It resets 3pm"}, UNCHANGED]),
    "usage-cap-pause": lambda w, c: program(
        w, "usage-cap-pause", [{"agents": [["raw", usage_event(0.95)]]}, UNCHANGED],
        env={"CODE_FACTORY_DRIVE_USAGE_CAP": "0.9", "STUB_PROBE": "0.1"}),
    "usage-cap-stuck": lambda w, c: program(
        w, "usage-cap-stuck", [UNCHANGED], env={"CODE_FACTORY_DRIVE_USAGE_CAP": "0.9", "STUB_PROBE": "0.97"}),
    "capped-twice": lambda w, c: program(w, "capped-twice", [over_context(), over_context(), UNCHANGED]),
    "unfinished-agent": lambda w, c: program(w, "unfinished-agent",
                                             [{"agents": [["bg", "a1"]]}, UNCHANGED]),
    "rerun-at-end": lambda w, c: (w.edit_install(write={LOCK: RELEASE_LOCK}),
                                  program(w, "rerun-at-end", [UNCHANGED, UNCHANGED],
                                          env={"SLOW_RENEW": "1", "REAL_LOCK_PY": LIVE_LOCK})),
    "yield-waiting": lambda w, c: (yield_file(w), program(w, "yield-waiting", [CHANGED])),
    "yield-waiting-full": lambda w, c: (yield_file(w), request_file(w, FULL_REQUEST),
                                        program(w, "yield-waiting-full", [CHANGED])),
    "yield-waiting-lean": lambda w, c: (yield_file(w), request_file(w, LEAN_REQUEST),
                                        program(w, "yield-waiting-lean", [CHANGED])),
    "yield-after-pass": lambda w, c: program(w, "yield-after-pass", [{**CHANGED, "yield_age": 0}, UNCHANGED]),
    "yield-write-fails": lambda w, c: (yield_file(w), program(w, "yield-write-fails", [CHANGED],
                                                              env={"FAIL_REQUEST": "1"})),
    "between-guard": lambda w, c: (removes_after_acquire(w, GUARD),
                                   program(w, "between-guard", [CHANGED])),
    "between-lock": lambda w, c: (removes_after_acquire(w, LOCK), program(w, "between-lock", [CHANGED])),
    "between-plugin-py": lambda w, c: (removes_after_acquire(w, "plugin.py"),
                                       program(w, "between-plugin-py", [CHANGED])),
}
def own_file(case):
    """The loop file of the impl under test."""
    return "drive-loop.sh" if getattr(case, "impl", None) == "sh" else "drive-loop.py"


for _name, _target in (("guard", GUARD), ("lock", LOCK), ("plugin-py", "plugin.py"),
                       ("next", NEXT), ("self", own_file)):
    START["pass1-" + _name] = (lambda target, name: lambda w, c: (lambda t: program(
        w, name, [{**CHANGED, "remove": [w.script(t)]}, CHANGED, UNCHANGED], removed=t))(
        target(c) if callable(target) else target))(_target, "pass1-" + _name)
START.update({
    "discovery-due": lambda w, c: program(w, "discovery-due", [{"cost": 0.25}, UNCHANGED], due=["standalone"]),
    "discovery-error": lambda w, c: program(w, "discovery-error", [FAILED, UNCHANGED], due=["standalone"]),
    "discovery-noplugin": lambda w, c: program(w, "discovery-noplugin", [{"noplugin": True}, UNCHANGED],
                                               due=["standalone"]),
    "discovery-locked": lambda w, c: (Holder(c, discovery_lock(w.s)),
                                      program(w, "discovery-locked", [UNCHANGED], due=["standalone"])),
    "discovery-due-fails": lambda w, c: (os.remove(os.path.join(w.s.factory, "REPO.md")),
                                         program(w, "discovery-due-fails", [UNCHANGED], due=["standalone"])),
    "driver-ok": lambda w, c: (pass_driver(w, [DRIVER_OK], [UNCHANGED]), w.update(name="driver-ok")),
    "driver-handoff": lambda w, c: (pass_driver(w, [DRIVER_HANDOFF], [UNCHANGED]), w.update(name="driver-handoff")),
    "driver-limit": lambda w, c: (pass_driver(w, [DRIVER_LIMIT, DRIVER_OK], []), w.update(name="driver-limit")),
    "driver-fails": lambda w, c: (pass_driver(w, [{"exit": 2}, {"exit": 2}, DRIVER_OK], []),
                                  w.update(name="driver-fails")),
})
# An end state's world, written without a run (the transitions that end in it read what a real loop
# left): the log lines it holds, the drive request, whether a rerun marker is set, the number of logs.
SAMPLE = {
    "install": "stopped: the plugin install is incomplete: next.sh is missing from /plugin/scripts",
    "updated": "plugin-updated: next.py is missing from /plugin/scripts; the loop ends and starts again",
    "yield": "stopped before pass 1: an interactive session is waiting for the manager lock",
    "stop": "stopped: pass failed (error); answers are still waiting",
    "refused": "stopped: pass failed (error): the sandbox proxy refused the model API connection; run "
               "python3 /plugin/scripts/allow.py --with-network /repo; answers are still waiting",
    "not_run": "pass 1 not run: next.py pick wait (milestone M2 waits on open Q1)",
    "pass_cap": "stopped at the 2-pass cap",
    "cap_wait": "usage cap before pass 2: five_hour at 95% of 90%; paused until 09:00",
    "limit_wait": "pass 1 hit the usage limit; paused until 09:00",
    "driven": "pass 1: ok changed=no total=0.5 session=driver cost=0.5 turns=- context=- | h",
    "handoff": "driver: needs-manager (r), cost 0.5; pass 1 runs as a drive once session",
    "discovered": "discovery: ok due=standalone total=0 session=s0 cost=- turns=1 context=- | h",
    "discovered_error": "discovery: error due=standalone total=0 session=s0 cost=- turns=1 context=- | h",
    "discovery_skipped": "discovery: skipped (another loop of this repo holds the discovery lock)",
    "discovery_due_failed": "issue: discovery.sh due exited 2; discovery skipped",
    "twice": "pass 2: ok changed=no total=0 session=s1 cost=- turns=1 context=- | h",
}
# name -> (log lines keys, drive request, rerun marker set, logs, a watched request write)
END_SPEC = {
    "ended": ((), None, False, 1, False), "ended-twice": (("twice",), None, False, 1, False),
    "capped": (("pass_cap",), None, False, 1, False), "not-run": (("not_run",), None, False, 1, False),
    "stopped": (("stop",), None, False, 1, False), "stopped-queued": (("stop",), None, True, 1, False),
    "stopped-refused": (("refused",), None, True, 1, False),
    "ended-limit-wait": (("limit_wait",), None, False, 1, False),
    "ended-cap-wait": (("cap_wait",), None, False, 1, False),
    "ended-driven": (("driven",), None, False, 1, False), "ended-handoff": (("handoff",), None, False, 1, False),
    "yielded": (("yield",), "full", False, 1, True), "yielded-lean": (("yield",), "lean", False, 1, True),
    "yielded-failed": (("yield",), None, False, 1, True), "updated": (("updated",), "full", False, 1, True),
    "install-incomplete": (("install",), None, False, 1, False),
    "restarted": ((), None, False, 2, False), "restarted-lean": ((), None, False, 2, False),
    "discovered": (("discovered",), None, False, 1, False),
    "discovered-error": (("discovered_error",), None, False, 1, False),
    "discovery-skipped": (("discovery_skipped",), None, False, 1, False),
    "discovery-due-failed": (("discovery_due_failed",), None, False, 1, False),
}


def synthesize(w, name):
    keys, request, rerun, logs, watched = END_SPEC[name]
    os.makedirs(w.log_dir, exist_ok=True)
    body = ["09:00 board: none", "# drive loop: test (model sonnet, plugin installed, context cap 120000)", ""]
    body += ["09:00 discovery: not due"] if name == "ended" else []
    body += ["09:00 " + SAMPLE[k] for k in keys] + ["09:00 total cost: 0", "09:00 ended"]
    for n in range(logs):
        with open(os.path.join(w.log_dir, "drive-20261222-09000%d.md" % n), "w") as f:
            f.write("\n".join(body) + "\n")
    if request:
        request_file(w, LEAN_REQUEST if request == "lean" else FULL_REQUEST)
    if rerun:
        open(state_file(w.s, "rerun"), "w").close()
    if watched:
        with open(os.path.join(w.s.root, "watch.log"), "w") as f:
            f.write("flock=free manager=free\n")
    if logs > 1:
        prompts = ["/code-factory:manage test drive once" + (" lean" if name == "restarted-lean" else "")] * 2
        with open(os.path.join(w.s.root, "calls.jsonl"), "w") as f:
            f.write("".join(json.dumps({"argv": ["-p", p]}) + "\n" for p in prompts))


class Methods:
    """The builders, predicates, and inputs of models/drive-loop.json."""

    def setUp(self):
        super().setUp()
        self.w = None

    def world(self):
        if self.w is None or self.w.s is not self.s:
            self.w = World(self.s)
        return self.w

    def _call(self, name, *args):
        if name.startswith("state_"):
            self.world().forget()
        return super()._call(name, *args)

    def _run_transition(self, t, impl, path):
        self.impl = impl
        return super()._run_transition(t, impl, path)

    def run_path(self, impl, path):
        """The plugin copy's loop: the shell file as it is, the Python one through the launcher."""
        self.world().forget()
        run = self.world().copy_plugin(path)
        return launcher(run, self.world().root) if impl == "py" else run

    # states
    def start_world(self, name):
        START[name](self.world(), self)

    def synthesize(self, name):
        synthesize(self.world(), name)

    def is_start(self, name):
        f = self.world().snap()
        return (f["name"] == name and f["log"] is None and not f["flock"] and not f["manager"]
                and f["sessions"] == 0 and not f["rerun"])

    def is_end(self, name):
        return end_kind(self.world()) == name

    def hold_flock(self, queued=False):
        w = self.world()
        Holder(self, state_file(w.s, "lock"))
        if queued:
            open(state_file(w.s, "rerun"), "w").close()

    def hold_manager(self, env):
        done = self.s.run("scripts/" + LOCK, "acquire", self.s.project, "retro", env=env)
        self.assertEqual(done.stdout, "ACQUIRED\n", done.stderr)

    def is_contention(self, flock, manager, request, rerun):
        f = self.world().snap()
        return (f["log"] is None and f["flock"] == flock and f["manager"] == manager
                and f["request"] == request and f["rerun"] == rerun)

    def state_flock_held(self):
        self.start_world("idle")
        self.hold_flock()

    def is_flock_held(self):
        return self.is_contention(True, None, None, False)

    def state_flock_held_queued(self):
        self.start_world("idle")
        self.hold_flock(queued=True)

    def is_flock_held_queued(self):
        return self.is_contention(True, None, None, True)

    def state_manager_interactive(self):
        self.start_world("idle")
        self.hold_manager({"CLAUDE_CODE_SESSION_ID": "bob"})

    def is_manager_interactive(self):
        return self.is_contention(False, "interactive", None, False)

    def state_manager_interactive_requested(self):
        self.state_manager_interactive()
        request_file(self.world(), FULL_REQUEST)

    def is_manager_interactive_requested(self):
        return self.is_contention(False, "interactive", "full", False)

    def state_manager_interactive_requested_lean(self):
        self.state_manager_interactive()
        request_file(self.world(), LEAN_REQUEST)

    def is_manager_interactive_requested_lean(self):
        return self.is_contention(False, "interactive", "lean", False)

    def state_manager_other(self):
        self.start_world("idle")
        self.hold_manager({"CODE_FACTORY_LOCK_OWNER": "drive-other"})

    def is_manager_other(self):
        return self.is_contention(False, "drive", None, False)

    # inputs
    def start_input(self, flags=(), **env):
        w = self.world()
        return [*flags, w.s.project], {"env": w.env(**env)}

    def input_start(self):
        return self.start_input()

    def input_start_answer(self):
        return self.start_input(["--from-answer"])

    def input_start_lean(self):
        return self.start_input(["--lean"])

    def input_start_answer_lean(self):
        return self.start_input(["--from-answer", "--lean"])

    def input_start_damaged(self):
        self.world().edit_install(remove=[resolved("code-repo")])
        return self.start_input()

    def input_unknown_option(self):
        return self.start_input(["--bogus"])

    def input_no_project(self):
        return [], {"env": self.world().env()}

    def input_not_a_project(self):
        path = os.path.join(self.s.root, "not-a-project")
        os.makedirs(path, exist_ok=True)
        return [path], {"env": self.world().env()}

    def input_bad_context_cap(self):
        return self.start_input(CODE_FACTORY_DRIVE_CONTEXT_CAP="99999")

    def input_bad_usage_cap(self):
        return self.start_input(CODE_FACTORY_DRIVE_USAGE_CAP="1.5")


def _start_methods(name):
    ident = name.replace("-", "_")
    return (lambda self: self.start_world(name)), (lambda self: self.is_start(name)), ident


def _end_methods(name):
    return (lambda self: self.synthesize(name)), (lambda self: self.is_end(name))


for _name in START:
    _build, _is, _ident = _start_methods(_name)
    setattr(Methods, "state_" + _ident, _build)
    setattr(Methods, "is_" + _ident, _is)
for _name in END_SPEC:
    _build, _is = _end_methods(_name)
    setattr(Methods, "state_" + _name.replace("-", "_"), _build)
    setattr(Methods, "is_" + _name.replace("-", "_"), _is)


class DriveLoopModel(Methods, ModelCase):
    MODEL = "drive-loop"


MODEL_FILE = os.path.join(PLUGIN_ROOT, "tests", "acceptance", "models", "drive-loop.json")
OWN_FILE = os.path.basename(LIVE_LOOP)


def tree_hash(root):
    digest = hashlib.sha1()
    for dirpath, dirs, files in sorted(os.walk(root)):
        dirs.sort()
        for name in sorted(files):
            path = os.path.join(dirpath, name)
            digest.update(os.path.relpath(path, root).encode() + b"\0")
            with open(path, "rb") as f:
                digest.update(f.read())
    return digest.hexdigest()


def array(name):
    """The strings of the module-level list `name` in the live loop's source."""
    with open(LIVE_LOOP) as f:
        found = re.search(r"^%s = (\[[^\]]*\])" % name, f.read(), re.M)
    return ast.literal_eval(found.group(1)) if found else []


def fresh_world(case):
    s = Scratch()
    case.addCleanup(s.cleanup)
    return World(s)


class ModelFileTest(unittest.TestCase):
    def test_every_exit_is_produced_by_a_transition(self):
        model = load_model(MODEL_FILE)
        self.assertEqual(set(model.exits), {0, 1, 2})
        for code in (0, 1, 2):
            self.assertTrue([t.id for t in model.transitions if t.exit == code], code)

    def test_no_pattern_pins_an_interpreter_or_one_script_extension(self):
        model = load_model(MODEL_FILE)
        patterns = [p for t in model.transitions for p in (*t.stdout, *t.stderr)]
        self.assertTrue(patterns)
        for pattern in patterns:
            self.assertNotRegex(pattern, r"bash|python|\\?\.(sh|py)\b")

    def test_log_predicates_that_name_a_script_match_both_spellings(self):
        lines = {
            "install": "stopped: the plugin install is incomplete: code-repo.{} is missing from /p/scripts",
            "updated": "plugin-updated: next.{} is missing from /p/scripts; the loop ends",
            "not_run": "pass 1 not run: next.{} pick wait (why)",
            "refused": "stopped: pass failed (error): the sandbox proxy refused the model API connection; run "
                       "python3 /p/scripts/allow.{} --with-network /r; answers are still waiting",
            "discovery_due_failed": "issue: discovery.{} due exited 2; discovery skipped",
        }
        for key, line in lines.items():
            for ext in ("sh", "py"):
                with self.subTest(key=key, ext=ext):
                    self.assertRegex("09:00 " + line.format(ext), LOG[key])

    def test_the_gh_stub_fails_a_run_that_calls_it(self):
        w = fresh_world(self)
        env = w.env()
        gh = os.path.join(w.s.root, "bin", "gh")
        self.assertEqual(shutil.which("gh", path=env["PATH"]), gh)
        with open(gh) as f:
            self.assertEqual(f.read(), GH_SHIM)
        self.assertEqual(w.snap()["name"], "")
        w.forget()
        subprocess.run(["gh", "pr", "merge"], env=env, capture_output=True, timeout=TIMEOUT)
        with self.assertRaises(AssertionError):
            w.snap()

    def test_test_drive_loop_tests_run_once_under_discovery(self):
        suite = unittest.defaultTestLoader.discover(os.path.dirname(os.path.abspath(__file__)),
                                                    pattern="test_drive_loop*.py")
        ids = []

        def walk(node):
            for item in node:
                walk(item) if isinstance(item, unittest.TestSuite) else ids.append(item.id())
        walk(suite)
        self.assertEqual([i for i in ids if i.endswith(".test_cost_totals")],
                         ["test_drive_loop.DriveLoopTest.test_cost_totals"])


class HolderTest(unittest.TestCase):
    def test_a_holder_holds_its_lock_until_it_is_stopped(self):
        path = os.path.join(Scratch(False).root, "holder.lock")
        self.addCleanup(shutil.rmtree, os.path.dirname(path), ignore_errors=True)
        holder = Holder(self, path)
        with open(path) as f:
            with self.assertRaises(OSError):
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        self.assertTrue(_alive(holder.proc.pid))
        holder.stop()
        self.assertFalse(_alive(holder.proc.pid))
        with open(path) as f:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)


class StartMissingTest(unittest.TestCase):
    """A script of the plugin check's set missing when the loop starts stops it before code-repo, any lock,
    and any session."""

    def check(self, remove, broken=None):
        w = fresh_world(self)
        program(w, "idle", [CHANGED])
        w.edit_install(remove=remove, write=broken or {})
        done = w.run(LIVE_LOOP, [w.s.project])
        return w, done

    def assert_stopped(self, w, done, name):
        self.assertEqual(done.returncode, 1, done.stderr)
        shown = done.stdout.splitlines()
        self.assertEqual(len(shown), 1, done.stderr)
        with open(shown[0]) as f:
            text = f.read()
        self.assertRegex(text, LOG["install"])
        self.assertIn(name, re.search(LOG["install"], text).group(1))
        [line] = done.stderr.splitlines()
        self.assertRegex(line, r"the plugin install is incomplete: ")
        self.assertIn(name, line)
        self.assertFalse(os.path.exists(state_file(w.s, "lock")), "the loop took no lock")
        self.assertIsNone(w.manager())
        self.assertEqual(w.sessions(), 0)
        self.assertIsNone(w.request())

    def test_each_file_of_the_checked_set_missing_at_start(self):
        literal = array("plugin_files")
        resolved = ["lock", *array("guards")]
        self.assertTrue(literal)
        rows = [([name], name) for name in literal if name != OWN_FILE]
        rows += [([name + ".sh", name + ".py"], name) for name in resolved]
        for remove, name in rows:
            with self.subTest(name):
                w = fresh_world(self)
                program(w, "idle", [CHANGED])
                existing = [n for n in remove if os.path.exists(os.path.join(PLUGIN_ROOT, "scripts", n))]
                self.assertTrue(existing, remove)
                w.edit_install(remove=existing)
                done = w.run(LIVE_LOOP, [w.s.project])
                self.assert_stopped(w, done, name)

    def test_a_resolver_that_fails_for_another_reason_names_plugin_py(self):
        w, done = self.check([], {"plugin.py": "def script_cmd(:\n"})
        self.assert_stopped(w, done, "plugin.py")


class PluginCopyTest(unittest.TestCase):
    def run_state(self, name):
        w = fresh_world(self)
        START[name](w, self)
        w.run(LIVE_LOOP, [w.s.project])
        return w

    def test_runs_that_delete_callees_leave_the_live_scripts_and_the_cached_extraction_alone(self):
        model = load_model(MODEL_FILE)
        old = Scratch.old_scripts(model.origin_commit)
        live_before, old_before = tree_hash(os.path.join(PLUGIN_ROOT, "scripts")), tree_hash(old)
        first, second = self.run_state("pass1-next"), self.run_state("between-guard")
        self.assertFalse(os.path.exists(first.script(NEXT)), "the first run removed its copy's next")
        self.assertTrue(os.path.exists(second.script(NEXT)), "the second run's copy is its own")
        self.assertFalse(os.path.exists(second.script(GUARD)))
        self.assertTrue(os.path.exists(first.script(GUARD)))
        self.assertEqual(tree_hash(os.path.join(PLUGIN_ROOT, "scripts")), live_before)
        self.assertEqual(tree_hash(old), old_before)


if __name__ == "__main__":
    unittest.main()

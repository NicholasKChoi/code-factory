import fcntl
import glob
import hashlib
import json
import os
import re
import shutil
import signal
import stat
import subprocess
import sys
import time
import unittest
from unittest import mock

from fixture import PLUGIN_ROOT, Scratch

sys.path.insert(0, os.path.join(PLUGIN_ROOT, "bot"))
import intake  # noqa: E402

STUB = """#!/usr/bin/env python3
import fcntl, json, os, subprocess, sys, time

if sys.argv[1:3] == ["plugin", "list"]:
    print(os.environ.get("STUB_PLUGINS", "[]"))
    sys.exit(int(os.environ.get("STUB_PLUGINS_RC", "0")))
if sys.argv[1:3] == ["-p", "Reply with the single word ok."]:
    # The usage probe: answers with the STUB_PROBE utilization (five_hour, an hour from reset), counted
    # in STUB_PROBES, and takes no step.
    with open(os.environ["STUB_PROBES"], "a") as f:
        f.write(json.dumps(sys.argv[1:]) + "\\n")
    if os.environ.get("STUB_PROBE"):
        print(json.dumps({"type": "rate_limit_event", "rate_limit_info": {"unifiedWindows": {"five_hour": {
            "utilization": float(os.environ["STUB_PROBE"]), "resetsAt": int(time.time()) + 3600}}}}))
    print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "total_cost_usd": 0.001,
                      "result": "ok"}))
    sys.exit(0)
# Whether this session holds a descriptor on the discovery lock file, and whether a fresh open of it
# can take the flock (None: no lock file).
dlock, dlock_fds, dlock_free = os.environ["STUB_DLOCK"], None, None
if os.path.isfile(dlock):
    dlock_fds = sum(os.path.realpath("/proc/self/fd/" + fd) == dlock for fd in os.listdir("/proc/self/fd"))
    with open(dlock) as f:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            dlock_free = True
        except OSError:
            dlock_free = False
with open(os.environ["STUB_CALLS"], "a") as f:
    f.write(json.dumps({"argv": sys.argv[1:], "env": {k: os.environ.get(k) for k in (
        "CODE_FACTORY_DRIVE_PASS", "CODE_FACTORY_DRIVE_STREAM", "CODE_FACTORY_DRIVE_CONTEXT_CAP",
        "CODE_FACTORY_DRIVE_USAGE_CAP", "CODE_FACTORY_DRIVE_PROJECT", "CODE_FACTORY_DRIVE_PHASE",
        "ENABLE_CLAUDEAI_MCP_SERVERS")}, "lock_owner": os.environ.get("CODE_FACTORY_LOCK_OWNER"),
        "dlock_fds": dlock_fds, "dlock_free": dlock_free,
        "claude_args_env": os.environ.get("CODE_FACTORY_DRIVE_CLAUDE_ARGS")}) + "\\n")
counter = os.environ["STUB_COUNTER"]
n = int(open(counter).read()) if os.path.exists(counter) else 0
open(counter, "w").write(str(n + 1))
step = json.load(open(os.environ["STUB_STEPS"]))[n]
# Plugin files the session removes or writes, as a pull-main under the running loop would.
for path in step.get("remove", []):
    os.remove(path)
for path, text in step.get("write", {}).items():
    with open(path, "w") as f:
        f.write(text)
time.sleep(step.get("pause", 0))
if step.get("lock_status"):
    done = subprocess.run([sys.executable, os.path.join(os.environ["STUB_PLUGIN_ROOT"], "scripts", "lock.py"), "status",
                           os.environ["STUB_PROJECT"]], capture_output=True, text=True)
    with open(step["lock_status"], "a") as f:
        f.write(done.stdout)
if not step.get("no_init"):
    init = {"type": "system", "subtype": "init",
            "slash_commands": [] if step.get("noplugin") else ["code-factory:manage"]}
    for field in ("plugins", "mcp_servers"):
        if field in step:
            init[field] = step[field]
    print(json.dumps(init))
for parent, usage in step.get("usage", []):
    message = {"role": "assistant", "content": []}
    if usage is not None:
        message["usage"] = usage
    print(json.dumps({"type": "assistant", "parent_tool_use_id": parent, "message": message}), flush=True)
if step.get("check"):
    subprocess.run([sys.executable, os.path.join(os.environ["STUB_PLUGIN_ROOT"], "scripts", "pass-context.py"),
                    "check", "gate"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
if "marker" in step:
    with open(os.environ["STUB_MARKER"], "w") as f:
        f.write(step["marker"])
if "changed" in step:
    with open(os.path.join(os.environ["STUB_PROJECT"], "TASK-GRAPH.md"), "a") as f:
        f.write("pass %d\\n" % n)
stale_body = os.path.join(os.environ["STUB_PROJECT"], "reports", "pr-7-stale-body-1.md")
if step.get("stale_body") == "create":
    with open(stale_body, "w") as f:
        f.write("<!-- head: %d -->\\nbody\\n" % n)
elif step.get("stale_body") == "delete":
    os.remove(stale_body)
if "yield_age" in step:
    open(os.environ["STUB_YIELD"], "w").close()
    t = time.time() - step["yield_age"]
    os.utime(os.environ["STUB_YIELD"], (t, t))
if step.get("rerun"):
    open(os.environ["STUB_RERUN"], "w").close()
if step.get("start_from_answer"):
    # The bot's start of a second loop while this pass runs.
    env = {k: v for k, v in os.environ.items() if k not in ("CODE_FACTORY_LOCK_OWNER", "CODE_FACTORY_DRIVE_PASS")}
    done = subprocess.run(["bash", os.path.join(os.environ["STUB_PLUGIN_ROOT"], "scripts", "drive-loop.sh"),
                           "--from-answer", os.environ["STUB_PROJECT"]],
                          env=env, capture_output=True, text=True, timeout=10)
    with open(os.environ["STUB_NESTED"], "a") as f:
        f.write(json.dumps([done.returncode, done.stdout]) + "\\n")
if step.get("linger"):
    # A process the session leaves running, holding every descriptor the session inherited.
    lingering = subprocess.Popen(["sleep", str(step.get("linger_s", 3))], close_fds=False,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    if os.environ.get("STUB_LINGER_PID"):
        with open(os.environ["STUB_LINGER_PID"], "a") as f:
            f.write("%d\\n" % lingering.pid)

def agent_event(kind, ident):
    if kind in ("bg", "fg", "sub_bg"):
        block = {"type": "tool_use", "id": ident, "name": "Agent",
                 "input": {"description": "agent " + ident, "prompt": "p"}}
        if kind != "fg":
            block["input"]["run_in_background"] = True
        parent = "toolu_parent" if kind == "sub_bg" else None
        print(json.dumps({"type": "assistant", "parent_tool_use_id": parent,
                          "message": {"role": "assistant", "content": [block]}}))
    elif kind == "note":
        text = ("<task-notification>\\n<task-id>t-%s</task-id>\\n<tool-use-id>%s</tool-use-id>\\n"
                "<status>completed</status>\\n</task-notification>" % (ident, ident))
        print(json.dumps({"type": "user", "parent_tool_use_id": None,
                          "message": {"role": "user", "content": [{"type": "text", "text": text}]}}))
    elif kind == "sys_note":
        print(json.dumps({"type": "system", "subtype": "task_notification", "tool_use_id": ident,
                          "status": "completed"}))
    elif kind == "raw":
        print(ident)

for kind, ident in step.get("agents", []):
    agent_event(kind, ident)
if not step.get("no_result"):
    result = {"type": "result", "subtype": "success", "is_error": step.get("failed", False),
              "session_id": "s%d" % n, "num_turns": 1, "result": step.get("result_text", "headline %d" % n)}
    if "cost" in step:
        result["total_cost_usd"] = step["cost"]
    print(json.dumps(result))
for kind, ident in step.get("after_result", []):
    agent_event(kind, ident)
sys.exit(1 if step.get("failed") or step.get("no_result") else 0)
"""

# Stands in for python3 on the loop's PATH. The loop's lock release after its first pass queues a rerun,
# once, so the loop's clean-exit block finds the marker and hands off to a fresh loop.
RELEASE_STUB = """#!/usr/bin/env bash
if [[ ${2:-} == exec && ${3:-} == lock && ${4:-} == release ]]; then
  done=$(dirname "$STUB_COUNTER")/handoff-queued
  if [[ -f $STUB_COUNTER && $(<"$STUB_COUNTER") == 1 && ! -e $done ]]; then
    : > "$done"
    : > "$STUB_RERUN"
  fi
fi
exec "$REAL_PYTHON3" "$@"
"""

# Stands in for date on the loop's PATH: the log-name format prints a constant second.
FROZEN_DATE = """#!/usr/bin/env bash
[[ $1 == +%Y%m%d-%H%M%S ]] && { echo 20261118-090000; exit 0; }
exec /bin/date "$@"
"""

# The loop's lock renewer wakes every 20 s; a finished loop must close its output well before that.
CAPTURE_TIMEOUT = 10

CHANGED = {"changed": True}
UNCHANGED = {}
FAILED = {"failed": True}


CASES = [
    ("running total sums passes and rounds the float sum", [
        {**CHANGED, "cost": 0.1}, {**CHANGED, "cost": 0.2}, {"cost": 0.0},
    ], {}, 0, None, ["0.1", "0.3", "0.3"], "0.3"),
    ("sub-cent cost is not shown as zero", [{"cost": 0.0123}], {}, 0, None, ["0.0123"], "0.0123"),
    ("total is rounded to 4 decimal places", [
        {**CHANGED, "cost": 0.123456}, {"cost": 0.000049},
    ], {}, 0, None, ["0.1235", "0.1235"], "0.1235"),
    ("passes without a numeric cost add nothing", [
        {**CHANGED, "cost": 0.5},
        {**CHANGED, "cost": True},
        {**CHANGED, "cost": None},
        {**CHANGED},
        {"cost": "1.5"},
    ], {}, 0, None, ["0.5"] * 5, "0.5"),
    ("retried no-result pass does not break the sum", [
        {**CHANGED, "cost": 0.25},
        {"no_result": True},
        {"cost": 0.5},
    ], {}, 0, None, ["0.25", "0.25", "0.75"], "0.75"),
    ("failed-pass stop logs the total and exits 1",
     [{**FAILED, "cost": 0.25}, {**FAILED, "cost": 0.5}], {}, 1, "stopped: pass failed",
     ["0.25", "0.75"], "0.75"),
    ("pass-cap stop logs the total",
     [{**CHANGED, "cost": 0.1}, {**CHANGED, "cost": 0.2}, {**CHANGED, "cost": 9}],
     {"CODE_FACTORY_DRIVE_MAX": "2"}, 0, "stopped at the 2-pass cap", ["0.1", "0.3"], "0.3"),
]


# name, stale-body file present before and after the loop, steps, each pass's changed= value
STALE_BODY_CASES = [
    ("pass that only creates a stale-body file", False, True,
     [{"stale_body": "create"}, UNCHANGED], ["yes", "no"]),
    ("pass that only deletes a stale-body file", True, False,
     [{"stale_body": "delete"}, UNCHANGED], ["yes", "no"]),
    ("pass that leaves a stale-body file alone", True, True, [UNCHANGED], ["no"]),
]


def state_file(s, suffix):
    key = hashlib.sha1(s.project.encode()).hexdigest()[:16]
    return os.path.join(s.root, "state", "code-factory", "drive-%s.%s" % (key, suffix))


def discovery_lock(s):
    key = hashlib.sha1(s.factory.encode()).hexdigest()[:16]
    return os.path.join(s.root, "state", "code-factory", "discovery-%s.lock" % key)


def discovery_off(s, due=()):
    """Turns every discovery scanner but those in due off, so next.py forces no pick unless a test
    adds one. A factory without REPO.md is left as it is."""
    path = os.path.join(s.factory, "REPO.md")
    if not os.path.exists(path):
        return
    with open(path) as f:
        text = f.read()
    for scanner in ("docs", "standalone", "milestone"):
        interval = "24h" if scanner in due else '""'
        text = re.sub(rf'(?m)^(  {scanner}:)\s*\S+', rf'\1 {interval}', text, count=1)
    with open(path, "w") as f:
        f.write(text)


class DriveLoopTest(unittest.TestCase):
    def drive(self, s, steps, flags=(), due=(), plugin=PLUGIN_ROOT, **env):
        done = DriveLoopTest.start(s, steps, flags, due, plugin, **env)
        out = done.stdout.strip().splitlines()
        with open(out[-1]) as f:
            return done.returncode, f.read().splitlines(), out

    @staticmethod
    def start(s, steps, flags=(), due=(), plugin=PLUGIN_ROOT, cwd=None, script=None, **env):
        """Runs plugin's loop (or script, a path from cwd, default the code repo) on a stubbed claude,
        with the scanners in due due, and returns the finished process."""
        discovery_off(s, due)
        stub = os.path.join(s.root, "bin", "claude-stub")
        with open(stub, "w") as f:
            f.write(STUB)
        os.chmod(stub, os.stat(stub).st_mode | stat.S_IXUSR)
        steps_file = os.path.join(s.root, "steps.json")
        with open(steps_file, "w") as f:
            json.dump(steps, f)
        env = {
            **s.env,
            "CLAUDE_BIN": stub,
            "STUB_STEPS": steps_file,
            "STUB_COUNTER": os.path.join(s.root, "counter"),
            "STUB_PROJECT": s.project,
            "STUB_YIELD": state_file(s, "yield"),
            "STUB_RERUN": state_file(s, "rerun"),
            "STUB_CALLS": os.path.join(s.root, "calls.jsonl"),
            "STUB_PLUGIN_ROOT": PLUGIN_ROOT,
            "STUB_MARKER": state_file(s, "out.cap"),
            "STUB_DLOCK": discovery_lock(s),
            "STUB_LINGER_PID": os.path.join(s.root, "linger.pid"),
            "STUB_PROBES": os.path.join(s.root, "probes.jsonl"),
            "CODE_FACTORY_DRIVE_RETRY_WAIT": "0",
            "CODE_FACTORY_DRIVE_DEBOUNCE": "0",
            # Most cases pin the cap they assert; CapValidationTest passes None to test the default.
            "CODE_FACTORY_DRIVE_CONTEXT_CAP": "120000",
            # UsageCapTest turns the usage cap on; elsewhere it is off, so no probe runs.
            "CODE_FACTORY_DRIVE_USAGE_CAP": "off",
            **env,
        }
        env = {k: v for k, v in env.items() if v is not None}
        return subprocess.run(
            ["bash", script or os.path.join(plugin, "scripts/drive-loop.sh"), *flags, s.project],
            cwd=cwd or s.code, env=env, capture_output=True, text=True, timeout=CAPTURE_TIMEOUT)

    @staticmethod
    def pass_totals(lines):
        return [m.group(1) for line in lines if (m := re.search(r" pass \d+: .* total=(\S+) ", line))]

    @staticmethod
    def final_total(lines):
        ended = [i for i, line in enumerate(lines) if line.endswith(" ended")]
        assert len(ended) == 1, lines
        m = re.search(r" total cost: (\S+)$", lines[ended[0] - 1])
        assert m, lines
        return m.group(1)

    def test_cost_totals(self):
        for name, steps, env, code, stop, totals, final in CASES:
            with self.subTest(name):
                s = Scratch()
                self.addCleanup(s.cleanup)
                got_code, lines, _ = self.drive(s, steps, **env)
                self.assertEqual(got_code, code)
                if stop:
                    self.assertTrue(any(stop in line for line in lines), lines)
                self.assertEqual(self.pass_totals(lines), totals)
                self.assertEqual(self.final_total(lines), final)

    def test_stale_body_file_counts_as_change(self):
        for name, before, after, steps, changed in STALE_BODY_CASES:
            with self.subTest(name):
                s = Scratch()
                self.addCleanup(s.cleanup)
                stale_body = os.path.join(s.project, "reports", "pr-7-stale-body-1.md")
                if before:
                    os.makedirs(os.path.dirname(stale_body), exist_ok=True)
                    with open(stale_body, "w") as f:
                        f.write("<!-- head: old -->\nbody\n")
                _, lines, _ = self.drive(s, steps)
                self.assertEqual(os.path.exists(stale_body), after)
                self.assertEqual(re.findall(r" pass \d+: .* changed=(\w+) ", "\n".join(lines)), changed)

    def test_log_opens_with_the_boards_next_id_and_path(self):
        s = Scratch()
        self.addCleanup(s.cleanup)
        board = os.path.join(s.project, "QUESTIONS.md")
        with open(board, "w") as f:
            f.write("# Board\n\nnext: Q207\n")
        code, lines, _ = self.drive(s, [UNCHANGED])
        self.assertEqual(code, 0)
        self.assertRegex(lines[0], r"^\d\d:\d\d board: Q207 " + re.escape(board) + "$")
        self.assertTrue(lines[1].startswith("# drive loop: "), lines)

    def test_unusable_board_marks_none_and_the_loop_still_ends(self):
        def no_file(s):
            pass

        def no_next(s):
            with open(os.path.join(s.project, "QUESTIONS.md"), "w") as f:
                f.write("# Board\n\n## Q1: item\n### Answer\n")

        def directory(s):
            os.mkdir(os.path.join(s.project, "QUESTIONS.md"))

        for name, setup in (("no board", no_file), ("no next line", no_next), ("a directory", directory)):
            with self.subTest(name):
                s = Scratch()
                self.addCleanup(s.cleanup)
                setup(s)
                done = self.start(s, [UNCHANGED])
                self.assertEqual(done.returncode, 0, done.stderr)
                with open(done.stdout.strip().splitlines()[-1]) as f:
                    lines = f.read().splitlines()
                self.assertRegex(lines[0], r"^\d\d:\d\d board: none$")
                self.assertTrue(lines[-1].endswith(" ended"), lines)

    def test_log_names_are_exclusive_and_sorted_under_a_frozen_clock(self):
        s = Scratch()
        self.addCleanup(s.cleanup)
        shim = os.path.join(s.root, "bin", "date")
        with open(shim, "w") as f:
            f.write(FROZEN_DATE)
        os.chmod(shim, os.stat(shim).st_mode | stat.S_IXUSR)
        reports = os.path.join(s.project, "reports")
        os.makedirs(reports, exist_ok=True)
        taken = {}
        for name in ("drive-20261118-090000.md", "drive-20261118-0859.md"):
            taken[name] = "other session\n"
            with open(os.path.join(reports, name), "w") as f:
                f.write(taken[name])
        made = []
        for _ in range(2):
            if os.path.exists(os.path.join(s.root, "counter")):
                os.remove(os.path.join(s.root, "counter"))
            code, lines, out = self.drive(s, [UNCHANGED], STUB_PLUGINS="[]")
            self.assertEqual(code, 0)
            made.append(os.path.basename(out[-1]))
            for name, text in taken.items():
                with open(os.path.join(reports, name)) as f:
                    self.assertEqual(f.read(), text, name)
            with open(out[-1]) as f:
                taken[made[-1]] = f.read()
            self.assertTrue(lines[0].endswith(" board: none"), lines)
            self.assertTrue(lines[1].startswith("# drive loop: "), lines)
        later = "drive-20261118-090001.md"
        self.assertEqual(sorted([later, *made, "drive-20261118-090000.md", "drive-20261118-0859.md"]),
                         ["drive-20261118-0859.md", "drive-20261118-090000.md", *made, later])
        self.assertEqual(made, ["drive-20261118-090000_01.md", "drive-20261118-090000_02.md"])

    def test_rerun_handoff_releases_output(self):
        s = Scratch()
        self.addCleanup(s.cleanup)
        shim = os.path.join(s.root, "bin", "python3")
        with open(shim, "w") as f:
            f.write(RELEASE_STUB)
        os.chmod(shim, os.stat(shim).st_mode | stat.S_IXUSR)
        key = hashlib.sha1(s.project.encode()).hexdigest()[:16]
        code, lines, out = self.drive(
            s, [UNCHANGED, UNCHANGED],
            REAL_PYTHON3=shutil.which("python3"),
            STUB_RERUN=os.path.join(s.root, "state", "code-factory", "drive-%s.rerun" % key))
        self.assertIn("an answer arrived as the loop ended; starting again", out)
        with open(os.path.join(s.root, "counter")) as f:
            self.assertEqual(f.read(), "2")
        self.assertEqual(code, 0)


if __name__ == "__main__":
    unittest.main()


class ForcedPickTest(unittest.TestCase):
    """A pass that changes nothing while next.py forced a pick skipped visible work."""

    def run_loop(self, steps):
        s = Scratch()
        self.addCleanup(s.cleanup)
        with open(os.path.join(s.factory, "BACKLOG.md"), "w") as f:
            f.write("# Backlog\n\n- (standalone bug) Priority: low. x breaks.\n")
        return DriveLoopTest.drive(self, s, steps)

    def test_skipped_forced_pick_reruns_then_stops(self):
        code, lines, _ = self.run_loop([UNCHANGED, UNCHANGED, UNCHANGED])
        self.assertEqual(code, 1)
        self.assertEqual(re.findall(r" pass \d+: .* changed=(\w+) ", "\n".join(lines)), ["no", "no"])
        self.assertTrue(any("pass 1 skipped next.py pick run" in line for line in lines), lines)
        self.assertTrue(any("stopped: two passes in a row changed nothing despite next.py pick run" in line
                            for line in lines), lines)

    def test_changed_pass_resets_the_skip_count(self):
        code, lines, _ = self.run_loop([UNCHANGED, CHANGED, UNCHANGED, UNCHANGED, UNCHANGED])
        self.assertEqual(code, 1)
        self.assertEqual(re.findall(r" pass \d+: .* changed=(\w+) ", "\n".join(lines)),
                         ["no", "yes", "no", "no"])


class LeanLoopTest(unittest.TestCase):
    """--lean takes forced picks from `next.py lean`, which defers a (debug) item."""

    answered = False

    def run_loop(self, flags):
        s = self.s = Scratch()
        self.addCleanup(s.cleanup)
        with open(os.path.join(s.factory, "BACKLOG.md"), "w") as f:
            f.write("# Backlog\n\n- (debug) page blank\n")
        if self.answered:
            with open(os.path.join(s.project, "QUESTIONS.md"), "w") as f:
                f.write("\n\nnext: Q2\n\n## Q1: q\nkind: decision\nanswered: 2026-11-18T00:00Z test\n\n"
                        "### Answer\nyes\n")
        return DriveLoopTest.drive(self, s, [UNCHANGED, UNCHANGED, UNCHANGED], flags)

    def test_plain_loop_reruns_the_forced_debug_pick(self):
        code, lines, _ = self.run_loop(())
        self.assertEqual(code, 1)
        self.assertTrue(any("skipped next.py pick debug item" in line for line in lines), lines)

    def test_lean_loop_on_a_drained_pick_runs_no_pass(self):
        code, lines, _ = self.run_loop(("--lean",))
        self.assertEqual(code, 0, lines)
        self.assertTrue(any("pass 1 not run: next.py pick drained (lean: no low-risk work" in line
                            for line in lines), lines)
        self.assertEqual(re.findall(r" pass \d+: .* changed=(\w+) ", "\n".join(lines)), [])
        self.assertFalse(os.path.exists(os.path.join(self.s.root, "counter")), "no claude session ran")

    def test_lean_loop_with_an_answered_item_runs_a_pass(self):
        self.answered = True
        code, lines, _ = self.run_loop(("--lean",))
        self.assertEqual(code, 0, lines)
        self.assertFalse(any(" not run: " in line for line in lines), lines)
        self.assertEqual(re.findall(r" pass \d+: .* changed=(\w+) ", "\n".join(lines)), ["no"])


class WaitPickTest(unittest.TestCase):
    """A `pick: wait` from next.py ends the loop before any claude session starts."""

    def test_wait_pick_runs_no_pass(self):
        s = Scratch()
        self.addCleanup(s.cleanup)
        with open(os.path.join(s.project, "checkpoint.json"), "w") as f:
            json.dump({"milestone": {"id": "M2", "step": "1b design approval", "waiting": ["Q1"]}}, f)
        with open(os.path.join(s.project, "QUESTIONS.md"), "w") as f:
            f.write("\n\nnext: Q2\n\n## Q1: q\nkind: decision\n\n### Answer\n")
        code, lines, _ = DriveLoopTest.drive(self, s, [CHANGED])
        self.assertEqual(code, 0, lines)
        self.assertTrue(any("pass 1 not run: next.py pick wait (milestone M2 waits on open Q1" in line
                            for line in lines), lines)
        self.assertFalse(os.path.exists(os.path.join(s.root, "counter")), "no claude session ran")


class MergePickTest(unittest.TestCase):
    """An unforced `merge` pick is run like `run`: a pass that changes nothing ends the loop."""

    def test_unchanged_pass_on_a_merge_pick_ends_the_loop(self):
        s = Scratch()
        self.addCleanup(s.cleanup)
        s.add_row(id="ENG-001", title="t", milestone="none", status="in_review", pr="232")
        os.makedirs(os.path.join(s.project, "reports"))
        with open(os.path.join(s.project, "reports", "run-20261128-090000.md"), "w") as f:
            f.write("09:01 needs-you: #232 not auto-merged: checks-pending still pending\n")
        path = os.path.join(s.factory, "REPO.md")
        with open(path) as f:
            text = f.read()
        with open(path, "w") as f:
            f.write(re.sub(r"(?m)^(  maxMergeRisk:).*$", r"\1 high", text, count=1))
        discovery_off(s)
        done = s.run("scripts/next.py", s.project, env={"CODE_FACTORY_DRIVE_PASS": "1"})
        got = dict(line.split(": ", 1) for line in done.stdout.splitlines())
        self.assertEqual((got.get("pick"), got.get("forced")), ("merge", "no"), done.stdout + done.stderr)
        code, lines, _ = DriveLoopTest.drive(self, s, [UNCHANGED, UNCHANGED])
        self.assertEqual(lines_with(lines, "skipped next.py pick"), [])
        self.assertEqual(code, 0, lines)
        self.assertEqual(re.findall(r" pass \d+: .* changed=(\w+) ", "\n".join(lines)), ["no"])


class YieldTest(unittest.TestCase):
    """A live yield request from a waiting `lock.py acquire --wait` ends the loop between passes."""

    def assert_lock_free(self, s):
        done = s.run("scripts/lock.py", "acquire", s.project, "build",
                     env={"CLAUDE_CODE_SESSION_ID": "bob"})
        self.assertEqual((done.returncode, done.stdout), (0, "ACQUIRED\n"), done.stderr)

    @staticmethod
    def passes_run(s):
        counter = os.path.join(s.root, "counter")
        if not os.path.exists(counter):
            return 0
        with open(counter) as f:
            return int(f.read())

    def test_request_raised_during_a_pass_ends_the_loop_after_it(self):
        # name, yield request age written during pass 1 (None: none), answer queued during pass 1,
        # passes run, whether the loop ends for the request
        for name, age, rerun, passes, yielded in [
            ("no request", None, False, 2, False),
            ("live request", 0, False, 1, True),
            ("request older than the lease", 3600, False, 2, False),
            ("live request with an answer queued", 0, True, 1, True),
        ]:
            with self.subTest(name):
                s = Scratch()
                self.addCleanup(s.cleanup)
                first = {**CHANGED, "rerun": rerun}
                if age is not None:
                    first["yield_age"] = age
                code, lines, out = DriveLoopTest.drive(self, s, [first, UNCHANGED])
                self.assertEqual(code, 0, lines)
                self.assertEqual(self.passes_run(s), passes)
                self.assertTrue(any(" pass 1: ok " in line for line in lines), lines)
                self.assertEqual(any("waiting for the manager lock" in line for line in lines),
                                 yielded, lines)
                self.assertEqual(len(out), 1, out)
                if yielded and rerun:
                    self.assertTrue(os.path.exists(state_file(s, "rerun")))
                self.assert_lock_free(s)

    def test_live_request_at_start_runs_no_pass(self):
        s = Scratch()
        self.addCleanup(s.cleanup)
        os.makedirs(os.path.dirname(state_file(s, "yield")), exist_ok=True)
        open(state_file(s, "yield"), "w").close()
        code, lines, out = DriveLoopTest.drive(self, s, [CHANGED])
        self.assertEqual(code, 0, lines)
        self.assertEqual(self.passes_run(s), 0)
        self.assertTrue(any("stopped before pass 1: an interactive session is waiting" in line
                            for line in lines), lines)
        self.assert_lock_free(s)


def request_path(s):
    """The drive request path the question bot reads for the scratch project."""
    with mock.patch.dict(os.environ, {"XDG_STATE_HOME": s.env["XDG_STATE_HOME"]}):
        return intake.drive_request_path(s.project)


# Stands in for mv and ln on the loop's PATH. A move or link onto the drive request first records
# whether the loop's flock and the project's manager lock are free at that moment, the moment the
# request first exists. With LAND_FIRST set, a request with that content is written just before the
# real command, as control.py landing one at that moment would; with FAIL_REQUEST set, the command
# fails without touching the request. With SWEEP_ONCE set, the first such write is followed by a
# request sweep that ignores the locks: it removes the request and starts a --from-answer loop, as a
# bot that spends the request would.
WRITE_SHIM = """#!/usr/bin/env bash
real=REAL_$(basename "$0" | tr a-z A-Z)
real=${!real}
if [[ ${*: -1} == "$WATCH_REQUEST" ]]; then
  flock -n "$WATCH_FLOCK" true && f=free || f=held
  [[ -z $(python3 "$WATCH_LOCK" status "$WATCH_PROJECT") ]] && m=free || m=held
  echo "flock=$f manager=$m" >> "$WATCH_LOG"
  [[ -n ${FAIL_REQUEST:-} ]] && exit 1
  [[ -n ${LAND_FIRST:-} ]] && printf %s "$LAND_FIRST" > "$WATCH_REQUEST"
  "$real" "$@" || exit
  if [[ -n ${SWEEP_ONCE:-} && ! -e $SWEEP_ONCE ]]; then
    : > "$SWEEP_ONCE"
    rm -f "$WATCH_REQUEST"
    env -u CODE_FACTORY_LOCK_OWNER -u CODE_FACTORY_DRIVE_PASS \\
      bash "$WATCH_LOOP" --from-answer "$WATCH_PROJECT" >> "$SWEEP_OUT" 2>&1
  fi
  exit 0
fi
exec "$real" "$@"
"""


class DeferredDriveTest(unittest.TestCase):
    """The loop leaves a drive request once it has released its locks, when an interactive manager
    holds the manager lock under --from-answer or when the loop yields to a waiting interactive
    session.

    The bot-to-loop chain is verified in two halves joined at the request path: this is the loop half,
    the request landing where bot/intake.py drive_request_path says; the bot half, a sweep that leaves
    the request while the interactive holder is live and starts one drive after its release, is
    RequestLoopTest in bot/tests/test_discord.py."""

    def scratch(self):
        s = Scratch()
        self.addCleanup(s.cleanup)
        for name in ("mv", "ln"):
            shim = os.path.join(s.root, "bin", name)
            with open(shim, "w") as f:
                f.write(WRITE_SHIM)
            os.chmod(shim, os.stat(shim).st_mode | stat.S_IXUSR)
        return s

    @staticmethod
    def env(s):
        return {
            "REAL_MV": shutil.which("mv"),
            "REAL_LN": shutil.which("ln"),
            "WATCH_REQUEST": request_path(s),
            "WATCH_FLOCK": state_file(s, "lock"),
            "WATCH_LOCK": os.path.join(PLUGIN_ROOT, "scripts", "lock.py"),
            "WATCH_LOOP": os.path.join(PLUGIN_ROOT, "scripts", "drive-loop.sh"),
            "WATCH_PROJECT": s.project,
            "WATCH_LOG": os.path.join(s.root, "watch.log"),
        }

    @staticmethod
    def watched(s):
        path = os.path.join(s.root, "watch.log")
        if not os.path.exists(path):
            return []
        with open(path) as f:
            return f.read().splitlines()

    @staticmethod
    def requests(s):
        """The state dir's request files and request temp files."""
        state = os.path.dirname(state_file(s, "lock"))
        return sorted(n for n in os.listdir(state) if "request" in n)

    def hold(self, s, holder):
        done = s.run("scripts/lock.py", "acquire", s.project, "retro", env=holder)
        self.assertEqual((done.returncode, done.stdout), (0, "ACQUIRED\n"), done.stderr)

    def test_a_held_manager_lock_under_from_answer(self):
        # name, holder env, request left, the stdout line's start, lock states when the request appeared
        for name, holder, left, says, watched in [
            ("interactive holder", {"CLAUDE_CODE_SESSION_ID": "bob"}, True,
             "an interactive manager holds test; the drive is deferred until it releases the lock: "
             "interactive manager (owner bob), mode retro", ["flock=free manager=held"]),
            ("drive-loop holder", {"CODE_FACTORY_LOCK_OWNER": "drive-other"}, False,
             "a manager is already running for test; it routes the answer before it ends: "
             "drive manager (owner drive-other), mode retro", []),
        ]:
            with self.subTest(name):
                s = self.scratch()
                self.hold(s, holder)
                done = DriveLoopTest.start(s, [CHANGED], ("--from-answer",), **self.env(s))
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(calls(s), [], "no claude session ran")
                [line] = done.stdout.splitlines()
                self.assertTrue(line.startswith(says), line)
                self.assertEqual("routes the answer" in line, not left, line)
                self.assertEqual(os.path.exists(request_path(s)), left)
                self.assertEqual(self.watched(s), watched)
                if left:
                    with open(request_path(s)) as f:
                        self.assertRegex(f.read(), r"^at=\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d[+-]\d{4}\nsource=drive-loop\n$")

    def test_a_second_deferral_replaces_the_request(self):
        s = self.scratch()
        self.hold(s, {"CLAUDE_CODE_SESSION_ID": "bob"})
        for _ in range(2):
            done = DriveLoopTest.start(s, [CHANGED], ("--from-answer",), **self.env(s))
            self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len(self.watched(s)), 2)
        self.assertEqual(self.requests(s), [os.path.basename(request_path(s))])

    def test_a_yield_stop_leaves_a_request_after_releasing_its_locks(self):
        # name, yield request live before the loop starts, steps, passes run, request left
        for name, before, steps, passes, left in [
            ("yield before pass 1", True, [CHANGED], 0, True),
            ("yield before pass 2", False, [{**CHANGED, "yield_age": 0}, UNCHANGED], 1, True),
            ("normal end without a yield", False, [CHANGED, UNCHANGED], 2, False),
        ]:
            with self.subTest(name):
                s = self.scratch()
                if before:
                    os.makedirs(os.path.dirname(state_file(s, "yield")), exist_ok=True)
                    open(state_file(s, "yield"), "w").close()
                done = DriveLoopTest.start(s, steps, **self.env(s))
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(YieldTest.passes_run(s), passes)
                self.assertEqual(os.path.exists(request_path(s)), left)
                self.assertEqual(self.watched(s), ["flock=free manager=free"] if left else [])

    def test_a_start_during_a_yielding_pass_loses_no_request(self):
        s = self.scratch()
        nested = os.path.join(s.root, "nested.jsonl")
        steps = [{**CHANGED, "yield_age": 0, "start_from_answer": True}, UNCHANGED]
        done = DriveLoopTest.start(s, steps, STUB_NESTED=nested, SWEEP_ONCE=os.path.join(s.root, "swept"),
                                   SWEEP_OUT=os.path.join(s.root, "sweep.out"), **self.env(s))
        self.assertEqual(done.returncode, 0, done.stderr)
        with open(nested) as f:
            self.assertEqual([json.loads(line) for line in f],
                             [[0, "loop already running for test; queued one more pass\n"]])
        self.assertTrue(os.path.exists(os.path.join(s.root, "swept")), "the sweep ran")
        self.assertTrue(os.path.exists(request_path(s)))

    EXITS = ("held interactive lock", "yield before pass 1", "yield before pass 2")

    def end_at(self, s, exit, flags=(), **env):
        """Runs a loop with flags to one of EXITS and returns the finished process."""
        steps = [CHANGED]
        if exit == "held interactive lock":
            self.hold(s, {"CLAUDE_CODE_SESSION_ID": "bob"})
            flags = ("--from-answer", *flags)
        elif exit == "yield before pass 1":
            os.makedirs(os.path.dirname(state_file(s, "yield")), exist_ok=True)
            open(state_file(s, "yield"), "w").close()
        else:
            steps = [{**CHANGED, "yield_age": 0}, UNCHANGED]
            # An answered item, so next.py lean has a pick and a lean loop runs pass 1.
            with open(os.path.join(s.project, "QUESTIONS.md"), "w") as f:
                f.write("\n\nnext: Q2\n\n## Q1: q\nkind: decision\nanswered: 2026-11-18T00:00Z test\n\n"
                        "### Answer\nyes\n")
        return DriveLoopTest.start(s, steps, flags, **self.env(s), **env)

    @staticmethod
    def own_request(lean):
        return (r"^at=\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d[+-]\d{4}\nsource=drive-loop\n"
                + ("lean=yes\n" if lean else "") + "$")

    def read_request(self, s):
        self.assertEqual(self.requests(s), [os.path.basename(request_path(s))])
        with open(request_path(s)) as f:
            return f.read()

    def test_a_lean_loop_leaves_a_lean_request(self):
        for exit in self.EXITS:
            for flags in ((), ("--lean",)):
                with self.subTest(exit=exit, flags=flags):
                    s = self.scratch()
                    done = self.end_at(s, exit, flags)
                    self.assertEqual(done.returncode, 0, done.stderr)
                    self.assertEqual(YieldTest.passes_run(s), 1 if exit == "yield before pass 2" else 0)
                    self.assertRegex(self.read_request(s), self.own_request(bool(flags)))

    def test_a_full_request_is_never_downgraded(self):
        full = "at=2026-11-18T17:02:11-0800\nsource=Discord\n"
        lean = "at=2026-11-18T17:02:11-0800\nsource=drive-loop\nlean=yes\n"
        # exit, loop flags, request there before the loop, request landing just before the write,
        # content after (None: the loop's own full request)
        for exit, flags, before, lands, after in [
            ("held interactive lock", ("--lean",), full, None, full),
            ("yield before pass 1", ("--lean",), full, None, full),
            ("yield before pass 2", ("--lean",), None, full, full),
            ("held interactive lock", (), lean, None, None),
            ("yield before pass 1", (), lean, None, None),
            ("yield before pass 2", (), None, lean, None),
        ]:
            with self.subTest(exit=exit, flags=flags, before=before, lands=lands):
                s = self.scratch()
                if before:
                    os.makedirs(os.path.dirname(request_path(s)), exist_ok=True)
                    with open(request_path(s), "w") as f:
                        f.write(before)
                done = self.end_at(s, exit, flags, LAND_FIRST=lands)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(len(self.watched(s)), 1, "the loop wrote its request")
                if after:
                    self.assertEqual(self.read_request(s), after)
                else:
                    self.assertRegex(self.read_request(s), self.own_request(False))

    def test_a_failed_request_write_is_reported(self):
        for exit in self.EXITS:
            for flags in ((), ("--lean",)):
                with self.subTest(exit=exit, flags=flags):
                    s = self.scratch()
                    done = self.end_at(s, exit, flags, FAIL_REQUEST="1")
                    self.assertEqual(len(self.watched(s)), 1, "the loop tried to write its request")
                    self.assertEqual(done.returncode, 1, done.stdout)
                    self.assertIn("drive-loop.sh: could not write the drive request %s; the drive will not "
                                  "resume from it" % request_path(s), done.stderr.splitlines())
                    self.assertEqual(self.requests(s), [])


class LoopLockTest(unittest.TestCase):
    """No claude session inherits the loop's lock descriptor, so a process it leaves running cannot
    keep the loop's flock after the loop ends."""

    def test_lingering_process_does_not_hold_the_loop_lock(self):
        # name, steps, scanners due, prompts the stub must see
        for name, steps, due, want in [
            ("left by a pass", [{**CHANGED, "linger": True, "linger_s": 8}, UNCHANGED], (),
             [PASS, PASS]),
            ("left by the discovery session", [{**CHANGED, "linger": True, "linger_s": 8}, UNCHANGED],
             ("standalone",), [DISCOVER, PASS]),
        ]:
            with self.subTest(name):
                s = Scratch()
                self.addCleanup(s.cleanup)
                code, lines, _ = DriveLoopTest.drive(self, s, steps, due=due)
                self.assertEqual(code, 0, lines)
                self.assertEqual(prompts(s), want)
                with open(os.path.join(s.root, "linger.pid")) as f:
                    [pid] = [int(line) for line in f.read().split()]
                self.addCleanup(subprocess.run, ["kill", str(pid)], capture_output=True)
                with open(state_file(s, "lock")) as f:
                    fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                with open("/proc/%d/stat" % pid) as f:
                    self.assertNotEqual(f.read().rsplit(")", 1)[1].split()[0], "Z")


MALFORMED = [
    ("raw", "not json"),
    ("raw", "[1, 2]"),
    ("raw", '"text"'),
    ("raw", '{"type": "assistant", "message": "x"}'),
    ("raw", '{"type": "assistant", "parent_tool_use_id": null, "message": {"content": [7, '
            '{"type": "tool_use", "name": "Agent", "id": 3, "input": {"run_in_background": true}}]}}'),
    ("raw", '{"type": "user", "parent_tool_use_id": null, "message": {"content": null}}'),
    ("raw", '{"type": "system", "subtype": "task_notification", "tool_use_id": 5}'),
]

# name, agent events before the result, agent events after it, unfinished count in the issue line
# (None: no line), launches the line names, launches it must not name
UNFINISHED_CASES = [
    ("background agent left running", [("bg", "a1")], [], 1, ["agent a1"], []),
    ("foreground agents only", [("fg", "a1"), ("fg", "a2")], [], None, [], []),
    ("background agent completed by a user-message notification",
     [("bg", "a1"), ("note", "a1")], [], None, [], []),
    ("background agent completed by a system task_notification",
     [("bg", "a1"), ("sys_note", "a1")], [], None, [], []),
    ("only the second of two launches completed",
     [("bg", "a1"), ("bg", "a2"), ("note", "a2")], [], 1, ["agent a1"], ["agent a2"]),
    ("repeated notification for one completed launch",
     [("bg", "a1"), ("note", "a1"), ("note", "a1")], [], None, [], []),
    ("repeated notification for the first of two launches",
     [("bg", "a1"), ("bg", "a2"), ("note", "a1"), ("note", "a1")], [], 1, ["agent a2"], ["agent a1"]),
    ("notification after the result event", [("bg", "a1")], [("note", "a1")], 1, ["agent a1"], []),
    ("background launch by a subagent", [("sub_bg", "a1")], [], None, [], []),
    ("malformed lines beside an unfinished launch", MALFORMED + [("bg", "a1")], [], 1, ["agent a1"], []),
]


def issue_counts(lines):
    return [int(re.search(r" issue: \D*(\d+)", line).group(1)) for line in lines if " issue: " in line]


def changed_values(lines):
    return re.findall(r" pass \d+: .* changed=(\w+) ", "\n".join(lines))


def unfinished(*names):
    return {"agents": [("bg", name) for name in names]}


def passes_run(s):
    with open(os.path.join(s.root, "counter")) as f:
        return int(f.read())


class UnfinishedAgentTest(unittest.TestCase):
    """A pass that ends with a background agent still running is logged and, when ok, rerun."""

    def scratch(self, forced=False):
        s = Scratch()
        self.addCleanup(s.cleanup)
        if forced:
            with open(os.path.join(s.factory, "BACKLOG.md"), "w") as f:
                f.write("# Backlog\n\n- (standalone bug) Priority: low. x breaks.\n")
        return s

    def test_unfinished_background_agents(self):
        for name, before, after, count, named, unnamed in UNFINISHED_CASES:
            with self.subTest(name):
                s = self.scratch()
                first = {"cost": 0.5, "agents": before, "after_result": after}
                code, lines, _ = DriveLoopTest.drive(self, s, [first, UNCHANGED])
                self.assertEqual(code, 0, lines)
                self.assertTrue(any(" pass 1: ok " in line and " total=0.5 " in line for line in lines), lines)
                self.assertEqual(issue_counts(lines), [] if count is None else [count], lines)
                self.assertEqual(changed_values(lines), ["no"] if count is None else ["yes", "no"])
                issue = "\n".join(line for line in lines if " issue: " in line)
                for launch in named:
                    self.assertIn(launch, issue)
                for launch in unnamed:
                    self.assertNotIn(launch, issue)

    def test_unfinished_pass_with_forced_pick_is_not_a_skip(self):
        s = self.scratch(forced=True)
        code, lines, _ = DriveLoopTest.drive(
            self, s, [unfinished("a1"), unfinished("a2"), UNCHANGED], CODE_FACTORY_DRIVE_MAX="2")
        skipped = any("skipped next.py pick" in line for line in lines)
        self.assertEqual((code, passes_run(s), skipped), (0, 2, False), lines)

    def test_every_pass_unfinished_stops_at_the_cap(self):
        s = self.scratch()
        code, lines, _ = DriveLoopTest.drive(
            self, s, [unfinished("a%d" % i) for i in range(5)], CODE_FACTORY_DRIVE_MAX="3")
        capped = any("stopped at the 3-pass cap" in line for line in lines)
        self.assertEqual((code, passes_run(s), issue_counts(lines), capped), (0, 3, [1, 1, 1], True), lines)

    def test_failed_pass_keeps_its_path(self):
        # name, steps without a launch; each is run again with an unfinished launch added to its
        # failed passes, and the two runs must end the same way
        for name, steps in [
            ("two error results in a row", [FAILED, FAILED, UNCHANGED]),
            ("error result then an ok pass", [FAILED, UNCHANGED]),
            ("no result then an ok pass", [{"no_result": True}, UNCHANGED]),
            ("two passes without a result", [{"no_result": True}, {"no_result": True}, UNCHANGED]),
        ]:
            with self.subTest(name):
                outcomes = []
                for launch in (False, True):
                    s = self.scratch()
                    run = [{**step, **unfinished("a1")} if launch and step else step for step in steps]
                    code, lines, _ = DriveLoopTest.drive(self, s, run)
                    outcomes.append((code, passes_run(s), changed_values(lines),
                                     os.path.exists(state_file(s, "rerun")),
                                     [line[6:] for line in lines if "stopped" in line]))
                    if launch:
                        self.assertEqual(issue_counts(lines),
                                         [] if "no_result" in steps[0] else [1] * steps.count(FAILED))
                self.assertEqual(outcomes[0], outcomes[1])


TUNNEL = "API Error: Unable to connect (ERR_PROXY_TUNNEL: 403 Forbidden)"
REFUSED = {**FAILED, "result_text": TUNNEL}
PASS_FAILED = "stopped: pass failed (error); answers are still waiting"


def quoted(kind, text):
    """A raw stream line of event type kind whose content carries text."""
    content = [{"type": "tool_result", "tool_use_id": "t1", "content": text}] if kind == "user" \
        else [{"type": "text", "text": text}]
    return ("raw", json.dumps({"type": kind, "parent_tool_use_id": None,
                               "message": {"role": kind, "content": content}}))


# name, steps, exit code, claude sessions started, stop line (None: the loop goes on)
PROXY_CASES = [
    ("refused tunnel in the result text stops after one pass", [REFUSED, UNCHANGED], 1, 1, "proxy"),
    ("refused tunnel on the retry stops there", [FAILED, REFUSED, UNCHANGED], 1, 2, "proxy"),
    ("string in a non-JSON line is retried", [{**FAILED, "agents": [("raw", TUNNEL)]}, FAILED, UNCHANGED],
     1, 2, PASS_FAILED),
    ("string in a tool result is retried", [{**FAILED, "agents": [quoted("user", TUNNEL)]}, FAILED, UNCHANGED],
     1, 2, PASS_FAILED),
    ("string in assistant text is retried",
     [{**FAILED, "agents": [quoted("assistant", TUNNEL)]}, FAILED, UNCHANGED], 1, 2, PASS_FAILED),
    ("string in an earlier result event is retried",
     [{**FAILED, "agents": [("raw", json.dumps({"type": "result", "is_error": True, "result": TUNNEL}))]},
      FAILED, UNCHANGED], 1, 2, PASS_FAILED),
    ("string after the result event is retried",
     [{**FAILED, "after_result": [("raw", TUNNEL)]}, FAILED, UNCHANGED], 1, 2, PASS_FAILED),
    ("string with no result event is retried",
     [{"no_result": True, "agents": [("raw", TUNNEL)]}, FAILED, UNCHANGED], 1, 2, PASS_FAILED),
    ("failed pass without the string is retried then stops", [FAILED, FAILED, UNCHANGED], 1, 2, PASS_FAILED),
    ("ok pass whose result text holds the string goes on", [{**CHANGED, "result_text": TUNNEL}, UNCHANGED],
     0, 2, None),
]


class ProxyRefusedTest(unittest.TestCase):
    """A failed pass whose last result text says the sandbox proxy refused the tunnel stops the loop."""

    def test_proxy_refused_pass(self):
        for name, steps, code, sessions, stop in PROXY_CASES:
            with self.subTest(name):
                s = Scratch()
                self.addCleanup(s.cleanup)
                got_code, lines, _ = DriveLoopTest.drive(self, s, steps)
                stops = [line[6:] for line in lines if " stopped" in line]
                self.assertEqual((got_code, passes_run(s)), (code, sessions), lines)
                if stop == "proxy":
                    self.assertIn("sandbox proxy refused the model API connection", " ".join(stops))
                    self.assertIn(" run python3 %s/scripts/allow.py --with-network " % os.path.realpath(PLUGIN_ROOT),
                                  " ".join(stops))
                    self.assertNotIn("allow.sh", " ".join(stops))
                elif stop is not None:
                    self.assertEqual(stops, [stop], lines)
                if stop is not None:
                    self.assertTrue(os.path.exists(state_file(s, "rerun")))


def calls(s):
    """Each claude session's recorded argv and env, in order."""
    path = os.path.join(s.root, "calls.jsonl")
    if not os.path.exists(path):
        return []
    with open(path) as f:
        return [json.loads(line) for line in f]


def flag_value(argv, flag):
    return argv[argv.index(flag) + 1] if flag in argv else None


def top(tokens=None, **usage):
    """A top-level assistant usage event; tokens alone is input_tokens."""
    return [None, {"input_tokens": tokens, **usage} if tokens is not None else usage]


def over(tokens=125000):
    """A step that reaches the cap and runs the real pass-context.py check."""
    return {"usage": [top(tokens)], "check": True}


def cap_lines(lines):
    return [line[6:] for line in lines if " cap: " in line]


def header(lines):
    return next(line for line in lines if line.startswith("# drive loop: "))


FOREIGN = {"id": "foreign@market", "enabled": True}
FOREIGN_OFF = {"id": "idle@market", "enabled": False}
OURS = {"id": "code-factory@x", "enabled": True}

# name, plugin list stdout, its exit code, --settings enabledPlugins map (None: the session's --settings holds only the hook, the driver gets no --settings),
# whether the code-factory install serves the command (no --plugin-dir)
PLUGIN_LIST_CASES = [
    ("enabled foreign plugin is disabled", json.dumps([FOREIGN, FOREIGN_OFF, OURS]), 0,
     {"foreign@market": False}, True),
    ("no enabled foreign plugin", json.dumps([FOREIGN_OFF, OURS]), 0, None, True),
    ("no code-factory install", json.dumps([FOREIGN]), 0, {"foreign@market": False}, False),
    ("plugin list fails", json.dumps([FOREIGN, OURS]), 1, None, False),
    ("plugin list prints non-JSON", "not json", 0, None, False),
]


def guard_command(root, name):
    """The hook command the loop builds for a guard: the `.py` through python3 when `root` holds it, else the `.sh`."""
    py = os.path.join(root, "scripts", name + ".py")
    if os.path.isfile(py):
        return "python3 " + py
    return "bash " + os.path.join(root, "scripts", name + ".sh")


def session_hooks():
    guards = [guard_command(PLUGIN_ROOT, name) for name in ("agent-cap-guard", "agent-foreground-guard", "agent-phase")]
    return {"PreToolUse": [{"matcher": "Agent", "hooks": [{"type": "command", "command": g} for g in guards]}]}


def without_hook(argv):
    """The session's flags with the hook registration dropped from --settings, as the driver gets them."""
    argv = list(argv)
    at = argv.index("--settings")
    settings = json.loads(argv[at + 1])
    del settings["hooks"]
    if settings:
        argv[at + 1] = json.dumps(settings)
    else:
        del argv[at:at + 2]
    return argv


class SessionLaunchTest(unittest.TestCase):
    """Every session loads only code-factory and gets the loop's stream path and cap."""

    def test_session_flags_and_env(self):
        for name, plugins, rc, disabled, installed in PLUGIN_LIST_CASES:
            with self.subTest(name):
                s = Scratch()
                self.addCleanup(s.cleanup)
                _, lines, _ = DriveLoopTest.drive(
                    self, s, [UNCHANGED], STUB_PLUGINS=plugins, STUB_PLUGINS_RC=str(rc))
                sessions = calls(s)
                self.assertEqual(len(sessions), 1, lines)
                argv, env = sessions[0]["argv"], sessions[0]["env"]
                self.assertIn("--strict-mcp-config", argv)
                self.assertEqual(json.loads(flag_value(argv, "--mcp-config")), {"mcpServers": {}})
                settings = json.loads(flag_value(argv, "--settings"))
                self.assertEqual(settings.get("enabledPlugins"), disabled)
                self.assertEqual(settings["hooks"], session_hooks())
                self.assertEqual(flag_value(argv, "--plugin-dir"), None if installed else PLUGIN_ROOT)
                self.assertIn("plugin %s," % ("installed" if installed else PLUGIN_ROOT), header(lines))
                self.assertEqual(env, {
                    "CODE_FACTORY_DRIVE_PASS": "1",
                    "CODE_FACTORY_DRIVE_STREAM": state_file(s, "out"),
                    "CODE_FACTORY_DRIVE_CONTEXT_CAP": "120000",
                    "CODE_FACTORY_DRIVE_USAGE_CAP": "off",
                    "CODE_FACTORY_DRIVE_PROJECT": s.project,
                    "CODE_FACTORY_DRIVE_PHASE": "drive-loop pass 1 of 20",
                    "ENABLE_CLAUDEAI_MCP_SERVERS": "false",
                })


def usage_event(utilization):
    return json.dumps({"type": "rate_limit_event", "rate_limit_info": {"unifiedWindows": {"five_hour": {
        "utilization": utilization, "resetsAt": int(time.time()) + 3600}}}})


def probes(s):
    path = os.path.join(s.root, "probes.jsonl")
    if not os.path.exists(path):
        return 0
    with open(path) as f:
        return len(f.read().splitlines())


class UsageCapTest(unittest.TestCase):
    """No pass starts while a usage window is at or over the cap; waits are capped at LIMIT_WAIT."""

    def drive(self, steps, probe, **env):
        s = Scratch()
        self.addCleanup(s.cleanup)
        env = {"CODE_FACTORY_DRIVE_USAGE_CAP": "0.9", "CODE_FACTORY_DRIVE_LIMIT_WAIT": "0",
               "STUB_PROBE": probe, **env}
        code, lines, _ = DriveLoopTest.drive(self, s, steps, **env)
        return s, code, lines

    @staticmethod
    def pauses(lines):
        return [line[6:] for line in lines if "paused until" in line or "stopped:" in line]

    def test_a_pass_that_ends_over_the_cap_waits_then_resumes(self):
        over = {"agents": [["raw", usage_event(0.95)]]}
        s, code, lines = self.drive([over, UNCHANGED], "0.1")
        self.assertEqual(code, 0, lines)
        self.assertEqual(len(calls(s)), 2, lines)
        self.assertEqual(changed_values(lines), ["yes", "no"])
        pauses = self.pauses(lines)
        self.assertEqual(len(pauses), 1, lines)
        self.assertTrue(pauses[0].startswith("usage cap before pass 2: five_hour at 95% of 90%; paused until "),
                        lines)
        # One probe before pass 1 (no reading yet), one after the wait; none after pass 2 ended the loop.
        self.assertEqual(probes(s), 2)

    def test_a_reading_under_the_cap_needs_no_probe(self):
        under = {**CHANGED, "agents": [["raw", usage_event(0.5)]]}
        s, code, lines = self.drive([under, UNCHANGED], "0.1")
        self.assertEqual((code, self.pauses(lines)), (0, []), lines)
        self.assertEqual(probes(s), 1)

    def test_three_waits_in_a_row_stop_the_loop_before_any_pass(self):
        s, code, lines = self.drive([UNCHANGED], "0.97")
        self.assertEqual(code, 1, lines)
        self.assertEqual(calls(s), [])
        pauses = self.pauses(lines)
        self.assertEqual(len(pauses), 4, lines)
        self.assertEqual(pauses[-1], "stopped: usage cap before pass 1: five_hour at 97% of 90% after 3 waits")
        self.assertEqual(probes(s), 4)

    def test_cap_off_runs_no_probe(self):
        over = {"agents": [["raw", usage_event(0.99)]]}
        s, code, lines = self.drive([over], "0.99", CODE_FACTORY_DRIVE_USAGE_CAP="off")
        self.assertEqual((code, self.pauses(lines), probes(s)), (0, [], 0), lines)

    def test_a_bad_cap_exits_before_any_lock(self):
        s = Scratch()
        self.addCleanup(s.cleanup)
        done = DriveLoopTest.start(s, [UNCHANGED], CODE_FACTORY_DRIVE_USAGE_CAP="1.5")
        self.assertEqual(done.returncode, 2, done.stderr)
        self.assertIn("CODE_FACTORY_DRIVE_USAGE_CAP", done.stderr)
        self.assertEqual(calls(s), [])


class CapValidationTest(unittest.TestCase):
    """CODE_FACTORY_DRIVE_CONTEXT_CAP is checked before the loop takes any lock."""

    def test_accepted_values(self):
        # name, env value (None: unset), header cap, session env cap
        for name, value, shown, session in [
            ("unset", None, "400000", "400000"),
            ("empty", "", "400000", "400000"),
            ("zero turns it off", "0", "off", "0"),
            ("the floor itself", "100000", "100000", "100000"),
        ]:
            with self.subTest(name):
                s = Scratch()
                self.addCleanup(s.cleanup)
                done = DriveLoopTest.start(s, [UNCHANGED], CODE_FACTORY_DRIVE_CONTEXT_CAP=value)
                self.assertEqual(done.returncode, 0, done.stderr)
                with open(done.stdout.strip().splitlines()[-1]) as f:
                    lines = f.read().splitlines()
                self.assertTrue(header(lines).endswith(", context cap %s)" % shown), lines)
                self.assertEqual(calls(s)[0]["env"]["CODE_FACTORY_DRIVE_CONTEXT_CAP"], session)

    def test_rejected_values(self):
        for value in ("99999", "-120000", "120000x"):
            for held in (False, True):
                with self.subTest(value=value, loop_lock_held=held):
                    s = Scratch()
                    self.addCleanup(s.cleanup)
                    if held:
                        # A loop that takes its flock first would exit 1 here, not 2.
                        os.makedirs(os.path.dirname(state_file(s, "lock")), exist_ok=True)
                        holder = open(state_file(s, "lock"), "w")
                        self.addCleanup(holder.close)
                        fcntl.flock(holder, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    done = DriveLoopTest.start(s, [UNCHANGED], CODE_FACTORY_DRIVE_CONTEXT_CAP=value)
                    self.assertEqual(done.returncode, 2, done.stderr)
                    self.assertIn("CODE_FACTORY_DRIVE_CONTEXT_CAP must be 0 or at least 100000: %s"
                                  % value, done.stderr)
                    self.assertEqual(calls(s), [])
                    reports = os.path.join(s.project, "reports")
                    logs = os.listdir(reports) if os.path.isdir(reports) else []
                    self.assertEqual([f for f in logs if f.startswith("drive-")], [])
                    if not held:
                        YieldTest.assert_lock_free(self, s)


class ContextCapTest(unittest.TestCase):
    """A pass that stops at the cap is logged, counts as changed, and two unchanged ones stop the loop."""

    def test_cap_hit_through_pass_context(self):
        s = Scratch()
        self.addCleanup(s.cleanup)
        code, lines, _ = DriveLoopTest.drive(self, s, [over(125000), UNCHANGED])
        self.assertEqual(code, 0, lines)
        self.assertEqual(cap_lines(lines), ["cap: pass 1 ended at context 125000 (cap 120000)"])
        self.assertEqual(passes_run(s), 2)
        self.assertEqual(changed_values(lines), ["yes", "no"])

    def test_capped_count(self):
        # name, steps, exit code, passes run, whether the two-cap stop line is logged
        for name, steps, code, passes, stopped in [
            ("two unchanged cap passes", [over(), over(), UNCHANGED], 1, 2, True),
            ("a cap pass that changes state between", [over(), {**over(), **CHANGED}, over(), UNCHANGED],
             0, 4, False),
            ("an ok pass without a cap hit between", [over(), unfinished("a1"), over(), UNCHANGED],
             0, 4, False),
            ("unfinished agents on both cap passes", [{**over(), **unfinished("a1")},
                                                     {**over(), **unfinished("a2")}, UNCHANGED], 1, 2, True),
            ("a failed cap pass between", [over(), {**over(), **FAILED}, over(), UNCHANGED], 1, 3, True),
        ]:
            with self.subTest(name):
                s = Scratch()
                self.addCleanup(s.cleanup)
                got, lines, _ = DriveLoopTest.drive(self, s, steps)
                stop = any("stopped: two passes in a row hit the context cap without changing state" in line
                           for line in lines)
                self.assertEqual((got, passes_run(s), stop), (code, passes, stopped), lines)

    def test_cap_pass_under_a_forced_pick_is_not_a_skip(self):
        # The same unchanged pass without the cap is a skip, so the pick is forced.
        for capped in (False, True):
            with self.subTest(capped=capped):
                s = Scratch()
                self.addCleanup(s.cleanup)
                with open(os.path.join(s.factory, "BACKLOG.md"), "w") as f:
                    f.write("# Backlog\n\n- (standalone bug) Priority: low. x breaks.\n")
                code, lines, _ = DriveLoopTest.drive(
                    self, s, [over() if capped else UNCHANGED], CODE_FACTORY_DRIVE_MAX="1")
                self.assertEqual(len(cap_lines(lines)), int(capped), lines)
                self.assertEqual(any("pass 1 skipped next.py pick" in line for line in lines), not capped, lines)

    def test_failed_cap_pass_keeps_its_path(self):
        for name, steps in [
            ("two error results in a row", [FAILED, FAILED, UNCHANGED]),
            ("error result then an ok pass", [FAILED, UNCHANGED]),
            ("no result then an ok pass", [{"no_result": True}, UNCHANGED]),
        ]:
            with self.subTest(name):
                outcomes = []
                for capped in (False, True):
                    s = Scratch()
                    self.addCleanup(s.cleanup)
                    run = [{**step, **over()} if capped and step else step for step in steps]
                    code, lines, _ = DriveLoopTest.drive(self, s, run)
                    outcomes.append((code, passes_run(s), changed_values(lines),
                                     [line[6:] for line in lines if "stopped" in line]))
                    if capped:
                        failures = len([step for step in steps if step])
                        self.assertEqual(len(cap_lines(lines)), failures, lines)
                self.assertEqual(outcomes[0], outcomes[1])

    def test_marker_paths(self):
        # name, how the marker path is prepared before the loop, whether it is logged as not regular
        for name, kind, irregular in [
            ("regular file left by an earlier run", "file", False),
            ("directory", "dir", True),
            ("symlink to a marker-shaped file", "symlink", True),
            ("fifo", "fifo", True),
        ]:
            with self.subTest(name):
                s = Scratch()
                self.addCleanup(s.cleanup)
                marker = state_file(s, "out.cap")
                target = os.path.join(s.root, "target")
                os.makedirs(os.path.dirname(marker), exist_ok=True)
                with open(target, "w") as f:
                    f.write("130000 120000\n")
                if kind == "file":
                    shutil.copy(target, marker)
                elif kind == "dir":
                    os.mkdir(marker)
                elif kind == "symlink":
                    os.symlink(target, marker)
                else:
                    os.mkfifo(marker)
                self.assertTrue(os.path.lexists(marker))
                _, lines, _ = DriveLoopTest.drive(self, s, [UNCHANGED])
                self.assertEqual(cap_lines(lines), [], lines)
                issue = "issue: cap marker %s is not a regular file; cap not read" % marker
                self.assertEqual([line[6:] for line in lines if " issue: " in line],
                                 [issue] if irregular else [], lines)
                self.assertEqual(os.path.lexists(marker), irregular)
                with open(target) as f:
                    self.assertEqual(f.read(), "130000 120000\n")

    def test_malformed_marker_is_a_hit(self):
        for content in ("garbage", "130000", "1 2 3", "", "1 2\n3 4\n"):
            with self.subTest(content=content):
                s = Scratch()
                self.addCleanup(s.cleanup)
                _, lines, _ = DriveLoopTest.drive(
                    self, s, [{"usage": [top(50000)], "marker": content}, UNCHANGED])
                self.assertEqual(cap_lines(lines), ["cap: pass 1 ended at context 50000 (cap 120000)"])
                self.assertEqual(changed_values(lines), ["yes", "no"])

    def test_peak_over_the_cap_without_a_marker(self):
        # name, cap env, peak tokens, whether the check runs, expected issue line
        for name, cap, tokens, check, issue in [
            ("at the cap", "120000", 120000, False,
             "issue: pass 1 passed the context cap (120000 >= 120000) without stopping at a checkpoint"),
            ("below the cap", "120000", 119999, False, None),
            ("cap off", "0", 130000, True, None),
        ]:
            with self.subTest(name):
                s = Scratch()
                self.addCleanup(s.cleanup)
                _, lines, _ = DriveLoopTest.drive(
                    self, s, [{"usage": [top(tokens)], "check": check}], CODE_FACTORY_DRIVE_CONTEXT_CAP=cap)
                self.assertEqual(cap_lines(lines), [])
                self.assertEqual([line[6:] for line in lines if " issue: " in line],
                                 [issue] if issue else [], lines)
                self.assertEqual(changed_values(lines), ["no"])


class PassLineTest(unittest.TestCase):
    """The pass line's context= field and the init check for anything beyond code-factory."""

    def test_context_peak(self):
        # name, usage events, context= value
        for name, usage, peak in [
            ("sums the three input fields",
             [top(1000, cache_creation_input_tokens=1000, cache_read_input_tokens=3000)], "5000"),
            ("an absent field counts as 0", [top(cache_read_input_tokens=6000)], "6000"),
            ("largest, not last", [top(7000), top(2000)], "7000"),
            ("sub-agent event ignored", [top(3000), ["toolu_1", {"input_tokens": 900000}]], "3000"),
            ("output tokens not added", [top(3000, output_tokens=999999)], "3000"),
            ("no usage object", [[None, None]], "-"),
            ("no assistant event", [], "-"),
        ]:
            with self.subTest(name):
                s = Scratch()
                self.addCleanup(s.cleanup)
                _, lines, _ = DriveLoopTest.drive(self, s, [{"usage": usage}])
                [line] = [line for line in lines if " pass 1: " in line]
                self.assertRegex(line, r" turns=1 context=%s \| headline 0$" % re.escape(peak))

    def test_loaded_extras(self):
        plugins = [{"name": "code-factory", "source": "code-factory@x"},
                   {"name": "cc-plugin-docs", "source": "cc-plugin-docs@builtin"},
                   {"name": "acme", "source": "acme@market"}]
        # name, init fields (None: no init event), expected issue line
        for name, init, issue in [
            ("foreign plugin and an MCP server", {"plugins": plugins, "mcp_servers": [{"name": "srv"}]},
             "issue: pass 1 loaded more than code-factory: plugins acme; mcp srv"),
            ("only code-factory and builtins", {"plugins": plugins[:2], "mcp_servers": []}, None),
            ("MCP server only, malformed entries skipped",
             {"plugins": "x", "mcp_servers": [5, {"name": 3}, {"name": "srv"}]},
             "issue: pass 1 loaded more than code-factory: plugins none; mcp srv"),
            ("no init event", None, None),
        ]:
            with self.subTest(name):
                outcomes = []
                for extras in (False, True):
                    s = Scratch()
                    self.addCleanup(s.cleanup)
                    first = {**CHANGED, **(init or {})} if extras else dict(CHANGED)
                    if extras and init is None:
                        first["no_init"] = True
                    code, lines, _ = DriveLoopTest.drive(self, s, [first, UNCHANGED])
                    outcomes.append((code, passes_run(s), [re.sub(r"^\d\d:\d\d ", "", line)
                                                           for line in lines if " pass " in line
                                                           and " issue: " not in line]))
                    if extras:
                        self.assertEqual([line[6:] for line in lines if " issue: " in line],
                                         [issue] if issue else [], lines)
                self.assertEqual(outcomes[0], outcomes[1])


def prompts(s):
    return [flag_value(c["argv"], "-p") for c in calls(s)]


DISCOVER = "/code-factory:manage test discover"
PASS = "/code-factory:manage test drive once"


def lines_with(lines, text):
    """Timed log lines holding text, without their time; the header names the plugin path."""
    return [line[6:] for line in lines if text in line and not line.startswith("# ")]


class DiscoveryTest(unittest.TestCase):
    """Due scanners run once at loop start, in one discover session that is not a pass."""

    def scratch(self, row=False):
        s = Scratch()
        self.addCleanup(s.cleanup)
        if row:
            # A low-risk standalone row, so both a plain and a lean pass pick `run`.
            s.add_row(id="ENG-001", title="t", milestone="none", risk="low", status="ready")
        return s

    def assert_discovery_lock_free(self, s):
        with open(discovery_lock(s)) as f:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def test_due_scanners_run_in_one_discover_session_before_pass_1(self):
        for flags, pass_prompt in (((), PASS), (("--lean",), PASS + " lean")):
            with self.subTest(flags=flags):
                s = self.scratch(row=True)
                code, lines, _ = DriveLoopTest.drive(
                    self, s, [{"cost": 0.25}, {"cost": 0.5}], flags, due=("docs", "standalone"))
                self.assertEqual(code, 0, lines)
                self.assertEqual(prompts(s), [DISCOVER, pass_prompt])
                [found] = [i for i, line in enumerate(lines) if " discovery: " in line]
                [first] = [i for i, line in enumerate(lines) if " pass 1: " in line]
                self.assertLess(found, first)
                self.assertRegex(lines[found], r" discovery: ok due=docs,standalone total=0\.25 session=s0 "
                                               r"cost=0\.25 turns=1 context=- \| headline 0$")
                self.assertEqual(DriveLoopTest.pass_totals(lines), ["0.75"])
                self.assertEqual(DriveLoopTest.final_total(lines), "0.75")

    def test_not_due_runs_no_discover_session(self):
        s = self.scratch()
        code, lines, _ = DriveLoopTest.drive(self, s, [UNCHANGED])
        self.assertEqual(code, 0, lines)
        self.assertEqual(lines_with(lines, " discovery"), ["discovery: not due"])
        self.assertEqual(prompts(s), [PASS])

    def test_discover_session_env_lock_owner_and_flock_window(self):
        s = self.scratch()
        code, lines, _ = DriveLoopTest.drive(
            self, s, [{**CHANGED, "linger": True}, UNCHANGED], due=("standalone",))
        self.assertEqual(code, 0, lines)
        discover, first = calls(s)
        self.assertEqual(prompts(s), [DISCOVER, PASS])
        self.assertEqual(discover["env"]["CODE_FACTORY_DRIVE_PASS"], "1")
        self.assertTrue(discover["lock_owner"])
        self.assertEqual(discover["lock_owner"], first["lock_owner"])
        self.assertEqual(discover["dlock_fds"], 0)
        self.assertEqual((discover["dlock_free"], first["dlock_free"]), (False, True))
        self.assert_discovery_lock_free(s)
        YieldTest.assert_lock_free(self, s)

    def test_lock_and_due_failures_skip_discovery_and_run_the_passes(self):
        # name, how the factory is prepared, expected discovery log line
        for name, prepare, want in [
            ("lock held by another loop", "hold",
             "discovery: skipped (another loop of this repo holds the discovery lock)"),
            ("lock path is a directory", "dir", "issue: discovery lock unusable (%s); discovery skipped"),
            ("due exits 2", "no-repo-md", "issue: discovery.py due exited 2; discovery skipped"),
        ]:
            with self.subTest(name):
                s = self.scratch()
                path = discovery_lock(s)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                discovery_off(s, ("standalone",))
                if prepare == "hold":
                    holder = open(path, "w")
                    self.addCleanup(holder.close)
                    fcntl.flock(holder, fcntl.LOCK_EX | fcntl.LOCK_NB)
                elif prepare == "dir":
                    os.mkdir(path)
                else:
                    os.remove(os.path.join(s.factory, "REPO.md"))
                code, lines, _ = DriveLoopTest.drive(self, s, [UNCHANGED], due=("standalone",))
                self.assertEqual(code, 0, lines)
                self.assertEqual(lines_with(lines, "discovery"), [want.replace("%s", path)])
                self.assertEqual(prompts(s), [PASS])
                self.assertEqual(changed_values(lines), ["no"])
                if prepare == "dir":
                    self.assertTrue(os.path.isdir(path))
                YieldTest.assert_lock_free(self, s)

    def test_discover_session_is_not_a_pass(self):
        # name, steps (the discover session first), env, exit code, sessions run, changed= values
        for name, steps, env, code, sessions, changed in [
            ("a one-pass cap still runs pass 1", [CHANGED, CHANGED], {"CODE_FACTORY_DRIVE_MAX": "1"},
             0, 2, ["yes"]),
            ("a changed discovery is not in pass 1's fingerprint", [CHANGED, UNCHANGED, UNCHANGED], {},
             0, 2, ["no"]),
            ("a failed discovery is not counted in failed", [FAILED, FAILED, UNCHANGED], {}, 0, 3,
             ["no", "no"]),
        ]:
            with self.subTest(name):
                s = self.scratch()
                got, lines, _ = DriveLoopTest.drive(self, s, steps, due=("standalone",), **env)
                self.assertEqual((got, passes_run(s), changed_values(lines)), (code, sessions, changed), lines)
                self.assertEqual(prompts(s)[0], DISCOVER)

    def test_discover_session_cap_and_extras(self):
        plugins = [{"name": "code-factory", "source": "code-factory@x"}, {"name": "acme", "source": "acme@m"}]
        # name, discover step, expected issue lines
        for name, step, issues in [
            ("a cap marker is not read", {"usage": [top(50000)], "marker": "130000 120000\n"}, []),
            ("a peak at the cap", {"usage": [top(120000)]},
             ["issue: discovery passed the context cap (120000 >= 120000) without stopping at a checkpoint"]),
            ("a foreign plugin", {"plugins": plugins},
             ["issue: discovery loaded more than code-factory: plugins acme; mcp none"]),
        ]:
            with self.subTest(name):
                s = self.scratch()
                code, lines, _ = DriveLoopTest.drive(self, s, [step, UNCHANGED], due=("standalone",))
                self.assertEqual(code, 0, lines)
                self.assertEqual(cap_lines(lines), [])
                self.assertEqual(lines_with(lines, " issue: "), issues)
                self.assertEqual(changed_values(lines), ["no"])
                self.assertEqual(prompts(s), [DISCOVER, PASS])

    def test_noplugin_discover_session_stops_the_loop(self):
        s = self.scratch()
        code, lines, out = DriveLoopTest.drive(self, s, [{"noplugin": True}, UNCHANGED], due=("standalone",))
        self.assertEqual(code, 1, lines)
        self.assertEqual(prompts(s), [DISCOVER])
        self.assertTrue(lines_with(lines, " discovery: noplugin "), lines)
        self.assertEqual(lines_with(lines, " stopped"),
                         ["stopped: discovery session failed (noplugin); answers are still waiting"])
        self.assertRegex(lines[-2], r" total cost: ")
        self.assertRegex(lines[-1], r" ended$")
        self.assertEqual(len(out), 1, out)
        self.assertTrue(os.path.exists(state_file(s, "rerun")))
        YieldTest.assert_lock_free(self, s)

    def test_error_discover_session_goes_on_to_pass_1_without_a_wait(self):
        s = self.scratch()
        began = time.monotonic()
        code, lines, _ = DriveLoopTest.drive(
            self, s, [FAILED, UNCHANGED], due=("standalone",), CODE_FACTORY_DRIVE_RETRY_WAIT="6")
        self.assertLess(time.monotonic() - began, 6)
        self.assertEqual(code, 0, lines)
        [line] = lines_with(lines, " discovery: ")
        self.assertRegex(line, r"^discovery: error due=standalone .* error=success \(exit 1\) ")
        self.assertEqual(prompts(s), [DISCOVER, PASS])

    def test_live_yield_request_at_start_runs_nothing(self):
        s = self.scratch()
        os.makedirs(os.path.dirname(state_file(s, "yield")), exist_ok=True)
        open(state_file(s, "yield"), "w").close()
        code, lines, _ = DriveLoopTest.drive(self, s, [CHANGED], due=("standalone",))
        self.assertEqual(code, 0, lines)
        self.assertEqual(calls(s), [])
        self.assertEqual(lines_with(lines, "discovery"), [])
        self.assertTrue(lines_with(lines, "stopped before pass 1: an interactive session is waiting"), lines)

    def test_bot_start_runs_discovery_once(self):
        s = self.scratch()
        code, lines, _ = DriveLoopTest.drive(
            self, s, [UNCHANGED, UNCHANGED, UNCHANGED, UNCHANGED], ("--from-answer",), due=("standalone",))
        self.assertEqual(code, 0, lines)
        self.assertEqual(prompts(s), [DISCOVER, PASS])
        self.assertEqual(lines_with(lines, "skipped next.py pick"), [])

    def test_second_start_while_a_loop_runs_makes_no_discover_call(self):
        for flags, code in ((("--from-answer",), 0), ((), 1)):
            with self.subTest(flags=flags):
                s = self.scratch()
                os.makedirs(os.path.dirname(state_file(s, "lock")), exist_ok=True)
                holder = open(state_file(s, "lock"), "w")
                self.addCleanup(holder.close)
                fcntl.flock(holder, fcntl.LOCK_EX | fcntl.LOCK_NB)
                done = DriveLoopTest.start(s, [UNCHANGED], flags, ("standalone",))
                self.assertEqual(done.returncode, code, done.stderr)
                self.assertEqual(calls(s), [])
                self.assertEqual(os.path.exists(state_file(s, "rerun")), bool(code == 0))


# Stands in for run-pass.py: records its call, applies its step's state changes, then prints the
# step's canned stdout and exits with its code (a step past the list exits 99 with no output).
DRIVER_STUB = """#!/usr/bin/env python3
import json, os, re, signal, subprocess, sys

counter = os.environ["DRIVER_COUNTER"]
n = int(open(counter).read()) if os.path.exists(counter) else 0
open(counter, "w").write(str(n + 1))
lock = os.environ["DRIVER_LOCK"]
lock_fds = sum(os.path.realpath("/proc/self/fd/" + fd) == lock for fd in os.listdir("/proc/self/fd"))
with open(os.environ["DRIVER_CALLS"], "a") as f:
    f.write(json.dumps({"argv": sys.argv[1:], "cwd": os.getcwd(), "lock_fds": lock_fds, "env": {
        k: os.environ.get(k) for k in ("CODE_FACTORY_DRIVE_PASS", "CODE_FACTORY_LOCK_OWNER",
                                       "ENABLE_CLAUDEAI_MCP_SERVERS", "CODE_FACTORY_DRIVE_CLAUDE_ARGS")}}) + "\\n")
steps = json.load(open(os.environ["DRIVER_STEPS"]))
if n >= len(steps):
    sys.exit(99)
step = steps[n]
project = os.environ["STUB_PROJECT"]
if step.get("graph"):
    with open(os.path.join(project, "TASK-GRAPH.md"), "a") as f:
        f.write("driver %d\\n" % n)
if step.get("ticket"):
    os.makedirs(os.path.join(project, "tickets"), exist_ok=True)
    with open(os.path.join(project, "tickets", "ENG-001-t.md"), "a") as f:
        f.write("driver %d\\n" % n)
if "set_field" in step:
    repo_md = os.path.join(os.path.dirname(os.path.dirname(project)), "REPO.md")
    text = re.sub(r"(?m)^passDriver:.*$", "passDriver: " + step["set_field"], open(repo_md).read())
    open(repo_md, "w").write(text)
if step.get("linger"):
    lingering = subprocess.Popen(["sleep", "8"], close_fds=False, stdout=subprocess.DEVNULL,
                                 stderr=subprocess.DEVNULL, start_new_session=True)
    with open(os.environ["STUB_LINGER_PID"], "a") as f:
        f.write("%d\\n" % lingering.pid)
sys.stderr.write(step.get("stderr", ""))
sys.stdout.write(step.get("stdout", ""))
sys.stdout.flush()
if step.get("signal"):
    os.kill(os.getpid(), step["signal"])
sys.exit(step.get("exit", 0))
"""

# Stands in for sleep on the loop's PATH: records every wait but the lock renewer's 20 s and returns
# at once.
SLEEP_SHIM = """#!/usr/bin/env bash
[[ $1 == 20 ]] && exec "$REAL_SLEEP" "$@"
echo "$1" >> "$SLEEPS"
"""


def driver_out(result="ok", cost="0.5", headline="h", reason=None, limit=None, agents=(), changed="no"):
    """run-pass.py's stdout block."""
    lines = ["agent: %s" % a for a in agents]
    lines += ["result: " + result, "changed: " + changed, "cost: " + cost, "headline: " + headline]
    if reason is not None:
        lines.append("reason: " + reason)
    if limit is not None:
        lines.append("limit: " + limit)
    return "".join(line + "\n" for line in lines)


AGENTS = ["implementer ENG-001 session=a1 cost=0.2 model=opus",
          "review ENG-001 session=a2 cost=0.3 model=sonnet"]
DRIVER_OK = {"stdout": driver_out(cost="0.5", headline="ENG-001 needs_review", agents=AGENTS)}
LIMIT_REASON = "usage-limit"


def limit_step(limit, cost="0.4"):
    return {"stdout": driver_out("error", cost, "", LIMIT_REASON, limit, AGENTS[:1]), "exit": 1}


def plugin_copy(s):
    """A plugin root holding a copy of this plugin's scripts and bot."""
    root = os.path.join(s.root, "plugin")
    ignore = shutil.ignore_patterns("__pycache__")
    shutil.copytree(os.path.join(PLUGIN_ROOT, "scripts"), os.path.join(root, "scripts"), ignore=ignore)
    shutil.copytree(os.path.join(PLUGIN_ROOT, "bot"), os.path.join(root, "bot"), ignore=ignore)
    return root


def driver_plugin(s):
    """A plugin root holding this plugin's scripts and bot, with run-pass.py replaced by the stub."""
    root = plugin_copy(s)
    with open(os.path.join(root, "scripts", "run-pass.py"), "w") as f:
        f.write(DRIVER_STUB)
    return root


def set_pass_driver(s, value):
    """Sets REPO.md's passDriver line to value; None removes the field and its comment lines."""
    path = os.path.join(s.factory, "REPO.md")
    with open(path) as f:
        lines = f.readlines()
    at = next(i for i, line in enumerate(lines) if line.startswith("passDriver:"))
    end = at + 1
    while lines[end].startswith("  ") and lines[end].strip().startswith("#"):
        end += 1
    lines[at:end] = [] if value is None else ["passDriver: %s   # set by the test\n" % value]
    with open(path, "w") as f:
        f.writelines(lines)


def driver_calls(s):
    path = os.path.join(s.root, "driver-calls.jsonl")
    if not os.path.exists(path):
        return []
    with open(path) as f:
        return [json.loads(line) for line in f]


def pass_lines(lines):
    return [line[6:] for line in lines if re.match(r"\d\d:\d\d pass \d+: ", line)]


class PassDriverTest(unittest.TestCase):
    """Under `passDriver: script`, a `run` pass of a loop without --lean runs run-pass.py."""

    def scratch(self, value="script", row=True):
        s = Scratch()
        self.addCleanup(s.cleanup)
        if row:
            # Low risk, so a --lean loop also picks `run`.
            s.add_row(id="ENG-001", title="t", milestone="none", risk="low", status="ready")
        if value != "missing":
            set_pass_driver(s, value)
        else:
            os.remove(os.path.join(s.factory, "REPO.md"))
        return s

    def drive(self, s, driver_steps, steps=(), flags=(), due=(), **env):
        plugin = driver_plugin(s)
        with open(os.path.join(s.root, "driver-steps.json"), "w") as f:
            json.dump(driver_steps, f)
        return DriveLoopTest.drive(
            self, s, list(steps), flags, due, plugin,
            DRIVER_STEPS=os.path.join(s.root, "driver-steps.json"),
            DRIVER_COUNTER=os.path.join(s.root, "driver-counter"),
            DRIVER_CALLS=os.path.join(s.root, "driver-calls.jsonl"),
            DRIVER_LOCK=state_file(s, "lock"), **env)

    def sleep_shim(self, s):
        path = os.path.join(s.root, "bin", "sleep")
        with open(path, "w") as f:
            f.write(SLEEP_SHIM)
        os.chmod(path, 0o755)
        return {"REAL_SLEEP": shutil.which("sleep"), "SLEEPS": os.path.join(s.root, "sleeps")}

    @staticmethod
    def sleeps(s):
        path = os.path.join(s.root, "sleeps")
        if not os.path.exists(path):
            return []
        with open(path) as f:
            return [int(v) for v in f.read().split()]

    def test_run_pick_runs_the_driver_and_logs_its_agents_before_the_pass_line(self):
        s = self.scratch()
        step = {**DRIVER_OK, "stderr": "09:00 headline: from the run log\n09:00 agent: run-log line\n"}
        code, lines, _ = self.drive(s, [step], [UNCHANGED], due=("standalone",))
        self.assertEqual(prompts(s), [DISCOVER])
        [call] = driver_calls(s)
        self.assertEqual((call["argv"], call["cwd"]), ([s.project], s.code))
        agent_at = [i for i, line in enumerate(lines) if re.match(r"\d\d:\d\d agent: ", line)]
        self.assertEqual([lines[i][6:] for i in agent_at], ["agent: " + a for a in AGENTS])
        [pass_at] = [i for i, line in enumerate(lines) if " pass 1: " in line]
        self.assertLess(agent_at[-1], pass_at)
        self.assertEqual(lines[pass_at][6:], "pass 1: ok changed=no total=0.5 session=driver cost=0.5 "
                                             "turns=- context=- | ENG-001 needs_review")
        self.assertEqual(DriveLoopTest.final_total(lines), "0.5")
        self.assertEqual(code, 0, lines)

    def test_changed_follows_the_fingerprint_not_the_driver_line(self):
        # name, driver steps, changed= values
        for name, steps, changed in [
            ("changed: yes with the state left alone",
             [{"stdout": driver_out(changed="yes")}], ["no"]),
            ("changed: no with the graph changed",
             [{"stdout": driver_out(changed="no"), "graph": True}, {"stdout": driver_out()}], ["yes", "no"]),
        ]:
            with self.subTest(name):
                s = self.scratch()
                code, lines, _ = self.drive(s, steps)
                self.assertEqual(changed_values(lines), changed)
                self.assertEqual(code, 0, lines)

    def test_needs_manager_runs_a_session_as_the_same_pass(self):
        s = self.scratch()
        handoff = {"stdout": driver_out("needs-manager", "0.3", "", "handoff file exists", agents=AGENTS),
                   "exit": 10}
        code, lines, _ = self.drive(s, [handoff], [{"cost": 0.25}])
        self.assertEqual(prompts(s), [PASS])
        agent_at = [i for i, line in enumerate(lines) if re.match(r"\d\d:\d\d agent: ", line)]
        self.assertEqual(len(agent_at), 2, lines)
        handoff_at = [i for i, line in enumerate(lines) if " driver: " in line]
        self.assertEqual(len(handoff_at), 1, lines)
        self.assertIn("handoff file exists", lines[handoff_at[0]])
        self.assertIn("cost 0.3", lines[handoff_at[0]])
        passes = pass_lines(lines)
        self.assertEqual(len(passes), 1, lines)
        self.assertTrue(passes[0].startswith("pass 1: ok changed=no total=0.55 session=s0 cost=0.25 "), passes)
        self.assertLess(agent_at[-1], handoff_at[0])
        self.assertLess(handoff_at[0], lines.index(next(x for x in lines if " pass 1: " in x)))
        self.assertEqual(DriveLoopTest.final_total(lines), "0.55")
        self.assertEqual(code, 0, lines)

    def test_needs_manager_changed_is_judged_against_the_state_before_the_driver(self):
        handoff = {"stdout": driver_out("needs-manager", reason="r"), "exit": 10}
        # name, what the handing-off driver changes, changed= values
        for name, change, changed in [
            ("driver changed the graph", {"graph": True}, ["yes", "no"]),
            ("driver changed a ticket", {"ticket": True}, ["yes", "no"]),
            ("nothing changed", {}, ["no"]),
        ]:
            with self.subTest(name):
                s = self.scratch()
                code, lines, _ = self.drive(s, [{**handoff, **change}, {"stdout": driver_out()}], [UNCHANGED])
                self.assertEqual(changed_values(lines), changed)
                self.assertEqual(code, 0, lines)

    def test_usage_limit_waits_for_the_reset_and_redoes_the_pass(self):
        now = int(time.time())
        # name, limit: value (None: no line), env, expected wait in seconds (lower, upper)
        for name, limit, env, wait in [
            ("future epoch", str(now + 600), {}, (700, 721)),
            ("future epoch past the cap", str(now + 9000), {"CODE_FACTORY_DRIVE_LIMIT_WAIT": "300"}, (300, 300)),
            ("unknown", "unknown", {}, (3700, 3721)),
            ("past epoch", str(now - 600), {}, (3700, 3721)),
            ("no limit line", None, {}, (3700, 3721)),
        ]:
            with self.subTest(name):
                s = self.scratch()
                shim = self.sleep_shim(s)
                code, lines, _ = self.drive(s, [limit_step(limit), {"stdout": driver_out(cost="0.1")}],
                                            CODE_FACTORY_DRIVE_MAX="1", **shim, **env)
                waits = self.sleeps(s)
                self.assertEqual(len(waits), 1, waits)
                self.assertGreaterEqual(waits[0], wait[0])
                self.assertLessEqual(waits[0], wait[1])
                passes = pass_lines(lines)
                self.assertEqual([line.split(" changed=")[0] for line in passes], ["pass 1: error", "pass 1: ok"])
                self.assertTrue(passes[0].startswith("pass 1: error changed=no total=0.4 session=driver cost=0.4 "
                                                     "turns=- context=- error=usage-limit (exit 1) |"), passes)
                agent_at = next(i for i, line in enumerate(lines) if " agent: " in line)
                pass_at = next(i for i, line in enumerate(lines) if " pass 1: error" in line)
                limit_at = next(i for i, line in enumerate(lines) if "hit the usage limit" in line)
                self.assertLess(agent_at, pass_at)
                self.assertLess(pass_at, limit_at)
                self.assertEqual(DriveLoopTest.final_total(lines), "0.5")
                self.assertEqual(code, 0, lines)

    def test_at_most_three_usage_limit_waits_in_a_row(self):
        s = self.scratch()
        shim = self.sleep_shim(s)
        code, lines, _ = self.drive(s, [limit_step("unknown")] * 5, **shim)
        self.assertEqual(len(driver_calls(s)), 5)
        waits = self.sleeps(s)
        self.assertEqual(len(waits), 4, waits)
        self.assertTrue(all(w >= 3700 for w in waits[:3]), waits)
        self.assertEqual(waits[3], 0)
        self.assertTrue(os.path.exists(state_file(s, "rerun")))
        self.assertEqual(code, 1, lines)

    def test_failed_driver_pass_is_retried_once_then_stops(self):
        # name, failing step, error= text
        for name, step, error in [
            ("exit 1 with a reason", {"stdout": driver_out("error", "0.2", "", "state commit failed", agents=AGENTS[:1]),
                                      "exit": 1}, "state commit failed (exit 1)"),
            ("exit 2 with no stdout", {"exit": 2}, "no reason (exit 2)"),
            ("exit 1 with no stdout", {"exit": 1}, "no reason (exit 1)"),
            ("killed by a signal", {"stdout": driver_out(cost="0.2", agents=AGENTS[:1]), "signal": 9},
             "no reason (signal 9)"),
        ]:
            with self.subTest(name):
                s = self.scratch()
                code, lines, _ = self.drive(s, [step, step, {"stdout": driver_out()}])
                self.assertEqual(prompts(s), [])
                self.assertEqual(len(driver_calls(s)), 2)
                passes = pass_lines(lines)
                self.assertEqual(len(passes), 2, lines)
                for line in passes:
                    self.assertIn(" session=driver ", line)
                    self.assertRegex(line, r" error=%s \|" % re.escape(error))
                self.assertTrue(os.path.exists(state_file(s, "rerun")))
                agents = len(lines_with(lines, " agent: "))
                self.assertEqual(agents, 2 if "stdout" in step else 0)
                self.assertEqual(DriveLoopTest.final_total(lines), "0.4" if "stdout" in step else "0")
                self.assertEqual(code, 1, lines)

    def test_failed_driver_pass_then_an_ok_one_goes_on(self):
        s = self.scratch()
        code, lines, _ = self.drive(s, [{"exit": 2}, {"stdout": driver_out()}])
        self.assertEqual([line.split(" changed=")[0] for line in pass_lines(lines)],
                         ["pass 1: error", "pass 2: ok"])
        self.assertEqual(code, 0, lines)

    def test_driver_env_and_claude_args(self):
        for name, plugins, rc, disabled, installed in PLUGIN_LIST_CASES:
            with self.subTest(name):
                s = self.scratch()
                handoff = {"stdout": driver_out("needs-manager", reason="r"), "exit": 10}
                # The loop's own value differs, so only the driver call can set false.
                code, lines, _ = self.drive(s, [handoff], [UNCHANGED], STUB_PLUGINS=plugins,
                                            STUB_PLUGINS_RC=str(rc), ENABLE_CLAUDEAI_MCP_SERVERS="true")
                self.assertEqual(code, 0, lines)
                [driver], [session] = driver_calls(s), calls(s)
                env = driver["env"]
                self.assertEqual(env["CODE_FACTORY_DRIVE_PASS"], "1")
                self.assertEqual(env["ENABLE_CLAUDEAI_MCP_SERVERS"], "false")
                self.assertRegex(env["CODE_FACTORY_LOCK_OWNER"] or "", r"^drive-")
                self.assertEqual(env["CODE_FACTORY_LOCK_OWNER"], session["lock_owner"])
                args = json.loads(env["CODE_FACTORY_DRIVE_CLAUDE_ARGS"])
                want = [] if installed else ["--plugin-dir", os.path.join(s.root, "plugin")]
                want += ["--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}']
                if disabled:
                    want += ["--settings", json.dumps({"enabledPlugins": disabled})]
                self.assertEqual(args, want)
                argv = list(session["argv"])
                for flag, width in (("-p", 2), ("--model", 2), ("--output-format", 2), ("--verbose", 1)):
                    at = argv.index(flag)
                    del argv[at:at + width]
                self.assertEqual(args, without_hook(argv))
                self.assertIsNone(session["claude_args_env"])

    def test_driver_holds_no_loop_lock_descriptor(self):
        s = self.scratch()
        code, lines, _ = self.drive(s, [{**DRIVER_OK, "linger": True}])
        self.assertEqual(code, 0, lines)
        [call] = driver_calls(s)
        with open(os.path.join(s.root, "linger.pid")) as f:
            [pid] = [int(line) for line in f.read().split()]
        self.addCleanup(subprocess.run, ["kill", str(pid)], capture_output=True)
        self.assertEqual(call["lock_fds"], 0)
        with open(state_file(s, "lock")) as f:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def test_cap_marker_of_an_earlier_session_does_not_cap_a_driver_pass(self):
        s = self.scratch()
        handoff = {"stdout": driver_out("needs-manager", reason="r"), "exit": 10}
        code, lines, _ = self.drive(s, [handoff, {"stdout": driver_out()}],
                                    [{"usage": [top(50000)], "marker": "130000 120000\n"}])
        self.assertTrue(os.path.isfile(state_file(s, "out.cap")))
        self.assertEqual(cap_lines(lines), ["cap: pass 1 ended at context 130000 (cap 120000)"])
        self.assertEqual(changed_values(lines), ["yes", "no"])
        self.assertEqual(lines_with(lines, "stopped"), [])
        self.assertEqual(code, 0, lines)

    def test_driver_not_called(self):
        # name, passDriver value ("missing": no REPO.md), a gate row, loop flags, prompts the claude
        # stub must see
        for name, value, row, flags, prompted in [
            ("passDriver: session", "session", True, (), [PASS]),
            ("no passDriver field", None, True, (), [PASS]),
            ("unrecognized value", "scripts", True, (), [PASS]),
            ("no REPO.md", "missing", True, (), [PASS]),
            ("--lean loop", "script", True, ("--lean",), [PASS + " lean"]),
            ("pick other than run", "script", False, (), [PASS]),
        ]:
            with self.subTest(name):
                s = self.scratch(value, row)
                code, lines, _ = self.drive(s, [DRIVER_OK], [UNCHANGED], flags)
                self.assertEqual(driver_calls(s), [])
                self.assertEqual(prompts(s), prompted)
                self.assertEqual(code, 0, lines)

    def test_pass_driver_is_read_once_per_loop(self):
        s = self.scratch()
        code, lines, _ = self.drive(
            s, [{**DRIVER_OK, "graph": True, "set_field": "session"}, DRIVER_OK], [UNCHANGED])
        self.assertEqual(len(driver_calls(s)), 2)
        self.assertEqual(code, 0, lines)


# Stands in for lock.py: records its argv, then runs the real lock.py, kept outside the plugin copy.
LOCK_PY = """#!/usr/bin/env python3
import json, os, sys
with open(os.environ["LOCK_CALLS"], "a") as f:
    f.write(json.dumps(sys.argv[1:]) + "\\n")
os.execv(sys.executable, [sys.executable, os.environ["REAL_LOCK_PY"], *sys.argv[1:]])
"""

# Stands in for lock.sh: runs the real lock.py, kept outside the plugin copy.
LOCK_SH = """#!/usr/bin/env bash
exec python3 "$REAL_LOCK_PY" "$@"
"""

# Stands in for drive-loop.py at a restart: records its argv and exits 0.
LOOP_PY = """#!/usr/bin/env python3
import json, os, sys
with open(os.environ["RESTART_CALLS"], "a") as f:
    f.write(json.dumps(sys.argv[1:]) + "\\n")
"""

# Stands in for sleep on the loop's PATH: with FAST_RENEW set the lock renewer's 20 s wait takes 0.2 s,
# the debounce wait (its length is DEBOUNCE) first removes DEBOUNCE_REMOVE, and with LEASE_SLEEPS set
# a wait of CODE_FACTORY_LOCK_LEASE seconds is recorded there and skipped.
FAST_SLEEP = """#!/usr/bin/env bash
[[ $1 == 20 && -n ${FAST_RENEW:-} ]] && exec "$REAL_SLEEP" 0.2
[[ -n ${LEASE_SLEEPS:-} && $1 == "$CODE_FACTORY_LOCK_LEASE" ]] && { echo "$1" >> "$LEASE_SLEEPS"; exit 0; }
[[ -n ${DEBOUNCE:-} && $1 == "$DEBOUNCE" ]] && rm -f -- "$DEBOUNCE_REMOVE"
exec "$REAL_SLEEP" "$@"
"""
DEBOUNCE = "0.05"

# The scripts the loop calls by literal path, and those it resolves (either form serves).
LITERAL = ["drive-loop.sh", "code-repo.py", "next.py", "discovery.py", "usage-cap.py", "run-pass.py", "plugin.py"]
GUARDS = ["agent-cap-guard", "agent-foreground-guard", "agent-phase"]
RESOLVED = ["lock", *GUARDS]
ANSWERED = "\n\nnext: Q2\n\n## Q1: q\nkind: decision\nanswered: 2026-11-18T00:00Z test\n\n### Answer\nyes\n"


def classified(log):
    done = subprocess.run([sys.executable, os.path.join(PLUGIN_ROOT, "scripts", "drive-end.py"), "classify", log],
                          capture_output=True, text=True, timeout=30)
    assert done.returncode == 0, done.stderr
    return dict(line.split(": ", 1) for line in done.stdout.splitlines())


def loop_pids(root):
    """Pids of the live processes running root's drive-loop.sh: a loop and its lock renewer."""
    script = os.path.join(root, "scripts", "drive-loop.sh").encode()
    found = []
    for pid in filter(str.isdigit, os.listdir("/proc")):
        try:
            with open("/proc/%s/cmdline" % pid, "rb") as f:
                argv = f.read().split(b"\0")
        except OSError:
            continue
        if script in argv:
            found.append(int(pid))
    return found


def shown(name):
    """How the loop names a missing script: a literal file by its name, a resolved one by both forms."""
    return name if "." in name else name + " (.py or .sh)"


class PluginUpdateTest(unittest.TestCase):
    """A plugin script the loop calls that is missing stops it at start, and later ends it like a yield
    with a drive request; lock calls, guard hooks, and the restart resolve the script at each use."""

    def scratch(self):
        s = Scratch()
        self.addCleanup(s.cleanup)
        self.root = plugin_copy(s)
        self.addCleanup(self.kill_loops)
        shim = os.path.join(s.root, "bin", "sleep")
        with open(shim, "w") as f:
            f.write(FAST_SLEEP)
        os.chmod(shim, 0o755)
        for name in ("mv", "ln"):
            shim = os.path.join(s.root, "bin", name)
            with open(shim, "w") as f:
                f.write(WRITE_SHIM)
            os.chmod(shim, 0o755)
        hidden = os.path.join(s.root, "hidden")
        os.mkdir(hidden)
        for name in ("lock.py", "plugin.py", "code-repo.py"):
            shutil.copy(os.path.join(PLUGIN_ROOT, "scripts", name), hidden)
        self.env = {
            **DeferredDriveTest.env(s),
            "REAL_SLEEP": shutil.which("sleep"),
            "REAL_LOCK_PY": os.path.join(hidden, "lock.py"),
            "LOCK_CALLS": os.path.join(s.root, "lock-calls.jsonl"),
            "RESTART_CALLS": os.path.join(s.root, "restart-calls.jsonl"),
        }
        return s

    def kill_loops(self):
        for pid in loop_pids(self.root):
            try:
                os.kill(pid, signal.SIGKILL)
            except ProcessLookupError:
                pass

    def script(self, name):
        """The path of a script in the copy: a literal file, or a resolved name's file in the form the copy holds."""
        if "." in name:
            return os.path.join(self.root, "scripts", name)
        py = os.path.join(self.root, "scripts", name + ".py")
        return py if os.path.isfile(py) else os.path.join(self.root, "scripts", name + ".sh")

    def as_form(self, name, form):
        """Makes the copy hold a resolved name in `form` (`sh` or `py`): a copy already in that form is kept, else its file is replaced by a stand-in."""
        current = self.script(name)
        if current.endswith("." + form):
            return
        os.remove(current)
        if form == "py":
            path, text = self.py_form(name)
        else:
            path = os.path.join(self.root, "scripts", name + ".sh")
            text = LOCK_SH if name == "lock" else "#!/usr/bin/env bash\n"
        with open(path, "w") as f:
            f.write(text)

    def py_form(self, name):
        path = os.path.join(self.root, "scripts", name + ".py")
        return path, LOCK_PY if name == "lock" else "#!/usr/bin/env python3\n"

    def assert_updated_end(self, lines, name):
        """The log holds one plugin-updated line, naming name, then only the total and `ended`."""
        found = [i for i, line in enumerate(lines) if " plugin-updated: " in line]
        self.assertEqual(len(found), 1, lines)
        at = found[0]
        self.assertRegex(lines[at], r"^\d\d:\d\d plugin-updated: %s is missing from %s/scripts; "
                         % (re.escape(shown(name)), re.escape(self.root)))
        tail = [line[6:] for line in lines[at + 1:]]
        self.assertRegex(tail[0] if tail else "", r"^total cost: ")
        self.assertEqual(tail[1:], ["ended"])

    def assert_request(self, s, lean=False):
        self.assertTrue(os.path.exists(request_path(s)), "no drive request")
        with open(request_path(s)) as f:
            self.assertRegex(f.read(), DeferredDriveTest.own_request(lean))

    def lock_calls(self):
        if not os.path.exists(self.env["LOCK_CALLS"]):
            return []
        with open(self.env["LOCK_CALLS"]) as f:
            return [json.loads(line) for line in f]

    def test_a_script_missing_at_start_stops_the_loop_loudly(self):
        for name, broken in [*((n, False) for n in [*LITERAL[1:], *RESOLVED]), ("plugin.py", True)]:
            with self.subTest(name, broken=broken):
                s = self.scratch()
                self.make_missing(name, broken)
                done = DriveLoopTest.start(s, [CHANGED], due=("standalone",), plugin=self.root, **self.env)
                self.assertEqual(done.returncode, 1, done.stderr)
                self.assertEqual(done.stderr.splitlines(), [
                    "drive-loop.sh: the plugin install is incomplete: %s is missing from %s/scripts"
                    % (shown(name), self.root)])
                self.assertEqual(calls(s), [], "no claude session ran")
                self.assertFalse(os.path.exists(state_file(s, "lock")), "the loop took no lock")
                self.assertFalse(os.path.exists(request_path(s)))
                got = classified(done.stdout.splitlines()[-1])
                self.assertEqual((got["class"], got["notify"]), ("stop", "yes"))
                self.assertIn(shown(name), got["reason"])

    def test_a_script_removed_during_pass_1_ends_the_loop_with_a_request(self):
        for name in LITERAL:
            with self.subTest(name):
                s = self.scratch()
                # Pass 3 lets a loop that misses the removal end on its own.
                steps = [{**CHANGED, "remove": [self.script(name)]}, CHANGED, UNCHANGED]
                # A short lease, so the plugin.py row's wait for its unreleased lease stays short.
                code, lines, out = DriveLoopTest.drive(self, s, steps, plugin=self.root, **self.env,
                                                       FAST_RENEW="1", CODE_FACTORY_LOCK_LEASE="2")
                self.assertEqual(code, 0, lines)
                self.assertEqual(YieldTest.passes_run(s), 1)
                self.assert_updated_end(lines, name)
                got = classified(out[-1])
                self.assertEqual((got["class"], got["reason"], got["notify"]),
                                 ("yield", lines_with(lines, " plugin-updated: ")[0], "no"))
                self.assert_request(s)
                self.assertEqual(DeferredDriveTest.watched(s), ["flock=free manager=free"])

    def test_a_script_removed_during_the_debounce_runs_no_session(self):
        for name in [*LITERAL, *RESOLVED]:
            with self.subTest(name):
                s = self.scratch()
                code, lines, _ = DriveLoopTest.drive(
                    self, s, [CHANGED], ("--from-answer",), ("standalone",), self.root, **self.env,
                    CODE_FACTORY_DRIVE_DEBOUNCE=DEBOUNCE, DEBOUNCE=DEBOUNCE, DEBOUNCE_REMOVE=self.script(name),
                    FAST_RENEW="1", CODE_FACTORY_LOCK_LEASE="2")
                self.assertFalse(os.path.exists(self.script(name)), "the debounce removed it")
                self.assertEqual(code, 0, lines)
                self.assertEqual(calls(s), [], "no claude session ran")
                self.assert_updated_end(lines, name)
                self.assert_request(s)

    def test_lock_and_guards_serve_in_either_form(self):
        for name in RESOLVED:
            for form in ("sh", "py", "neither"):
                with self.subTest(name=name, form=form):
                    s = self.scratch()
                    first = dict(CHANGED)
                    if form != "neither":
                        self.as_form(name, form)
                    else:
                        first["remove"] = [self.script(name)]
                    code, lines, _ = DriveLoopTest.drive(self, s, [first, UNCHANGED], plugin=self.root, **self.env,
                                                         FAST_RENEW="1", CODE_FACTORY_LOCK_LEASE="2")
                    self.assertEqual(code, 0, lines)
                    if form == "neither":
                        self.assert_updated_end(lines, name)
                    else:
                        self.assertEqual(YieldTest.passes_run(s), 2)
                        self.assertEqual(lines_with(lines, "plugin-updated"), [])

    def test_an_end_without_lock_or_plugin_py_writes_its_request_once_the_lease_lapsed(self):
        # name, whether lock.py lands after the loop ends (a port of lock finishing its pull)
        for name, lands in [("lock", True), ("plugin.py", False)]:
            with self.subTest(name):
                s = self.scratch()
                env = {**self.env, "FAST_RENEW": "1", "CODE_FACTORY_LOCK_LEASE": "2"}
                steps = [{**CHANGED, "remove": [self.script(name)]}, CHANGED]
                code, lines, _ = DriveLoopTest.drive(self, s, steps, plugin=self.root, **env)
                if lands:
                    path, text = self.py_form("lock")
                    with open(path, "w") as f:
                        f.write(text)
                self.assertEqual(code, 0, lines)
                self.assert_updated_end(lines, name)
                self.assert_request(s)
                # Read as the request was written: the loop's unreleased lease had lapsed by then.
                self.assertEqual(DeferredDriveTest.watched(s), ["flock=free manager=free"])
                time.sleep(1)
                done = s.run("scripts/lock.py", "acquire", s.project, "build",
                             env={"CLAUDE_CODE_SESSION_ID": "bob", "CODE_FACTORY_LOCK_LEASE": "2"})
                self.assertEqual((done.returncode, done.stdout), (0, "ACQUIRED\n"), done.stderr)
                self.assertEqual(loop_pids(self.root), [], "the renewer was stopped")

    def test_only_an_end_whose_release_fails_waits_for_the_lease(self):
        # name removed in pass 1, the lease waits the loop takes
        for name, waits in [("plugin.py", ["60"]), ("next.py", [])]:
            with self.subTest(name):
                s = self.scratch()
                sleeps = os.path.join(s.root, "lease-sleeps")
                steps = [{**CHANGED, "remove": [self.script(name)]}, CHANGED]
                code, lines, _ = DriveLoopTest.drive(self, s, steps, plugin=self.root, **self.env,
                                                     FAST_RENEW="1", CODE_FACTORY_LOCK_LEASE="60",
                                                     LEASE_SLEEPS=sleeps)
                self.assertEqual(code, 0, lines)
                self.assert_updated_end(lines, name)
                self.assert_request(s)
                got = []
                if os.path.exists(sleeps):
                    with open(sleeps) as f:
                        got = f.read().splitlines()
                self.assertEqual(got, waits)

    def test_lock_calls_resolve_at_each_call(self):
        s = self.scratch()
        status = os.path.join(s.root, "status.jsonl")
        path, text = self.py_form("lock")
        steps = [{**CHANGED, "write": {path: text}, "remove": [self.script("lock")]},
                 {**CHANGED, "pause": 3, "lock_status": status}, UNCHANGED]
        code, lines, _ = DriveLoopTest.drive(self, s, steps, plugin=self.root, **self.env,
                                             FAST_RENEW="1", CODE_FACTORY_LOCK_LEASE="2")
        self.assertEqual(YieldTest.passes_run(s), 3)
        got = self.lock_calls()
        for call in (["phase", s.project, "drive-loop pass 2 of 20 starting"], ["yield-requested", s.project],
                     ["release", s.project]):
            self.assertIn(call, got)
        # Pass 2 read the lock after a pause longer than the lease, so only renews through lock.py kept it.
        with open(status) as f:
            self.assertEqual([json.loads(line)["owner"] for line in f], [calls(s)[0]["lock_owner"]])
        self.assertEqual(code, 0, lines)
        self.assertEqual(lines_with(lines, "plugin-updated"), [])

    def test_the_restart_resolves_drive_loop(self):
        for form in ("py", "neither"):
            for flags in ((), ("--lean",)):
                with self.subTest(form=form, flags=flags):
                    s = self.scratch()
                    with open(os.path.join(s.project, "QUESTIONS.md"), "w") as f:
                        f.write(ANSWERED)
                    shim = os.path.join(s.root, "bin", "python3")
                    with open(shim, "w") as f:
                        f.write(RELEASE_STUB)
                    os.chmod(shim, 0o755)
                    step = {**UNCHANGED, "remove": [self.script("drive-loop.sh")]}
                    if form == "py":
                        step["write"] = {os.path.join(self.root, "scripts", "drive-loop.py"): LOOP_PY}
                    done = DriveLoopTest.start(s, [step], flags, plugin=self.root, **self.env,
                                               REAL_PYTHON3=shutil.which("python3"))
                    self.assertIn("an answer arrived as the loop ended; starting again", done.stdout.splitlines())
                    if form == "py":
                        self.assertEqual(done.returncode, 0, done.stderr)
                        with open(self.env["RESTART_CALLS"]) as f:
                            self.assertEqual([json.loads(line) for line in f], [[*flags, s.project]])
                    else:
                        self.assertEqual(done.returncode, 1, done.stderr)
                        self.assertEqual(done.stderr.splitlines(), [
                            "drive-loop.sh: cannot start again: no drive-loop script (.py or .sh) in "
                            "%s/scripts; leaving a drive request" % self.root])
                        self.assert_request(s, lean=bool(flags))

    def test_a_loop_started_by_a_relative_path_restarts(self):
        s = self.scratch()
        shim = os.path.join(s.root, "bin", "python3")
        with open(shim, "w") as f:
            f.write(RELEASE_STUB)
        os.chmod(shim, 0o755)
        # RELEASE_STUB queues the rerun once, so the restarted loop ends without restarting again.
        done = DriveLoopTest.start(s, [UNCHANGED, UNCHANGED], plugin=self.root, cwd=self.root,
                                   script="scripts/drive-loop.sh", **self.env,
                                   REAL_PYTHON3=shutil.which("python3"))
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(YieldTest.passes_run(s), 2, "the restarted loop ran its pass")
        for log in glob.glob(os.path.join(s.project, "reports", "drive-*.md")):
            with open(log) as f:
                self.assertNotIn("plugin-updated", f.read())
        self.assertIn("an answer arrived as the loop ended; starting again", done.stdout.splitlines())

    def test_guard_hooks_are_built_per_session(self):
        swapped = "agent-phase"

        def hooks(form):
            commands = [guard_command(self.root, g) if g != swapped
                        else "python3 " + self.py_form(g)[0] if form == "py"
                        else "bash " + os.path.join(self.root, "scripts", g + ".sh") for g in GUARDS]
            return {"PreToolUse": [{"matcher": "Agent", "hooks": [{"type": "command", "command": c}
                                                                  for c in commands]}]}
        # name, scanners due, prompts of the two sessions
        for name, due, want in [("between pass 1 and pass 2", (), [PASS, PASS]),
                                ("between discovery and pass 1", ("standalone",), [DISCOVER, PASS])]:
            with self.subTest(name):
                s = self.scratch()
                # Every guard is a .py now, so the copy starts the swapped one as a .sh stand-in.
                self.as_form(swapped, "sh")
                path, text = self.py_form(swapped)
                first = {**CHANGED, "write": {path: text}, "remove": [self.script(swapped)]}
                code, lines, _ = DriveLoopTest.drive(self, s, [first, UNCHANGED], due=due, plugin=self.root,
                                                     **self.env)
                self.assertEqual(code, 0, lines)
                self.assertEqual(prompts(s), want)
                got = [json.loads(flag_value(c["argv"], "--settings"))["hooks"] for c in calls(s)]
                self.assertEqual(got, [hooks("sh"), hooks("py")])

    def make_missing(self, name, broken):
        """Removes a script from the copy, or keeps it (broken) and makes it fail to import."""
        if not broken:
            os.remove(self.script(name))
            return
        self.assertTrue(os.path.isfile(self.script(name)))
        with open(self.script(name), "w") as f:
            f.write("def script_cmd(:\n")


class PluginUpdateRequestTest(unittest.TestCase):
    """The drive request a plugin-updated end leaves follows the yield stop's rules."""

    scratch = PluginUpdateTest.scratch
    kill_loops = PluginUpdateTest.kill_loops
    script = PluginUpdateTest.script
    assert_request = PluginUpdateTest.assert_request

    FULL = "at=2026-11-18T17:02:11-0800\nsource=Discord\n"

    def end(self, flags, **env):
        """A loop whose pass 1 removes discovery.py; returns the scratch and the finished process."""
        s = self.scratch()
        # An answered item, so next.py lean has a pick and a lean loop runs pass 1.
        with open(os.path.join(s.project, "QUESTIONS.md"), "w") as f:
            f.write("\n\nnext: Q2\n\n## Q1: q\nkind: decision\nanswered: 2026-11-18T00:00Z test\n\n"
                    "### Answer\nyes\n")
        steps = [{**CHANGED, "remove": [self.script("discovery.py")]}, CHANGED, UNCHANGED]
        return s, DriveLoopTest.start(s, steps, flags, plugin=self.root, **self.env, **env)

    def test_a_lean_loop_leaves_a_lean_request(self):
        for flags in ((), ("--lean",)):
            with self.subTest(flags=flags):
                s, done = self.end(flags)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(YieldTest.passes_run(s), 1)
                [log] = glob.glob(os.path.join(s.project, "reports", "drive-*.md"))
                with open(log) as f:
                    self.assertIn(" plugin-updated: ", f.read())
                self.assert_request(s, lean=bool(flags))

    def test_a_full_request_is_not_downgraded(self):
        s = self.scratch()
        with open(os.path.join(s.project, "QUESTIONS.md"), "w") as f:
            f.write("\n\nnext: Q2\n\n## Q1: q\nkind: decision\nanswered: 2026-11-18T00:00Z test\n\n"
                    "### Answer\nyes\n")
        os.makedirs(os.path.dirname(request_path(s)), exist_ok=True)
        with open(request_path(s), "w") as f:
            f.write(self.FULL)
        steps = [{**CHANGED, "remove": [self.script("discovery.py")]}, CHANGED, UNCHANGED]
        done = DriveLoopTest.start(s, steps, ("--lean",), plugin=self.root, **self.env)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(YieldTest.passes_run(s), 1)
        with open(request_path(s)) as f:
            self.assertEqual(f.read(), self.FULL)

    def test_a_failed_request_write_exits_1_naming_the_path(self):
        s, done = self.end((), FAIL_REQUEST="1")
        self.assertEqual(YieldTest.passes_run(s), 1)
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn("drive-loop.sh: could not write the drive request %s; the drive will not "
                      "resume from it" % request_path(s), done.stderr.splitlines())
        self.assertFalse(os.path.exists(request_path(s)))

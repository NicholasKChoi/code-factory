import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import unittest

from fixture import PLUGIN_ROOT, Scratch

STUB = """#!/usr/bin/env python3
import json, os, sys, time

if sys.argv[1:3] == ["plugin", "list"]:
    print("[]")
    sys.exit(0)
counter = os.environ["STUB_COUNTER"]
n = int(open(counter).read()) if os.path.exists(counter) else 0
open(counter, "w").write(str(n + 1))
step = json.load(open(os.environ["STUB_STEPS"]))[n]
print(json.dumps({"type": "system", "subtype": "init", "slash_commands": ["code-factory:manage"]}))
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
              "session_id": "s%d" % n, "num_turns": 1, "result": "headline %d" % n}
    if "cost" in step:
        result["total_cost_usd"] = step["cost"]
    print(json.dumps(result))
for kind, ident in step.get("after_result", []):
    agent_event(kind, ident)
sys.exit(1 if step.get("failed") or step.get("no_result") else 0)
"""

# Stands in for flock on the loop's PATH. After the first pass it runs, the loop's next flock is the
# lock release that ends it; the first such call queues a rerun, once, so the loop's clean-exit block
# finds the marker and hands off to a fresh loop.
FLOCK_STUB = """#!/usr/bin/env python3
import os, sys

counter, marker = os.environ["STUB_COUNTER"], os.environ["STUB_RERUN"]
done = os.path.join(os.path.dirname(counter), "handoff-queued")
if os.path.exists(counter) and open(counter).read() == "1" and not os.path.exists(done):
    open(done, "w").close()
    open(marker, "w").close()
os.execv(os.environ["REAL_FLOCK"], ["flock", *sys.argv[1:]])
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


def discovery_off(s):
    """Turns every discovery scanner off, so next.sh forces no pick unless a test adds one."""
    path = os.path.join(s.factory, "REPO.md")
    with open(path) as f:
        text = f.read()
    for scanner in ("docs", "standalone", "milestone"):
        text = re.sub(rf'(?m)^(  {scanner}:)\s*\S+', r'\1 ""', text, count=1)
    with open(path, "w") as f:
        f.write(text)


class DriveLoopTest(unittest.TestCase):
    def drive(self, s, steps, flags=(), **env):
        discovery_off(s)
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
            "CODE_FACTORY_DRIVE_RETRY_WAIT": "0",
            "CODE_FACTORY_DRIVE_DEBOUNCE": "0",
            **env,
        }
        done = subprocess.run(
            ["bash", os.path.join(PLUGIN_ROOT, "scripts/drive-loop.sh"), *flags, s.project],
            cwd=s.code, env=env, capture_output=True, text=True, timeout=CAPTURE_TIMEOUT)
        out = done.stdout.strip().splitlines()
        with open(out[-1]) as f:
            return done.returncode, f.read().splitlines(), out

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

    def test_rerun_handoff_releases_output(self):
        s = Scratch()
        self.addCleanup(s.cleanup)
        flock = os.path.join(s.root, "bin", "flock")
        with open(flock, "w") as f:
            f.write(FLOCK_STUB)
        os.chmod(flock, os.stat(flock).st_mode | stat.S_IXUSR)
        key = hashlib.sha1(s.project.encode()).hexdigest()[:16]
        code, lines, out = self.drive(
            s, [UNCHANGED, UNCHANGED],
            REAL_FLOCK=shutil.which("flock"),
            STUB_RERUN=os.path.join(s.root, "state", "code-factory", "drive-%s.rerun" % key))
        self.assertIn("an answer arrived as the loop ended; starting again", out)
        with open(os.path.join(s.root, "counter")) as f:
            self.assertEqual(f.read(), "2")
        self.assertEqual(code, 0)


if __name__ == "__main__":
    unittest.main()


class ForcedPickTest(unittest.TestCase):
    """A pass that changes nothing while next.sh forced a pick skipped visible work."""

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
        self.assertTrue(any("pass 1 skipped next.sh pick run" in line for line in lines), lines)
        self.assertTrue(any("stopped: two passes in a row" in line for line in lines), lines)

    def test_changed_pass_resets_the_skip_count(self):
        code, lines, _ = self.run_loop([UNCHANGED, CHANGED, UNCHANGED, UNCHANGED, UNCHANGED])
        self.assertEqual(code, 1)
        self.assertEqual(re.findall(r" pass \d+: .* changed=(\w+) ", "\n".join(lines)),
                         ["no", "yes", "no", "no"])


class LeanLoopTest(unittest.TestCase):
    """--lean takes forced picks from `next.sh lean`, which defers a (debug) item."""

    def run_loop(self, flags):
        s = Scratch()
        self.addCleanup(s.cleanup)
        with open(os.path.join(s.factory, "BACKLOG.md"), "w") as f:
            f.write("# Backlog\n\n- (debug) page blank\n")
        return DriveLoopTest.drive(self, s, [UNCHANGED, UNCHANGED, UNCHANGED], flags)

    def test_plain_loop_reruns_the_forced_debug_pick(self):
        code, lines, _ = self.run_loop(())
        self.assertEqual(code, 1)
        self.assertTrue(any("skipped next.sh pick debug item" in line for line in lines), lines)

    def test_lean_loop_stops_after_one_unchanged_pass(self):
        code, lines, _ = self.run_loop(("--lean",))
        self.assertEqual(code, 0, lines)
        self.assertEqual(re.findall(r" pass \d+: .* changed=(\w+) ", "\n".join(lines)), ["no"])


class WaitPickTest(unittest.TestCase):
    """A `pick: wait` from next.sh ends the loop before any claude session starts."""

    def test_wait_pick_runs_no_pass(self):
        s = Scratch()
        self.addCleanup(s.cleanup)
        with open(os.path.join(s.project, "checkpoint.json"), "w") as f:
            json.dump({"milestone": {"id": "M2", "step": "1b design approval", "waiting": ["Q1"]}}, f)
        with open(os.path.join(s.project, "QUESTIONS.md"), "w") as f:
            f.write("\n\nnext: Q2\n\n## Q1: q\nkind: decision\n\n### Answer\n")
        code, lines, _ = DriveLoopTest.drive(self, s, [CHANGED])
        self.assertEqual(code, 0, lines)
        self.assertTrue(any("pass 1 not run: next.sh pick wait (milestone M2 waits on open Q1" in line
                            for line in lines), lines)
        self.assertFalse(os.path.exists(os.path.join(s.root, "counter")), "no claude session ran")


class YieldTest(unittest.TestCase):
    """A live yield request from a waiting `lock.sh acquire --wait` ends the loop between passes."""

    def assert_lock_free(self, s):
        done = s.run("scripts/lock.sh", "acquire", s.project, "build",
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
        skipped = any("skipped next.sh pick" in line for line in lines)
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

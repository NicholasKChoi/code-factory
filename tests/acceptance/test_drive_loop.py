import json
import os
import re
import stat
import subprocess
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT, Scratch

STUB = """#!/usr/bin/env python3
import json, os, sys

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
if not step.get("no_result"):
    result = {"type": "result", "subtype": "success", "is_error": step.get("failed", False),
              "session_id": "s%d" % n, "num_turns": 1, "result": "headline %d" % n}
    if "cost" in step:
        result["total_cost_usd"] = step["cost"]
    print(json.dumps(result))
sys.exit(1 if step.get("failed") or step.get("no_result") else 0)
"""

CHANGED = {"changed": True}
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


class DriveLoopTest(unittest.TestCase):
    def drive(self, s, steps, **env):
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
            "CODE_FACTORY_DRIVE_RETRY_WAIT": "0",
            "CODE_FACTORY_DRIVE_DEBOUNCE": "0",
            **env,
        }
        # Output goes to a file: the loop's lock renewer leaves a `sleep 20` holding an inherited
        # pipe open, which would make a captured run wait for it.
        out = os.path.join(s.root, "loop.out")
        with open(out, "w") as f:
            done = subprocess.run(
                ["bash", os.path.join(PLUGIN_ROOT, "scripts/drive-loop.sh"), s.project],
                cwd=s.code, env=env, stdout=f, stderr=subprocess.STDOUT, timeout=TIMEOUT)
        with open(out) as f:
            log = f.read().strip().splitlines()[-1]
        with open(log) as f:
            return done.returncode, f.read().splitlines()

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
                got_code, lines = self.drive(s, steps, **env)
                self.assertEqual(got_code, code)
                if stop:
                    self.assertTrue(any(stop in line for line in lines), lines)
                self.assertEqual(self.pass_totals(lines), totals)
                self.assertEqual(self.final_total(lines), final)


if __name__ == "__main__":
    unittest.main()

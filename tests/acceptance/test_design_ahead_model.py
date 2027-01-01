"""State-machine model of scripts/design-ahead (tests/acceptance/models/design-ahead.json).

A world is the project's MILESTONES.md, TASK-GRAPH.md, and checkpoint.json (the core), plus, for the
states that differ in the lane, the design lane's record (design-ahead.json), whether it is committed, and
whether a design-lane lock is live. The delivery, lane, and adopted states check the record; the
unplanned, next-planned, all-done, and bad-checkpoint states check the core alone, so a `record` from them
lands in the same state.
"""
import json
import os
import subprocess
import sys
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT
from modelcheck import ModelCase

BOB = {"CLAUDE_CODE_SESSION_ID": "bob"}
GRAPH = ("| id | title | milestone | status | dependsOn | pr |\n"
         "|----|-------|-----------|--------|-----------|----|\n")
OPEN_PRS = {"openPRs": {"7": {"headSha": "abc1234"}}, "retro": {}}
RECORD = "design-ahead.json"


def section(mid, *statuses):
    rows = "".join("| %s.%d | c | code | | %s |\n" % (mid, n, st) for n, st in enumerate(statuses, 1))
    return ("## %s: outcome\n\n### Exit criteria\n\n| id | criterion | kind | covered by | status |\n"
            "|----|-----------|------|------------|--------|\n%s\n" % (mid, rows))


MILESTONES = "# T: Milestones\n\n" + section("M1", "done", "open")
CORES = {
    "base": (MILESTONES, GRAPH + "| T-001 | a | M1 | ready | | |\n", OPEN_PRS),
    "unplanned": (MILESTONES, GRAPH, OPEN_PRS),
    "next-planned": (MILESTONES, GRAPH + "| T-001 | a | M1 | ready | | |\n| T-002 | b | M2 | draft | | |\n",
                     OPEN_PRS),
    "adopted": (MILESTONES, GRAPH + "| T-001 | a | M1 | ready | | |\n",
                      {**OPEN_PRS, "milestone": {"id": "M2", "step": "1 design", "waiting": []}}),
    "all-done": ("# T: Milestones\n\n" + section("M1", "done"), GRAPH + "| T-001 | a | M1 | ready | | |\n",
                 OPEN_PRS),
    "bad-checkpoint": (MILESTONES, GRAPH + "| T-001 | a | M1 | ready | | |\n", []),
}
# state -> (core, record id or None, committed, lock live or None when the state ignores the lock)
LANE = {
    "delivery": ("base", None, False, False),
    "recorded": ("base", "M2", False, False),
    "held": ("base", "M2", False, True),
    "committed": ("base", "M2", True, None),
    "foreign-record": ("base", "M3", True, None),
}


class DesignAheadModel(ModelCase):
    MODEL = "design-ahead"

    def path(self, name):
        return os.path.join(self.s.project, name)

    def write(self, name, text):
        os.makedirs(os.path.dirname(self.path(name)), exist_ok=True)
        with open(self.path(name), "w") as f:
            f.write(text)

    def read(self, name):
        try:
            with open(self.path(name)) as f:
                return f.read()
        except FileNotFoundError:
            return None

    def state_git(self, *args):
        return self.s.git(*args, cwd=self.s.factory)

    def build(self, core):
        milestones, graph, checkpoint = CORES[core]
        self.write("MILESTONES.md", milestones)
        self.write("TASK-GRAPH.md", graph)
        self.write("checkpoint.json", json.dumps(checkpoint))
        self.state_git("add", "-A")
        self.state_git("commit", "-q", "-m", "state")

    def build_lane(self, state):
        _, record, committed, lock = LANE[state]
        self.build("base")
        self.write(RECORD, json.dumps({"id": record, "step": "1 design"}, indent=2) + "\n")
        if committed:
            self.state_git("add", "--", os.path.join("projects", "test", RECORD))
            self.state_git("commit", "-q", "-m", "record")
        if lock:
            self.s.run("scripts/lock.py", "acquire", "--lane", "design", self.s.project, "design-ahead M2",
                       env=BOB, check=True)

    def core_holds(self, core):
        milestones, graph, checkpoint = CORES[core]
        try:
            held = json.loads(self.read("checkpoint.json"))
        except (TypeError, ValueError):
            return False
        return (self.read("MILESTONES.md"), self.read("TASK-GRAPH.md"), held) == (milestones, graph, checkpoint)

    def lock_live(self):
        done = subprocess.run([sys.executable, os.path.join(PLUGIN_ROOT, "scripts", "lock.py"), "status", "--lane",
                               "design", self.s.project], env=self.s.env, capture_output=True, text=True,
                              timeout=TIMEOUT)
        if done.returncode != 0:
            raise RuntimeError(f"lock.py status exited {done.returncode}: {done.stderr}")
        return bool(done.stdout.strip())

    def lane_holds(self, state):
        core, record, committed, lock = LANE[state]
        text = self.read(RECORD)
        if text is None or json.loads(text) != {"id": record, "step": "1 design"}:
            return False
        rel = os.path.join("projects", "test", RECORD)
        tracked = bool(self.state_git("ls-files", "--", rel))
        clean = not self.state_git("status", "--porcelain", "--", rel)
        return (self.core_holds(core) and tracked == committed and clean == committed
                and (lock is None or self.lock_live() == lock))

    def delivery_holds(self):
        return self.core_holds("base") and self.read(RECORD) is None

    def state_delivery(self):
        self.build("base")

    def state_recorded(self):
        self.build_lane("recorded")

    def state_held(self):
        self.build_lane("held")

    def state_committed(self):
        self.build_lane("committed")

    def state_foreign_record(self):
        self.build_lane("foreign-record")

    def state_unplanned(self):
        self.build("unplanned")

    def state_next_planned(self):
        self.build("next-planned")

    def state_adopted(self):
        self.build("adopted")

    def state_adopted_recorded(self):
        self.build("adopted")
        self.write(RECORD, json.dumps({"id": "M2", "step": "1 design"}, indent=2) + "\n")

    def state_all_done(self):
        self.build("all-done")

    def state_bad_checkpoint(self):
        self.build("bad-checkpoint")

    def is_delivery(self):
        return self.delivery_holds()

    def is_recorded(self):
        return self.lane_holds("recorded")

    def is_held(self):
        return self.lane_holds("held")

    def is_committed(self):
        return self.lane_holds("committed")

    def is_foreign_record(self):
        return self.lane_holds("foreign-record")

    def is_unplanned(self):
        return self.core_holds("unplanned")

    def is_next_planned(self):
        return self.core_holds("next-planned")

    def is_adopted(self):
        return self.core_holds("adopted") and self.read(RECORD) is None

    def is_adopted_recorded(self):
        text = self.read(RECORD)
        return self.core_holds("adopted") and text is not None and json.loads(text) == {"id": "M2", "step": "1 design"}

    def is_all_done(self):
        return self.core_holds("all-done")

    def is_bad_checkpoint(self):
        return self.core_holds("bad-checkpoint")

    def input_start(self):
        return ["start", self.s.project], {}

    def input_start_m3(self):
        return ["start", self.s.project, "M3"], {}

    def input_record(self):
        return ["record", self.s.project, "M2", "1 design"], {}

    def input_adopt(self):
        return ["adopt", self.s.project, "M2"], {}

    def input_commit(self):
        return ["commit", self.s.project, "code-factory: design ahead M2"], {}

    def input_bad_step(self):
        return ["record", self.s.project, "M2", "4 questions"], {}

    def input_no_args(self):
        return [], {}

    def input_unknown_subcommand(self):
        return ["bogus", self.s.project], {}

    def input_wrong_count(self):
        return ["start"], {}

    def input_missing_project(self):
        return ["start", self.s.project + "-gone"], {}


class ModelOriginTest(unittest.TestCase):
    def test_the_live_wrapper_is_gone(self):
        self.assertFalse(os.path.exists(os.path.join(PLUGIN_ROOT, "scripts", "design-ahead.sh")))


if __name__ == "__main__":
    unittest.main()

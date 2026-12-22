"""State-machine model of scripts/next (tests/acceptance/models/next.json).

Every state is the project's pick inputs: BACKLOG.md, the checkpoint, the task graph, and
REPO.md's autoMerge.maxMergeRisk. All of them also hold the same run-report files, so the `report` and
`gaps` forms answer alike in every state. A predicate compares those files to what its builder writes, so
it also fails when the script changed any of them.
"""
import json
import os
import re
import unittest

from fixture import PLUGIN_ROOT
from modelcheck import ModelCase

GRAPH_HEADER = ("| id | title | milestone | criteria | component | risk | dependsOn | relatesTo | branch "
                "| branchTip | status | reworkCount | pr | ticket |\n"
                "|----|-------|-----------|----------|-----------|------|-----------|-----------|--------"
                "|-----------|--------|-------------|----|--------|\n")
GRAPH_MERGEABLE = GRAPH_HEADER + "| ENG-1 | x | M1 | | commands | standard | | | b | | in_review | 0 | 5 | |\n"
GRAPH_BAD = GRAPH_HEADER + "| ENG-1 | x |\n"
BACKLOG = "# Backlog\n\n- (standalone bug) Priority: low. x.\n"
CHECKPOINT = {"milestone": {"id": "M2", "step": "1 design", "waiting": []}}
REPORTS = ["ENG-1-implementer-3.md", "ENG-1-spec-gate-3.md", "ENG-3-spec-gate-1.md", "ENG-3-ticket-2.md"]
SCANNERS = ("docs", "standalone", "milestone")
# state -> (BACKLOG.md, checkpoint.json, TASK-GRAPH.md, maxMergeRisk); None: the file is absent, except the
# graph, which then holds the template's
WORLDS = {
    "idle": (None, None, None, ""),
    "tagged": (BACKLOG, None, None, ""),
    "mergeable": (None, None, GRAPH_MERGEABLE, "high"),
    "milestone-record": (None, json.dumps(CHECKPOINT), None, ""),
    "bad-checkpoint": (None, "[]", None, ""),
    "bad-graph": (None, None, GRAPH_BAD, ""),
    "bad-risk": (None, None, GRAPH_MERGEABLE, "bogus"),
}


def read(path):
    try:
        with open(path) as f:
            return f.read()
    except FileNotFoundError:
        return None


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)

TEMPLATE_GRAPH = read(os.path.join(PLUGIN_ROOT, "templates", "TASK-GRAPH.md"))


class NextModel(ModelCase):
    MODEL = "next"

    def files(self):
        s = self.s
        return {"BACKLOG.md": os.path.join(s.factory, "BACKLOG.md"),
                "checkpoint.json": os.path.join(s.project, "checkpoint.json"),
                "TASK-GRAPH.md": os.path.join(s.project, "TASK-GRAPH.md")}

    def max_merge_risk(self):
        found = re.search(r'(?m)^  maxMergeRisk:\s*"?([a-z]*)"?', read(os.path.join(self.s.factory, "REPO.md")))
        return found.group(1)

    def build(self, state):
        s = self.s
        repo = os.path.join(s.factory, "REPO.md")
        text = read(repo)
        for scanner in SCANNERS:
            text = re.sub(rf'(?m)^(  {scanner}:)\s*\S+', r'\1 ""', text, count=1)
        risk = WORLDS[state][3]
        text = re.sub(r'(?m)^(  maxMergeRisk:)\s*"".*$', rf"\1 {risk or chr(34) * 2}", text, count=1)
        write(repo, text)
        for name, content in zip(self.files(), WORLDS[state][:3]):
            if content is not None:
                write(self.files()[name], content)
        for name in REPORTS:
            write(os.path.join(s.project, "reports", name), "x\n")

    def holds(self, state):
        want = list(WORLDS[state][:3])
        if want[2] is None:
            want[2] = TEMPLATE_GRAPH
        got = [read(path) for path in self.files().values()]
        reports = sorted(os.listdir(os.path.join(self.s.project, "reports")))
        scanners = {n: bool(re.search(rf'(?m)^  {n}:\s*""', read(os.path.join(self.s.factory, "REPO.md"))))
                    for n in SCANNERS}
        return (got == want and reports == sorted(REPORTS) and self.max_merge_risk() == WORLDS[state][3]
                and all(scanners.values()))

    def state_idle(self):
        self.build("idle")

    def state_tagged(self):
        self.build("tagged")

    def state_mergeable(self):
        self.build("mergeable")

    def state_milestone_record(self):
        self.build("milestone-record")

    def state_bad_checkpoint(self):
        self.build("bad-checkpoint")

    def state_bad_graph(self):
        self.build("bad-graph")

    def state_bad_risk(self):
        self.build("bad-risk")

    def is_idle(self):
        return self.holds("idle")

    def is_tagged(self):
        return self.holds("tagged")

    def is_mergeable(self):
        return self.holds("mergeable")

    def is_milestone_record(self):
        return self.holds("milestone-record")

    def is_bad_checkpoint(self):
        return self.holds("bad-checkpoint")

    def is_bad_graph(self):
        return self.holds("bad-graph")

    def is_bad_risk(self):
        return self.holds("bad-risk")

    def input_pick(self):
        return [self.s.project], {}

    def input_lean(self):
        return [self.s.project, "lean"], {}

    def input_candidates(self):
        return [self.s.project, "candidates"], {}

    def input_report_existing(self):
        return [self.s.project, "report", "ENG-1", "implementer"], {}

    def input_report_count(self):
        return [self.s.project, "report", "ENG-1", "implementer", "2"], {}

    def input_report_fresh(self):
        return [self.s.project, "report", "ENG-2", "implementer"], {}

    def input_gaps_latest(self):
        return [self.s.project, "gaps", "ENG-1"], {}

    def input_gaps_none(self):
        return [self.s.project, "gaps", "ENG-2"], {}

    def input_gaps_superseded(self):
        return [self.s.project, "gaps", "ENG-3"], {}

    def input_no_args(self):
        return [], {}

    def input_empty_project(self):
        return [""], {}

    def input_missing_project(self):
        return [self.s.project + "-gone"], {}

    def input_unknown_subcommand(self):
        return [self.s.project, "bogus"], {}

    def input_wrong_count(self):
        return [self.s.project, "lean", "extra"], {}

    def input_bad_id(self):
        return [self.s.project, "gaps", "a/b"], {}

    def input_empty_agent(self):
        return [self.s.project, "report", "ENG-1", ""], {}

    def input_bad_agent(self):
        return [self.s.project, "report", "ENG-1", "Bad"], {}

    def input_bad_count(self):
        return [self.s.project, "report", "ENG-1", "implementer", "0"], {}


class ModelOriginTest(unittest.TestCase):
    def test_the_live_wrapper_is_gone(self):
        self.assertFalse(os.path.exists(os.path.join(PLUGIN_ROOT, "scripts", "next.sh")))


if __name__ == "__main__":
    unittest.main()

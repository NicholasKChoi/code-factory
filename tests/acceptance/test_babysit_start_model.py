"""State-machine model of scripts/babysit-start (tests/acceptance/models/babysit-start.json).

A state is the bytes of REPO.md, TASK-GRAPH.md, and checkpoint.json, or the absence of one. The script
writes nothing, so every transition ends in the state it started in and each predicate compares all three
files, which also makes the states disjoint. Argument shapes are the inputs; the state-independent ones
(usage errors, a missing project dir) run in every world.
"""
import os
import re
import unittest

from fixture import PLUGIN_ROOT
from modelcheck import ModelCase

S1, S2, S3, OLD = "1" * 40, "2" * 40, "3" * 40, "0" * 40
SHAS = {"eng-1-low": S1, "eng-2-mid": S2, "eng-3-top": S3}
COLUMNS = ("id", "title", "milestone", "criteria", "component", "risk", "dependsOn", "relatesTo", "branch",
           "branchTip", "status", "reworkCount", "pr", "ticket")
GRAPH_HEAD = ("# Test: Task graph\n\n| " + " | ".join(COLUMNS) + " |\n|"
              + "|".join("-" * (len(c) + 2) for c in COLUMNS) + "|\n")


def graph_text(rows):
    def line(id, branch, pr):
        cells = {"id": id, "branch": branch, "status": "in_review", "pr": pr}
        return "|" + "".join(f" {cells.get(c, '')} |" if cells.get(c) else " |" for c in COLUMNS) + "\n"
    return GRAPH_HEAD + "".join(line(*r) for r in rows)


STACK = (("T-1", "eng-1-low", "11"), ("T-2", "eng-2-mid", "12"), ("T-3", "eng-3-top", "13"))
GRAPHS = {
    "ok": graph_text(STACK),
    "no-row": graph_text(STACK[:2] + (("T-3", "eng-9-gone", "13"),)),
    "dup-row": graph_text(STACK + (("T-8", "eng-3-top", "14"),)),
    "pr-nan": graph_text(STACK[:2] + (("T-3", "eng-3-top", "#13"),)),
}


def heads(**by_pr):
    items = ", ".join(f'"{pr[1:]}": {{"headSha": "{sha}"}}' for pr, sha in by_pr.items() if sha is not None)
    return '{"openPRs": {%s}}' % items


CHECKPOINTS = {
    "ok": heads(p11=S1, p12=S2, p13=S3),
    "bad-json": "{",
    "array": "[]",
    "open-prs-array": '{"openPRs": []}',
    "entry-not-object": '{"openPRs": {"11": {"headSha": "%s"}, "12": {"headSha": "%s"}, "13": 7}}' % (S1, S2),
    "head-not-string": '{"openPRs": {"11": {"headSha": "%s"}, "12": {"headSha": "%s"}, "13": {"headSha": 7}}}'
                       % (S1, S2),
    "first-stale": heads(p11=OLD, p12=S2, p13=S3),
    "higher-stale": heads(p11=S1, p12=S2, p13=OLD),
    "absent": heads(p11=S1, p12=None, p13=S3),
    "two-stale": heads(p11=S1, p12=OLD, p13=None),
}
# state -> (REPO.md variant, graph variant or None for no file, checkpoint variant or None for no file)
WORLDS = {
    "ok": ("true", "ok", "ok"),
    "off": ("false", "ok", "ok"),
    "broken": ("true", None, None),
    "off-broken": ("false", None, None),
    "babysit-yes": ("yes", "ok", "ok"),
    "babysit-absent": ("absent", "ok", "ok"),
    "no-repo-md": (None, "ok", "ok"),
    "no-graph": ("true", None, "ok"),
    "graph-no-row": ("true", "no-row", "ok"),
    "graph-dup-row": ("true", "dup-row", "ok"),
    "graph-pr-nan": ("true", "pr-nan", "ok"),
    "no-checkpoint": ("true", "ok", None),
    "ckpt-bad-json": ("true", "ok", "bad-json"),
    "ckpt-array": ("true", "ok", "array"),
    "ckpt-open-prs-array": ("true", "ok", "open-prs-array"),
    "ckpt-entry-not-object": ("true", "ok", "entry-not-object"),
    "ckpt-head-not-string": ("true", "ok", "head-not-string"),
    "heads-first-stale": ("true", "ok", "first-stale"),
    "heads-higher-stale": ("true", "ok", "higher-stale"),
    "heads-absent": ("true", "ok", "absent"),
    "heads-two-stale": ("true", "ok", "two-stale"),
}


def repo_text(base, variant):
    line = {"true": None, "false": "babysit: false   # off", "yes": "babysit: yes",
            "absent": "# babysit removed"}[variant]
    return base if line is None else re.sub(r"(?m)^babysit:.*$", line, base)


def entries(*branches):
    return [f"{b}={SHAS[b]}" for b in branches] if branches else [f"{b}={s}" for b, s in SHAS.items()]


def add_methods(namespace):
    for name in WORLDS:
        key = name.replace("-", "_")
        namespace["state_" + key] = lambda self, name=name: self.build(name)
        namespace["is_" + key] = lambda self, name=name: self.holds(name)


class BabysitStartModel(ModelCase):
    MODEL = "babysit-start"

    def _fresh_scratch(self):
        super()._fresh_scratch()
        self.repo_md = os.path.join(self.s.factory, "REPO.md")
        self.graph = os.path.join(self.s.project, "TASK-GRAPH.md")
        self.checkpoint = os.path.join(self.s.project, "checkpoint.json")
        self.base = self.read(self.repo_md)

    @staticmethod
    def read(path):
        if not os.path.exists(path):
            return None
        with open(path) as f:
            return f.read()

    def expected(self, name):
        repo, graph, checkpoint = WORLDS[name]
        return {self.repo_md: None if repo is None else repo_text(self.base, repo),
                self.graph: None if graph is None else GRAPHS[graph],
                self.checkpoint: None if checkpoint is None else CHECKPOINTS[checkpoint]}

    def build(self, name):
        for path, text in self.expected(name).items():
            if text is None:
                if os.path.exists(path):
                    os.remove(path)
            else:
                with open(path, "w") as f:
                    f.write(text)

    def holds(self, name):
        return all(self.read(path) == text for path, text in self.expected(name).items())

    add_methods(locals())

    def walk(self, caller, *flight):
        args = [a for pr in flight for a in ("--in-flight", pr)]
        return [self.s.project, caller, *args, *entries()], {}

    def input_walk_direct(self):
        return self.walk("direct")

    def input_walk_update_push(self):
        return self.walk("update-push")

    def input_walk_fixed(self):
        return self.walk("fixed")

    def input_in_flight_direct(self):
        return self.walk("direct", "11", "12")

    def usage(self, *args, project=None):
        return [project or self.s.project, *args], {}

    def input_missing_project(self):
        return self.usage("direct", *entries("eng-1-low"), project=os.path.join(self.s.root, "absent"))

    def input_usage_before_read(self):
        return self.usage("direct", project=os.path.join(self.s.root, "absent"))

    def input_unknown_caller(self):
        return self.usage("auto-merge", *entries("eng-1-low"))

    def input_no_arguments(self):
        return [self.s.project], {}

    def input_no_entry(self):
        return self.usage("direct")

    def input_entry_no_equals(self):
        return self.usage("direct", "deadbeef1")

    def input_branch_bad_name(self):
        return self.usage("direct", "bad..name=" + S1)

    def input_branch_leading_dash(self):
        return self.usage("direct", "-x=" + S1)

    def input_sha_too_short(self):
        return self.usage("direct", "eng-1-low=abc12")

    def input_sha_uppercase(self):
        return self.usage("direct", "eng-1-low=" + "A" * 40)

    def input_branch_repeated(self):
        return self.usage("direct", f"eng-1-low={S1}", f"eng-1-low={S2}")

    def input_in_flight_update_push(self):
        return self.usage("update-push", "--in-flight", "11", *entries("eng-1-low"))

    def input_in_flight_fixed(self):
        return self.usage("fixed", "--in-flight", "11", *entries("eng-1-low"))

    def input_in_flight_not_a_pr(self):
        return self.usage("direct", "--in-flight", "#11", *entries("eng-1-low"))

    def input_in_flight_zero(self):
        return self.usage("direct", "--in-flight", "0", *entries("eng-1-low"))

    def input_in_flight_no_value(self):
        return self.usage("direct", "--in-flight")

    def input_in_flight_after_entry(self):
        return self.usage("direct", *entries("eng-1-low"), "--in-flight", "11")


class ModelOriginTest(unittest.TestCase):
    def test_the_live_sh_is_gone_and_the_py_exists(self):
        self.assertFalse(os.path.exists(os.path.join(PLUGIN_ROOT, "scripts", "babysit-start.sh")))
        self.assertTrue(os.path.isfile(os.path.join(PLUGIN_ROOT, "scripts", "babysit-start.py")))


if __name__ == "__main__":
    unittest.main()

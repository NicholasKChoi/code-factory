import json
import os
import re
import unittest

from fixture import ScratchCase

S1, S2, S3 = "1" * 40, "2" * 40, "3" * 40
OLD = "9" * 40
STACK = (("eng-1-low", 11, S1), ("eng-2-mid", 12, S2), ("eng-3-top", 13, S3))
GONE = "eng-9-gone=" + S1


def entry(i):
    branch, _, sha = STACK[i]
    return f"{branch}={sha}"


def read(path):
    with open(path) as f:
        return f.read()


def write(path, text):
    with open(path, "w") as f:
        f.write(text)


class BabysitStartCase(ScratchCase):
    """A three-PR stack in the graph, each PR's recorded head its STACK sha, REPO.md babysit true."""

    def setUp(self):
        super().setUp()
        self.repo_md = os.path.join(self.s.factory, "REPO.md")
        self.graph = os.path.join(self.s.project, "TASK-GRAPH.md")
        self.checkpoint = os.path.join(self.s.project, "checkpoint.json")
        for i, (branch, pr, _) in enumerate(STACK, 1):
            self.s.add_row(id=f"T-{i}", branch=branch, pr=pr, status="in_review")
        self.record({pr: sha for _, pr, sha in STACK})
        self.saved = {p: read(p) for p in (self.repo_md, self.graph, self.checkpoint)}

    def reset(self):
        for path, text in self.saved.items():
            write(path, text)

    def record(self, heads):
        write(self.checkpoint,
              json.dumps({"openPRs": {str(pr): {"headSha": sha} for pr, sha in heads.items()}}))

    def set_babysit(self, line):
        write(self.repo_md, re.sub(r"(?m)^babysit:.*$", line, self.saved[self.repo_md]))

    def start(self, *args):
        return self.s.run("scripts/babysit-start.sh", self.s.project, *args)

    def assert_line(self, done, code, out):
        self.assertEqual((done.returncode, done.stdout), (code, out + "\n"), done.stderr)

    def assert_silent(self, done, code):
        self.assertEqual((done.returncode, done.stdout), (code, ""), done.stderr)
        self.assertTrue(done.stderr.strip())


class StartTest(BabysitStartCase):
    def test_start_is_the_first_listed_entry(self):
        cases = [
            ("direct, three children", "direct", [0, 1, 2], "start #11 eng-1-low " + S1),
            ("direct, two children above the lowest", "direct", [1, 2], "start #12 eng-2-mid " + S2),
            ("direct, one child", "direct", [2], "start #13 eng-3-top " + S3),
            ("update-push, pushed PR then children", "update-push", [0, 1, 2],
             "start #11 eng-1-low " + S1),
            ("update-push, pushed PR only", "update-push", [1], "start #12 eng-2-mid " + S2),
            ("fixed, FIXED PR then children", "fixed", [1, 2], "start #12 eng-2-mid " + S2),
            ("fixed, FIXED PR only", "fixed", [0], "start #11 eng-1-low " + S1),
        ]
        for name, caller, walk, out in cases:
            with self.subTest(name):
                self.assert_line(self.start(caller, *map(entry, walk)), 0, out)


class HeadCheckTest(BabysitStartCase):
    def test_every_entry_is_checked(self):
        cases = [
            # name, caller, recorded heads, expected stdout
            ("first entry differs", "direct", {11: OLD, 12: S2, 13: S3},
             f"head-mismatch #11 eng-1-low: recorded {OLD}, passed {S1}"),
            ("higher entry differs", "update-push", {11: S1, 12: S2, 13: OLD},
             f"head-mismatch #13 eng-3-top: recorded {OLD}, passed {S3}"),
            ("higher entry absent", "fixed", {11: S1, 13: S3},
             f"head-mismatch #12 eng-2-mid: recorded none, passed {S2}"),
            ("two entries stale", "direct", {11: S1, 12: OLD},
             f"head-mismatch #12 eng-2-mid: recorded {OLD}, passed {S2}\n"
             f"head-mismatch #13 eng-3-top: recorded none, passed {S3}"),
        ]
        for name, caller, heads, out in cases:
            with self.subTest(name):
                self.record(heads)
                self.assert_line(self.start(caller, entry(0), entry(1), entry(2)), 3, out)


class SkipTest(BabysitStartCase):
    def test_babysit_false_skips_only_the_automatic_callers(self):
        self.set_babysit("babysit: false   # off")
        cases = [
            ("update-push", "skip: REPO.md babysit is false, so update-push starts no babysitting"),
            ("direct", "skip: REPO.md babysit is false, so direct starts no babysitting"),
            ("fixed", "start #11 eng-1-low " + S1),
        ]
        for caller, out in cases:
            with self.subTest(caller):
                self.assert_line(self.start(caller, entry(0), entry(1)), 0, out)

    def test_in_flight_skips_direct(self):
        cases = [
            (["12"], "skip: babysitting in flight on #12, which reaches the rebased PRs"),
            (["11", "12"], "skip: babysitting in flight on #11 #12, which reaches the rebased PRs"),
        ]
        for flights, out in cases:
            with self.subTest(flights):
                args = [a for pr in flights for a in ("--in-flight", pr)]
                self.assert_line(self.start("direct", *args, entry(1), entry(2)), 0, out)

    def test_a_skip_reads_neither_graph_nor_checkpoint(self):
        babysit_off = "skip: REPO.md babysit is false, so direct starts no babysitting"
        in_flight = "skip: babysitting in flight on #11, which reaches the rebased PRs"
        no_graph = lambda: (os.remove(self.graph), os.remove(self.checkpoint))
        cases = [
            ("babysit false, branch with no graph row", "babysit: false", lambda: None,
             ["direct", GONE], babysit_off),
            ("babysit false, no graph or checkpoint", "babysit: false", no_graph,
             ["direct", entry(0)], babysit_off),
            ("in flight, branch with no graph row", "babysit: true", lambda: None,
             ["direct", "--in-flight", "11", GONE], in_flight),
            ("in flight, no graph or checkpoint", "babysit: true", no_graph,
             ["direct", "--in-flight", "11", entry(0)], in_flight),
        ]
        for name, babysit, breaking, args, out in cases:
            with self.subTest(name):
                self.reset()
                self.set_babysit(babysit)
                breaking()
                self.assert_line(self.start(*args), 0, out)


class ReadFailureTest(BabysitStartCase):
    def test_start_path_read_failures(self):
        def edit_graph(old, new):
            text = read(self.graph)
            write(self.graph, text.replace(old, new))

        cases = [
            ("listed branch has no graph row", lambda: edit_graph("eng-3-top", "eng-9-gone")),
            ("graph row has no PR", lambda: edit_graph("| 13 |", "| |")),
            ("graph PR cell is not a number", lambda: edit_graph("| 13 |", "| #13 |")),
            ("two graph rows share the branch",
             lambda: self.s.add_row(id="T-8", branch="eng-3-top", pr=14)),
            ("checkpoint is not JSON", lambda: write(self.checkpoint, "{")),
            ("no checkpoint", lambda: os.remove(self.checkpoint)),
            ("openPRs is not an object", lambda: write(self.checkpoint, '{"openPRs": []}')),
            ("openPRs entry is not an object",
             lambda: write(self.checkpoint, f'{{"openPRs": {{"12": {{"headSha": "{S2}"}}, "13": 7}}}}')),
            ("headSha is not a string",
             lambda: write(self.checkpoint, f'{{"openPRs": {{"12": {{"headSha": "{S2}"}}, '
                                            '"13": {"headSha": 7}}}')),
            ("no graph", lambda: os.remove(self.graph)),
        ]
        for name, breaking in cases:
            with self.subTest(name):
                self.reset()
                self.assert_line(self.start("direct", entry(1), entry(2)), 0,
                                 "start #12 eng-2-mid " + S2)
                breaking()
                self.assert_silent(self.start("direct", entry(1), entry(2)), 1)

    def test_repo_md_read_failures(self):
        cases = [
            ("babysit not true or false", lambda: self.set_babysit("babysit: yes")),
            ("babysit absent", lambda: self.set_babysit("# babysit removed")),
            ("no REPO.md", lambda: os.remove(self.repo_md)),
        ]
        for name, breaking in cases:
            with self.subTest(name):
                self.reset()
                breaking()
                self.assert_silent(self.start("fixed", entry(0)), 1)


class UsageTest(BabysitStartCase):
    def test_usage_errors_exit_2_before_any_read(self):
        os.remove(self.repo_md)
        cases = [
            ("auto-merge caller", ["auto-merge", entry(0)]),
            ("base-behind caller", ["base-behind", entry(0)]),
            ("no entry", ["direct"]),
            ("entry without =", ["direct", "deadbeef1"]),
            ("bad branch name", ["direct", "bad..name=" + S1]),
            ("sha too short", ["direct", "eng-1-low=abc12"]),
            ("sha not hex", ["direct", "eng-1-low=" + "g" * 40]),
            ("repeated branch", ["direct", entry(0), "eng-1-low=" + S2]),
            ("--in-flight with update-push", ["update-push", "--in-flight", "11", entry(0)]),
            ("--in-flight with fixed", ["fixed", "--in-flight", "11", entry(0)]),
            ("--in-flight not a number", ["direct", "--in-flight", "#11", entry(0)]),
            ("--in-flight without a value", ["direct", "--in-flight"]),
            ("--in-flight after an entry", ["direct", entry(0), "--in-flight", "11"]),
        ]
        for name, args in cases:
            with self.subTest(name):
                self.assert_silent(self.start(*args), 2)


if __name__ == "__main__":
    unittest.main()

"""State-machine model of scripts/stale-body (tests/acceptance/models/stale-body.json).

A state is what the script keeps for PR 57 (and PR 58 in `other-pr`): the saved-body files with each
file's head line, and the open `needs-you:` lines of the run logs. A predicate holds when both equal the
state's description exactly, so the states are disjoint and a run that changed either leaves its state.
The fake `gh` is not kept by the script, so each input that reads the PR installs the `gh` it needs.
"""
import glob
import os
import re
import unittest

from modelcheck import ModelCase
from test_stale_body import HEAD, OLD, REPO, StaleBodyCase

NEEDS = re.compile(r"needs-you: PR #(\d+) (?:body retry failed for (\S+):|head moved after (\S+) was"
                   r"|body rewrite unsaved)")
RESOLVED = re.compile(r"resolved: PR #(\d+) (\S+) \(")


def rel(pr, k):
    return f"reports/pr-{pr}-stale-body-{k}.md"


NEW, OLDER, OTHER = rel(57, 10), rel(57, 9), rel(58, 1)
RETRY = f"needs-you: PR #57 body retry failed for {NEW}: gh api --hostname github.com -X PATCH x"
MOVED = (f"needs-you: PR #57 head moved after {NEW} was written; replace the PR body by hand with one "
         f"written for the current head, then delete {NEW}")
MOVED_OTHER = MOVED.replace("#57", "#58").replace(NEW, OTHER)
UNSAVED = ("needs-you: PR #57 body rewrite unsaved (next.sh exit 1): replace the PR body by hand with one "
           "written for the current head, then tell the manager")


def world(files=None, lines=()):
    return {"files": files or {}, "lines": list(lines)}


WORLDS = {
    "idle": world(),
    "matching": world({NEW: HEAD}),
    "retry-pending": world({NEW: HEAD}, [RETRY]),
    "stale": world({NEW: OLD}),
    "moved": world({NEW: OLD}, [MOVED]),
    "several": world({OLDER: OLD, NEW: HEAD}),
    "unsaved": world(lines=[UNSAVED]),
    "other-pr": world({OTHER: OLD}, [MOVED_OTHER]),
    "owner-deleted": world(lines=[MOVED]),
}


def line_key(line):
    m = NEEDS.search(line)
    return (m.group(1), m.group(2) or m.group(3) or "unsaved") if m else None


def open_keys(lines):
    """The (pr, file) of each needs-you line no later resolved line closed, one entry per line."""
    open_ = []
    for line in lines:
        if m := RESOLVED.search(line):
            open_ = [k for k in open_ if k != (m.group(1), m.group(2))]
        elif key := line_key(line):
            open_.append(key)
    return sorted(open_)


class StaleBodyModel(ModelCase, StaleBodyCase):
    MODEL = "stale-body"

    def _fresh_scratch(self):
        super()._fresh_scratch()
        self.prepare()

    def build(self, name):
        spec = WORLDS[name]
        for path, head in spec["files"].items():
            with open(os.path.join(self.s.project, path), "w") as f:
                f.write(f"<!-- stale-body head: {head} -->\nbody\n")
        with open(self.log, "a") as f:
            for line in spec["lines"]:
                f.write(f"09:00 {line}\n")

    def holds(self, name):
        spec = WORLDS[name]
        files = {}
        for path in glob.glob(os.path.join(self.reports, "pr-*-stale-body-*.md")):
            with open(path) as f:
                files[os.path.relpath(path, self.s.project)] = f.readline().split()[-2]
        lines = []
        for path in sorted(glob.glob(os.path.join(self.reports, "run-*.md"))):
            with open(path) as f:
                lines += [line.rstrip("\n") for line in f]
        return files == spec["files"] and open_keys(lines) == open_keys(spec["lines"])

    def state_idle(self): self.build("idle")
    def state_matching(self): self.build("matching")
    def state_retry_pending(self): self.build("retry-pending")
    def state_stale(self): self.build("stale")
    def state_moved(self): self.build("moved")
    def state_several(self): self.build("several")
    def state_unsaved(self): self.build("unsaved")
    def state_other_pr(self): self.build("other-pr")
    def state_owner_deleted(self): self.build("owner-deleted")

    def is_idle(self): return self.holds("idle")
    def is_matching(self): return self.holds("matching")
    def is_retry_pending(self): return self.holds("retry-pending")
    def is_stale(self): return self.holds("stale")
    def is_moved(self): return self.holds("moved")
    def is_several(self): return self.holds("several")
    def is_unsaved(self): return self.holds("unsaved")
    def is_other_pr(self): return self.holds("other-pr")
    def is_owner_deleted(self): return self.holds("owner-deleted")

    def call(self, *args):
        return self.argv(*args), {}

    def read(self, **gh):
        self.gh(**gh)
        return self.call("check", "57")

    def input_check_57_open(self): return self.read()
    def input_check_57_patch_fails(self): return self.read(patch=1)
    def input_check_57_merged(self): return self.read(state="MERGED")
    def input_check_57_closed(self): return self.read(state="CLOSED")
    def input_check_57_read_failed(self): return self.read(view=1)
    def input_check_all(self): return self.call("check")
    def input_sweep(self): return self.call("sweep")
    def input_resolve_rewritten(self): return self.call("resolve", "57", "rewritten")
    def input_resolve_superseded(self): return self.call("resolve", "57", "superseded")
    def input_resolve_replaced(self): return self.call("resolve", "57", "replaced")
    def input_unsaved(self): return self.call("unsaved", "57", "1")
    def input_open_57(self): return self.call("open", "57")
    def input_open_all(self): return self.call("open")

    def input_usage_none(self): return [], {}
    def input_usage_unknown(self): return ["frobnicate"], {}
    def input_usage_check_short(self): return ["check", REPO, self.s.project], {}
    def input_usage_check_long(self): return self.call("check", *["57"] * 96)
    def input_usage_check_pr(self): return self.call("check", "57", "x")
    def input_usage_check_repo(self): return ["check", "repo", self.s.project, self.log], {}
    def input_usage_sweep_args(self): return ["sweep", self.s.project], {}
    def input_usage_resolve_reason(self): return self.call("resolve", "57", "maybe")
    def input_usage_resolve_pr(self): return self.call("resolve", "0", "rewritten")
    def input_usage_unsaved_exit(self): return self.call("unsaved", "57", "x")
    def input_usage_open_pr(self): return self.call("open", "057")
    def input_usage_no_project(self): return ["sweep", os.path.join(self.s.root, "absent"), self.log], {}
    def input_usage_no_log(self): return ["sweep", self.s.project, ""], {}


class ModelFileTest(unittest.TestCase):
    def test_unsaved_line_pattern_names_next_py_only(self):
        patterns = [p for t in StaleBodyModel.MODEL_DATA.transitions if t.id == "unsaved-idle" for p in t.stdout]
        self.assertEqual(len(patterns), 1, patterns)
        line = UNSAVED.replace("next.sh", "%s")
        self.assertTrue(re.search(patterns[0], line % "next.py"), patterns[0])
        self.assertFalse(re.search(patterns[0], line % "next.sh"), patterns[0])


if __name__ == "__main__":
    unittest.main()

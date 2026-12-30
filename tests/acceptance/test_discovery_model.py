"""State-machine model of scripts/discovery (tests/acceptance/models/discovery.json).

A state is the content of `<state dir>/discovery.json`: absent, text that is not JSON, or a set of scanner
entries. An entry is described by how long ago it ran (`old`: at=1; `mid`: two hours; `now`), whether its
`sha` is the code repo's base SHA when the state was built (`base`) or another, and its marks. A predicate
holds when the file holds exactly the scanners the state names, so a run that wrote or changed an entry
leaves its state. What `REPO.md`, `gh`, and the git refs hold is set by each input, since the script's
output depends on it but it never writes it.

The commits behind `base` are made with fixed dates and no parent, so their ids are the same on every
run and the model can name them.
"""
import json
import os
import re
import subprocess
import time
import unittest

import ghstub
from fixture import PLUGIN_ROOT, TIMEOUT
from modelcheck import ModelCase

SCRIPTS = os.path.join(PLUGIN_ROOT, "scripts")
FIRST = "5d04d50feadd3dbb8f1c55444f18f599d46cac31"
SECOND = "894337a99819306e0d4568340cf122f144837b1e"
OTHER_SHA = "0" * 40
GARBAGE = "{not json\n"
MARKS = {"issue": "5", "keep": "1"}
INTERVALS = ("24h", "24h", "7d")


def entry(age, sha, marks=None):
    return {"age": age, "sha": sha, "marks": marks or {}}


def stale(**changes):
    return {"docs": entry("old", "other"), "standalone": entry("old", "other", MARKS),
            "milestone": entry("old", "other"), **changes}


WORLDS = {
    "empty": None,
    "garbage": GARBAGE,
    "stale": stale(),
    "synced": stale(docs=entry("old", "base")),
    "mid": {"docs": entry("mid", "other"), "standalone": entry("mid", "other", MARKS),
            "milestone": entry("mid", "other")},
    "fresh": {"docs": entry("now", "base"), "standalone": entry("now", "base", MARKS),
              "milestone": entry("now", "base")},
    "docs-only": {"docs": entry("now", "base")},
    "rec-docs": stale(docs=entry("now", "base")),
    "rec-standalone": stale(standalone=entry("now", "base", {"issue": "9", "keep": "1", "note": "a=b"})),
    "rec-milestone": stale(milestone=entry("now", "base")),
}
AT = {"old": lambda now: 1, "mid": lambda now: now - 7200, "now": lambda now: now}


class DiscoveryModel(ModelCase):
    MODEL = "discovery"

    def _fresh_scratch(self):
        super()._fresh_scratch()
        self.base = self.s.git("rev-parse", "origin/main")

    @property
    def state_file(self):
        return os.path.join(self.s.factory, "discovery.json")

    def build(self, name):
        world = WORLDS[name]
        if world is None:
            return
        if isinstance(world, str):
            text = world
        else:
            now = int(time.time())
            text = json.dumps({scanner: {"at": AT[e["age"]](now), "sha": self.base if e["sha"] == "base" else OTHER_SHA,
                                         **({"marks": e["marks"]} if e["marks"] else {})}
                               for scanner, e in world.items()})
        with open(self.state_file, "w") as f:
            f.write(text)

    def holds(self, name):
        world = WORLDS[name]
        if not os.path.exists(self.state_file):
            return world is None
        with open(self.state_file) as f:
            text = f.read()
        if isinstance(world, str) or world is None:
            return text == world
        try:
            data = json.loads(text)
        except ValueError:
            return False
        now = time.time()
        if not isinstance(data, dict) or set(data) != set(world):
            return False
        for scanner, want in world.items():
            got = data[scanner]
            if got.get("marks", {}) != want["marks"]:
                return False
            if got.get("sha") != (self.base if want["sha"] == "base" else OTHER_SHA):
                return False
            if abs(got.get("at", 0) - AT[want["age"]](now)) > 300:
                return False
        return True

    def state_empty(self): self.build("empty")
    def state_garbage(self): self.build("garbage")
    def state_stale(self): self.build("stale")
    def state_synced(self): self.build("synced")
    def state_mid(self): self.build("mid")
    def state_fresh(self): self.build("fresh")
    def state_docs_only(self): self.build("docs-only")
    def state_rec_docs(self): self.build("rec-docs")
    def state_rec_standalone(self): self.build("rec-standalone")
    def state_rec_milestone(self): self.build("rec-milestone")

    def is_empty(self): return self.holds("empty")
    def is_garbage(self): return self.holds("garbage")
    def is_stale(self): return self.holds("stale")
    def is_synced(self): return self.holds("synced")
    def is_mid(self): return self.holds("mid")
    def is_fresh(self): return self.holds("fresh")
    def is_docs_only(self): return self.holds("docs-only")
    def is_rec_docs(self): return self.holds("rec-docs")
    def is_rec_standalone(self): return self.holds("rec-standalone")
    def is_rec_milestone(self): return self.holds("rec-milestone")

    def call(self, *args):
        return [args[0], self.s.factory, *args[1:]], {}

    def edit_repo_md(self, pattern, replacement, flags=0):
        path = os.path.join(self.s.factory, "REPO.md")
        with open(path) as f:
            text = f.read()
        text, n = re.subn(pattern, replacement, text, count=1, flags=flags)
        if n != 1:
            raise AssertionError(f"REPO.md has no match for {pattern}")
        with open(path, "w") as f:
            f.write(text)

    def intervals(self, docs, standalone, milestone):
        for scanner, value in zip(("docs", "standalone", "milestone"), (docs, standalone, milestone)):
            self.edit_repo_md(rf"(?m)^(  {scanner}:)\s*\S+", rf'\1 "{value}"')

    def due(self, intervals=INTERVALS, gh=((), 1)):
        self.intervals(*intervals)
        ghstub.stub_issues(self.s, *gh[0], code=gh[1])
        return self.call("due")

    def push_commit(self):
        pusher = os.path.join(self.s.root, "pusher")
        self.s.git("clone", "-q", self.s.origin, pusher, cwd=self.s.root)
        self.s.commit(pusher, "moved.txt", "moved\n", "moved")
        self.s.git("push", "-q", "origin", "main", cwd=pusher)

    def input_due_defaults(self): return self.due()
    def input_due_all_off(self): return self.due(("", "", ""))
    def input_due_unparsable(self): return self.due(("soon", "24", "-1h"))
    def input_due_forms_a(self): return self.due(("90m", "1h", "0.01w"))
    def input_due_forms_b(self): return self.due(("0.05d", "3h", "0.02w"))
    def input_due_forms_c(self): return self.due(("150m", "0.1d", "1w"))
    def input_due_newer_issue(self): return self.due(gh=((7,), 0))
    def input_due_older_issue(self): return self.due(gh=((3,), 0))
    def input_due_issue_at_mark(self): return self.due(gh=((5,), 0))
    def input_due_gh_fails_with_issue(self): return self.due(gh=((7,), 1))

    def input_due_no_block(self):
        self.edit_repo_md(r"(?ms)^discovery:.*?(?=^prAuthor:)", "")
        return self.call("due")

    def input_due_base_moved(self):
        self.push_commit()
        return self.due()

    def input_due_fetch_fails(self):
        self.s.git("remote", "set-url", "origin", os.path.join(self.s.root, "gone.git"))
        return self.due()

    def input_record_docs(self): return self.call("record", "docs")
    def input_record_standalone_marks(self): return self.call("record", "standalone", "issue=9", "note=a=b")

    def input_record_milestone_abbreviated_sha(self):
        self.s.commit(self.s.code, "later.txt", "later\n", "later")
        self.s.git("push", "-q", "origin", "main")
        return self.call("record", "milestone", "--sha", self.base[:10])

    def input_record_no_scanner(self): return self.call("record")
    def input_record_unknown_scanner(self): return self.call("record", "bogus")
    def input_record_sha_without_value(self): return self.call("record", "docs", "--sha")
    def input_record_sha_not_a_commit(self): return self.call("record", "docs", "--sha", "no-such-rev", "issue=2")
    def input_record_sha_names_a_tree(self):
        return self.call("record", "docs", "--sha", self.s.git("rev-parse", "HEAD^{tree}"))
    def input_record_mark_without_equals(self): return self.call("record", "docs", "issue")
    def input_record_valid_sha_then_bad_mark(self): return self.call("record", "docs", "--sha", "origin/main", "bad")

    def make_commit(self, name, want):
        env = dict(self.s.env, GIT_AUTHOR_NAME="m", GIT_AUTHOR_EMAIL="m@example.invalid",
                   GIT_AUTHOR_DATE="2020-01-01T00:00:00+0000", GIT_COMMITTER_NAME="m",
                   GIT_COMMITTER_EMAIL="m@example.invalid", GIT_COMMITTER_DATE="2020-01-01T00:00:00+0000")

        def git(*args, **kw):
            return subprocess.run(["git", *args], cwd=self.s.code, env=env, capture_output=True, text=True,
                                  timeout=TIMEOUT, check=True, **kw).stdout.strip()
        sha = git("commit-tree", git("mktree", input=""), "-m", name)
        if sha != want:
            raise AssertionError(f"commit {name} is {sha}, the model names {want}")
        return sha

    def pin(self, **refs):
        """Points each ref in `refs` (`refs/...` with `/` as `__`) at the fixed commit it is given."""
        for name, sha in refs.items():
            self.make_commit("c1" if sha == FIRST else "c2", sha)
            self.s.git("update-ref", name.replace("__", "/"), sha)

    def input_base_remote_ref(self):
        self.pin(refs__remotes__origin__main=FIRST, refs__heads__main=SECOND)
        return self.call("base")

    def input_base_local_branch(self):
        self.pin(refs__heads__main=SECOND)
        self.s.git("update-ref", "-d", "refs/remotes/origin/main")
        return self.call("base")

    def input_base_key_empty(self):
        self.pin(refs__remotes__origin__main=FIRST, refs__heads__main=SECOND)
        self.edit_repo_md(r"(?m)^baseBranch:.*$", "baseBranch:    # none")
        return self.call("base")

    def input_base_key_absent(self):
        self.pin(refs__remotes__origin__main=FIRST, refs__heads__main=SECOND)
        self.edit_repo_md(r"(?m)^baseBranch:.*\n", "")
        return self.call("base")

    def input_base_named_branch(self):
        self.pin(refs__remotes__origin__dev=FIRST, refs__remotes__origin__main=SECOND, refs__heads__main=SECOND)
        self.edit_repo_md(r"(?m)^baseBranch:.*$", "baseBranch: dev")
        return self.call("base")

    def input_base_unresolved(self):
        self.s.git("update-ref", "-d", "refs/remotes/origin/main")
        self.s.git("branch", "-m", "main", "other")
        return self.call("base")

    def write(self, rel, text):
        path = os.path.join(self.s.factory, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)

    def uncovered(self, gh, *args, code=0):
        ghstub.stub_issues(self.s, *gh, code=code)
        return self.call("uncovered", *args)

    def input_uncovered_lists(self):
        self.write("BACKLOG.md", "- fix (issue #3), abc#4, see #410\n")
        self.write("projects/test/tickets/T-1.md", "Source: GitHub issue #7\n")
        self.write("projects/test/QUESTIONS.md", "asks about #40\n")
        return self.uncovered((12, 3, 7, 40, 41, 41, 5, 4))

    def input_uncovered_above(self): return self.uncovered((2, 5, 9, 12), "5")

    def input_uncovered_other_files(self):
        self.write("discovery/standalone-2026-01-01-1.md", "Issue #6 reported\n")
        self.write("projects/test/reports/run-1.md", "#6\n")
        return self.uncovered((6,))

    def input_uncovered_all_named(self):
        self.write("BACKLOG.md", "- #6 and #8\n")
        return self.uncovered((6, 8))

    def input_uncovered_gh_fails(self): return self.uncovered((6,), code=1)
    def input_uncovered_gh_garbage(self): return self.uncovered(("six",))
    def input_uncovered_bad_above(self): return self.uncovered((6,), "x")

    def input_usage_no_command(self): return [], {}
    def input_usage_no_state_dir(self): return ["due"], {}
    def input_unknown_command(self): return self.call("frobnicate")

    def without_repo_md(self, *args):
        os.remove(os.path.join(self.s.factory, "REPO.md"))
        return self.call(*args)

    def input_due_no_repo_md(self): return self.without_repo_md("due")
    def input_record_no_repo_md(self): return self.without_repo_md("record", "docs")
    def input_base_no_repo_md(self): return self.without_repo_md("base")
    def input_uncovered_no_repo_md(self): return self.without_repo_md("uncovered")


class ModelOriginTest(unittest.TestCase):
    def test_the_live_sh_is_gone_and_the_py_exists(self):
        self.assertFalse(os.path.exists(os.path.join(SCRIPTS, "discovery.sh")))
        self.assertTrue(os.path.isfile(os.path.join(SCRIPTS, "discovery.py")))


if __name__ == "__main__":
    unittest.main()

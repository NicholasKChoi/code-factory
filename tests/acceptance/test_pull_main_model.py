"""State-machine model of scripts/pull-main (tests/acceptance/models/pull-main.json).

A state is the facts `facts()` reads off the scratch code repo: the checked-out branch, how its HEAD
relates to origin's main (told by marker files each side's commit adds), staged and unstaged changes, the
operation markers in the git dir, whether origin's URL is the real one, and the untracked files. Every
state builder starts from the clean checkout on main, makes origin's main one commit (remote.txt) ahead (except `ahead`, which instead commits local.txt to the checkout and leaves origin as it is), and then applies its own change, so a state's facts are all it differs by.
"""
import os
import subprocess
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT
from modelcheck import ModelCase

SCRIPTS = os.path.join(PLUGIN_ROOT, "scripts")
MARKERS = {"merge-head": "MERGE_HEAD", "cherry-pick-head": "CHERRY_PICK_HEAD", "revert-head": "REVERT_HEAD",
           "bisect-log": "BISECT_LOG", "rebase-merge": "rebase-merge", "rebase-apply": "rebase-apply"}


def facts(**changes):
    base = {"branch": "main", "relation": "behind", "staged": False, "unstaged": False, "markers": [],
            "origin_url_real": True, "untracked": []}
    base.update(changes)
    return base


EXPECTED = {
    "behind": facts(),
    "at-tip": facts(relation="at"),
    "at-tip-untracked": facts(relation="at", untracked=["notes.swp"]),
    "ahead": facts(relation="ahead"),
    "diverged": facts(relation="diverged"),
    "wrong-branch": facts(branch="feature"),
    "detached": facts(branch=None),
    "staged": facts(staged=True),
    "unstaged": facts(unstaged=True),
    "origin-unreachable": facts(origin_url_real=False),
    "untracked-clear": facts(untracked=["notes.swp"]),
    "untracked-in-the-way": facts(untracked=["remote.txt"]),
}
for _state, _marker in MARKERS.items():
    EXPECTED[_state] = facts(markers=[_marker])


class PullMainModel(ModelCase):
    MODEL = "pull-main"
    with_state = False

    @property
    def other(self):
        return os.path.join(self.s.root, "other")

    def git_out(self, *args, cwd=None, ok=(0,)):
        done = subprocess.run(["git", *args], cwd=cwd or self.s.code, env=self.s.env, capture_output=True,
                              text=True, timeout=TIMEOUT)
        if done.returncode not in ok:
            raise RuntimeError(f"git {' '.join(args)} exited {done.returncode}: {done.stderr}")
        return done

    def write(self, name, text):
        with open(os.path.join(self.s.code, name), "w") as f:
            f.write(text)

    def marker_path(self, marker):
        return self.git_out("rev-parse", "--path-format=absolute", "--git-path", marker).stdout.strip()

    def build(self, relation="behind", **changes):
        """Origin's main gets remote.txt unless `relation` is `ahead`; `relation` says what the checkout holds: remote.txt too (`at`), a local.txt commit origin lacks (`ahead`, `diverged`), or neither (`behind`)."""
        s = self.s
        s.git("clone", "-q", s.origin, self.other, cwd=s.root)
        if relation == "ahead":
            s.commit(s.code, "local.txt", "local\n", "local")
            return
        s.commit(self.other, "remote.txt", "theirs\n", "remote")
        s.git("push", "-q", "origin", "main", cwd=self.other)
        if relation == "diverged":
            s.commit(s.code, "local.txt", "local\n", "local")
        elif relation == "at":
            s.git("pull", "-q", "--ff-only")

    def mark(self, name):
        path = self.marker_path(name)
        if name.startswith("rebase"):
            os.makedirs(path)
        else:
            with open(path, "w") as f:
                f.write(self.s.git("rev-parse", "HEAD") + "\n")

    def facts(self):
        s = self.s
        head = self.git_out("symbolic-ref", "-q", "--short", "HEAD", ok=(0, 1)).stdout.strip() or None
        listed = set(self.git_out("ls-tree", "-r", "--name-only", "HEAD").stdout.split())
        theirs = set(self.git_out("--git-dir", s.origin, "ls-tree", "-r", "--name-only", "main").stdout.split())
        tip = self.git_out("--git-dir", s.origin, "rev-parse", "main").stdout.strip()
        local = "local.txt" in listed
        remote_missing = "remote.txt" in theirs and "remote.txt" not in listed
        if self.git_out("rev-parse", "HEAD").stdout.strip() == tip:
            relation = "at"
        else:
            relation = {(False, True): "behind", (True, False): "ahead", (True, True): "diverged"}.get(
                (local, remote_missing), "unknown")
        return {
            "branch": head,
            "relation": relation,
            "staged": self.git_out("diff", "--cached", "--quiet", ok=(0, 1)).returncode == 1,
            "unstaged": self.git_out("diff", "--quiet", ok=(0, 1)).returncode == 1,
            "markers": [m for m in MARKERS.values() if os.path.exists(self.marker_path(m))],
            "origin_url_real": self.git_out("remote", "get-url", "origin").stdout.strip() == s.origin,
            "untracked": sorted(self.git_out("ls-files", "--others", "--exclude-standard").stdout.split()),
        }

    def holds(self, state):
        return self.facts() == EXPECTED[state]

    def state_behind(self):
        self.build()

    def state_at_tip(self):
        self.build("at")

    def state_at_tip_untracked(self):
        self.build("at")
        self.write("notes.swp", "mine\n")

    def state_ahead(self):
        self.build("ahead")

    def state_diverged(self):
        self.build("diverged")

    def state_wrong_branch(self):
        self.build()
        self.s.git("checkout", "-q", "-b", "feature")

    def state_detached(self):
        self.build()
        self.s.git("checkout", "-q", "--detach")

    def state_staged(self):
        self.build()
        self.write("staged.txt", "s\n")
        self.s.git("add", "staged.txt")

    def state_unstaged(self):
        self.build()
        self.write("README.md", "edited\n")

    def state_bisect_log(self):
        self.build()
        self.s.git("bisect", "start")

    def state_origin_unreachable(self):
        self.build()
        self.s.git("remote", "set-url", "origin", os.path.join(self.s.root, "missing.git"))

    def state_untracked_clear(self):
        self.build()
        self.write("notes.swp", "mine\n")

    def state_untracked_in_the_way(self):
        self.build()
        self.write("remote.txt", "mine\n")

    def state_merge_head(self):
        self.build()
        self.mark("MERGE_HEAD")

    def state_cherry_pick_head(self):
        self.build()
        self.mark("CHERRY_PICK_HEAD")

    def state_revert_head(self):
        self.build()
        self.mark("REVERT_HEAD")

    def state_rebase_merge(self):
        self.build()
        self.mark("rebase-merge")

    def state_rebase_apply(self):
        self.build()
        self.mark("rebase-apply")

    def is_behind(self):
        return self.holds("behind")

    def is_at_tip(self):
        return self.holds("at-tip")

    def is_at_tip_untracked(self):
        return self.holds("at-tip-untracked")

    def is_ahead(self):
        return self.holds("ahead")

    def is_diverged(self):
        return self.holds("diverged")

    def is_wrong_branch(self):
        return self.holds("wrong-branch")

    def is_detached(self):
        return self.holds("detached")

    def is_staged(self):
        return self.holds("staged")

    def is_unstaged(self):
        return self.holds("unstaged")

    def is_merge_head(self):
        return self.holds("merge-head")

    def is_cherry_pick_head(self):
        return self.holds("cherry-pick-head")

    def is_revert_head(self):
        return self.holds("revert-head")

    def is_bisect_log(self):
        return self.holds("bisect-log")

    def is_rebase_merge(self):
        return self.holds("rebase-merge")

    def is_rebase_apply(self):
        return self.holds("rebase-apply")

    def is_origin_unreachable(self):
        return self.holds("origin-unreachable")

    def is_untracked_clear(self):
        return self.holds("untracked-clear")

    def is_untracked_in_the_way(self):
        return self.holds("untracked-in-the-way")

    def input_pull(self):
        return [self.s.code, "main"], {}

    def input_bad_args(self):
        return [self.s.code], {}

    def input_bad_branch(self):
        return [self.s.code, "bad..name"], {}

    def input_not_a_dir(self):
        return [os.path.join(self.s.root, "missing"), "main"], {}

    def input_no_repo(self):
        outside = os.path.join(self.s.root, "outside")
        os.mkdir(outside)
        return [outside, "main"], {"env": {"GIT_CEILING_DIRECTORIES": self.s.root}}


class ModelOriginTest(unittest.TestCase):
    def test_the_live_sh_is_gone_and_the_py_exists(self):
        self.assertFalse(os.path.exists(os.path.join(SCRIPTS, "pull-main.sh")))
        self.assertTrue(os.path.isfile(os.path.join(SCRIPTS, "pull-main.py")))


if __name__ == "__main__":
    unittest.main()

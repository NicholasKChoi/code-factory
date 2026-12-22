"""State-machine model of scripts/init-state (tests/acceptance/models/init-state.json).

The world is a scratch code repo with an origin, a linked worktree at `<root>/linked`, a directory in no git
repo at `<root>/nogit`, and `<code>/.claude`. A state is read off disk and git config: whether the code repo
has an origin remote, which of origin and the local repo hold the state branch, the code repo's exclude
lines, and what sits at the state dir (inside the repo) and at `<root>/alt-state` (outside it). Origin's
and the local state branches hold different commits (`origin.txt`, `local.txt`), so a clone tells which one
it came from.
"""
import os
import subprocess
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT, Scratch
from modelcheck import ModelCase

SCRIPTS = os.path.join(PLUGIN_ROOT, "scripts")
BRANCH = "code-factory-state"
OTHER = "feature-state"
ELSEWHERE = "/cf-model/elsewhere"
ENTRY = "/.claude/code-factory/"
IGNORE = "worktrees/\nscratch/\nscratch-*/\n"
MARKERS = ("local.txt", "origin.txt")


def world(remote=True, origin_branch=False, local_branch=False, exclude=(), inside=None, outside=None):
    return {"remote": remote, "origin_branch": origin_branch, "local_branch": local_branch, "linked": True,
            "exclude": exclude, "inside": inside, "outside": outside}


def clone(config="root", markers=(), url="none", tracking=False, head=BRANCH, scaffold="none"):
    return ("clone", config, markers, url, tracking, head, scaffold)


NEW = dict(url="origin", tracking=True, scaffold="new")
SPECS = {
    "origin-branch": world(origin_branch=True, local_branch=True),
    "local-branch": world(local_branch=True),
    "local-no-origin": world(remote=False, local_branch=True),
    "nothing": world(),
    "nothing-no-origin": world(remote=False),
    "outside-nothing": world(outside="empty"),
    "clone": world(inside=clone(config="elsewhere")),
    "legacy": world(local_branch=True, inside="worktree"),
    "legacy-listed": world(local_branch=True, exclude=(ENTRY,), inside="worktree"),
    "clone-synced": world(exclude=(ENTRY,), inside=clone()),
    "cloned-origin": world(origin_branch=True, local_branch=True, exclude=(ENTRY,),
                           inside=clone(markers=("origin.txt",), url="origin", tracking=True)),
    "cloned-local": world(local_branch=True, exclude=(ENTRY,),
                          inside=clone(markers=("local.txt",), url="origin", tracking=True)),
    "cloned-local-no-origin": world(remote=False, local_branch=True, exclude=(ENTRY,),
                                    inside=clone(markers=("local.txt",))),
    "created": world(exclude=(ENTRY,), inside=clone(**NEW)),
    "created-no-origin": world(remote=False, exclude=(ENTRY,), inside=clone(scaffold="new")),
    "created-outside": world(outside=clone(**NEW)),
    "created-branch": world(exclude=(ENTRY,), inside=clone(head=OTHER, **NEW)),
}


class InitStateModel(ModelCase):
    MODEL = "init-state"
    with_state = False

    def _fresh_scratch(self):
        super()._fresh_scratch()
        self.dir = self.s.factory
        self.cwd = None
        run = self.s.run
        self.s.run = lambda path, *args, **kw: run(path, *args, cwd=self.cwd, **kw)

    @property
    def linked(self):
        return os.path.join(self.s.root, "linked")

    @property
    def nogit(self):
        return os.path.join(self.s.root, "nogit")

    @property
    def alt(self):
        return os.path.join(self.s.root, "alt-state")

    @property
    def exclude_file(self):
        return os.path.join(self.s.code, ".git", "info", "exclude")

    def query(self, *args, cwd=None):
        done = subprocess.run(["git", *args], cwd=cwd or self.s.code, env=self.s.env, capture_output=True,
                              text=True, timeout=TIMEOUT)
        return done.stdout.strip() if done.returncode == 0 else None

    def seed(self, marker, name):
        """A clone of origin holding an orphan branch `name` with one commit adding `marker`."""
        seed = os.path.join(self.s.root, "seed")
        if not os.path.isdir(seed):
            self.s.git("clone", "-q", self.s.origin, seed, cwd=self.s.root)
        self.s.git("checkout", "-q", "--orphan", name, cwd=seed)
        self.s.git("rm", "-rfq", ".", cwd=seed)
        self.s.commit(seed, marker, "x\n", "state")
        return seed

    def build(self, remote=True, origin_branch=False, local_branch=False):
        s = self.s
        os.makedirs(os.path.join(s.code, ".claude"))
        os.mkdir(self.nogit)
        s.git("worktree", "add", "-q", "-b", "side", self.linked)
        if origin_branch:
            s.git("push", "-q", "origin", f"o:{BRANCH}", cwd=self.seed("origin.txt", "o"))
        if local_branch:
            s.git("fetch", "-q", self.seed("local.txt", "l"), f"l:{BRANCH}")
        if not remote:
            s.git("remote", "remove", "origin")

    def list_entry(self):
        os.makedirs(os.path.dirname(self.exclude_file), exist_ok=True)
        with open(self.exclude_file, "a") as f:
            f.write(ENTRY + "\n")

    def track(self, path, branch):
        self.s.git("config", f"branch.{branch}.remote", "origin", cwd=path)
        self.s.git("config", f"branch.{branch}.merge", f"refs/heads/{branch}", cwd=path)

    def repo_config(self, path):
        self.s.git("config", "code-factory.repo", self.s.code, cwd=path)

    def new_repo(self, path, branch=BRANCH, remote=True, listed=True):
        self.s.git("init", "-q", "-b", branch, path)
        if remote:
            self.s.git("remote", "add", "origin", self.s.origin, cwd=path)
            self.track(path, branch)
        with open(os.path.join(path, ".gitignore"), "w") as f:
            f.write(IGNORE)
        os.mkdir(os.path.join(path, "projects"))
        self.repo_config(path)
        if listed:
            self.list_entry()

    def cloned(self, source, remote):
        self.s.git("clone", "-q", "--single-branch", "-b", BRANCH, source, self.dir, cwd=self.s.root)
        if source != self.s.origin and remote:
            self.s.git("remote", "set-url", "origin", self.s.origin, cwd=self.dir)
            self.track(self.dir, BRANCH)
        elif not remote:
            self.s.git("remote", "remove", "origin", cwd=self.dir)
        self.repo_config(self.dir)
        self.list_entry()

    def listed_clone(self, config):
        self.s.git("init", "-q", "-b", BRANCH, self.dir)
        self.s.git("config", "code-factory.repo", config, cwd=self.dir)

    def observe_dir(self, path):
        if not os.path.lexists(path):
            return None
        if os.path.isfile(os.path.join(path, ".git")):
            return "worktree"
        if not os.path.isdir(os.path.join(path, ".git")):
            return "empty" if not os.listdir(path) else "other"
        config = self.query("config", "code-factory.repo", cwd=path)
        url = self.query("remote", "get-url", "origin", cwd=path)
        head = self.query("symbolic-ref", "--short", "HEAD", cwd=path)
        tracking = (self.query("config", f"branch.{head}.remote", cwd=path) == "origin"
                    and self.query("config", f"branch.{head}.merge", cwd=path) == f"refs/heads/{head}")
        ignore = None
        if os.path.exists(os.path.join(path, ".gitignore")):
            with open(os.path.join(path, ".gitignore")) as f:
                ignore = f.read()
        scaffold = "new" if ignore == IGNORE and os.path.isdir(os.path.join(path, "projects")) else (
            "none" if ignore is None and not os.path.exists(os.path.join(path, "projects")) else "other")
        labels = {self.s.code: "root", ELSEWHERE: "elsewhere", self.s.origin: "origin",
                  os.path.join(self.s.code, ".git"): "local", None: "none"}
        markers = tuple(m for m in MARKERS if os.path.exists(os.path.join(path, m)))
        return ("clone", labels.get(config, config) if config else "unset", markers,
                labels.get(url, url), tracking, head, scaffold)

    def observe(self):
        s = self.s
        lines = ()
        if os.path.exists(self.exclude_file):
            with open(self.exclude_file) as f:
                lines = tuple(x for x in f.read().splitlines() if x and not x.startswith("#"))
        return {
            "remote": self.query("remote", "get-url", "origin") is not None,
            "origin_branch": bool(self.query("ls-remote", "--heads", s.origin, BRANCH)),
            "local_branch": self.query("show-ref", "--verify", "--quiet", f"refs/heads/{BRANCH}") is not None,
            "linked": os.path.isfile(os.path.join(self.linked, ".git")),
            "exclude": lines,
            "inside": self.observe_dir(s.factory),
            "outside": self.observe_dir(self.alt),
        }

    def holds(self, name):
        return self.observe() == SPECS[name]

    def state_origin_branch(self):
        self.build(origin_branch=True, local_branch=True)

    def state_local_branch(self):
        self.build(local_branch=True)

    def state_local_no_origin(self):
        self.build(remote=False, local_branch=True)

    def state_nothing(self):
        self.build()

    def state_nothing_no_origin(self):
        self.build(remote=False)

    def state_outside_nothing(self):
        self.build()
        self.dir = self.alt
        os.mkdir(self.alt)

    def state_clone(self):
        self.build()
        self.listed_clone(ELSEWHERE)

    def state_legacy(self):
        self.build(local_branch=True)
        self.s.git("worktree", "add", "-q", self.dir, BRANCH)

    def state_legacy_listed(self):
        self.state_legacy()
        self.list_entry()

    def state_clone_synced(self):
        self.build()
        self.listed_clone(self.s.code)
        self.list_entry()

    def state_cloned_origin(self):
        self.build(origin_branch=True, local_branch=True)
        self.cloned(self.s.origin, remote=True)

    def state_cloned_local(self):
        self.build(local_branch=True)
        self.cloned(os.path.join(self.s.code, ".git"), remote=True)

    def state_cloned_local_no_origin(self):
        self.build(remote=False, local_branch=True)
        self.cloned(os.path.join(self.s.code, ".git"), remote=False)

    def state_created(self):
        self.build()
        self.new_repo(self.dir)

    def state_created_no_origin(self):
        self.build(remote=False)
        self.new_repo(self.dir, remote=False)

    def state_created_outside(self):
        self.build()
        self.dir = self.alt
        self.new_repo(self.alt, listed=False)

    def state_created_branch(self):
        self.build()
        self.new_repo(self.dir, branch=OTHER)

    def is_origin_branch(self):
        return self.holds("origin-branch")

    def is_local_branch(self):
        return self.holds("local-branch")

    def is_local_no_origin(self):
        return self.holds("local-no-origin")

    def is_nothing(self):
        return self.holds("nothing")

    def is_nothing_no_origin(self):
        return self.holds("nothing-no-origin")

    def is_outside_nothing(self):
        return self.holds("outside-nothing")

    def is_clone(self):
        return self.holds("clone")

    def is_legacy(self):
        return self.holds("legacy")

    def is_legacy_listed(self):
        return self.holds("legacy-listed")

    def is_clone_synced(self):
        return self.holds("clone-synced")

    def is_cloned_origin(self):
        return self.holds("cloned-origin")

    def is_cloned_local(self):
        return self.holds("cloned-local")

    def is_cloned_local_no_origin(self):
        return self.holds("cloned-local-no-origin")

    def is_created(self):
        return self.holds("created")

    def is_created_no_origin(self):
        return self.holds("created-no-origin")

    def is_created_outside(self):
        return self.holds("created-outside")

    def is_created_branch(self):
        return self.holds("created-branch")

    def input_plain(self):
        return [self.dir], {}

    def input_no_arg(self):
        return [], {}

    def input_outside_repo(self):
        self.cwd = self.nogit
        return [self.dir], {"env": {"GIT_CEILING_DIRECTORIES": self.s.root}}

    def input_branch_arg(self):
        return [self.dir, OTHER], {}

    def input_relative(self):
        self.cwd = os.path.join(self.s.code, ".claude")
        return [os.path.relpath(self.dir, self.cwd)], {}

    def input_linked(self):
        self.cwd = self.linked
        return [self.dir], {}


class ModelOriginTest(unittest.TestCase):
    def test_the_live_sh_is_gone_and_the_py_exists(self):
        self.assertFalse(os.path.exists(os.path.join(SCRIPTS, "init-state.sh")))
        self.assertTrue(os.path.isfile(os.path.join(SCRIPTS, "init-state.py")))

    def test_the_py_starts_with_the_python_shebang_and_never_names_the_sh(self):
        with open(os.path.join(SCRIPTS, "init-state.py")) as f:
            text = f.read()
        self.assertEqual(text.splitlines()[0], "#!/usr/bin/env python3")
        self.assertIn("init-state.py", text)
        self.assertNotIn("init-state.sh", text)

    def test_the_worktree_line_names_the_migrate_state_file_that_exists(self):
        s = Scratch(with_state=False)
        self.addCleanup(s.cleanup)
        s.git("worktree", "add", "-q", "-b", BRANCH, s.factory, "main")
        out = s.run("scripts/init-state.py", s.factory, check=True).stdout
        existing = [n for n in ("migrate-state.sh", "migrate-state.py")
                    if os.path.isfile(os.path.join(SCRIPTS, n))]
        self.assertEqual(len(existing), 1, existing)
        self.assertIn(f"run {existing[0]} to convert", out)


if __name__ == "__main__":
    unittest.main()

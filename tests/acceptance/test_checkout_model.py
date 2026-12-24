"""State-machine model of the archived scripts/checkout.sh and of scripts/checkout.py (tests/acceptance/models/checkout.json).

Every state is a world around the path `<root>/eng-1` (what sits there, its graph row, how it relates to
origin's `eng-1`), plus the few bystanders the cases need (a `debug/eng-1` task checkout, a stale
worktree admin dir, another project's unreadable TASK-GRAPH.md). Builders create task and scratch checkouts with the shell original from
`_sh_path()`, so a world does not depend on the impl under test; predicates read what is on disk.
"""
import os
import re
import shlex
import shutil
import subprocess
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT, Scratch
from modelcheck import ModelCase, load_model

MODEL = os.path.join(PLUGIN_ROOT, "tests", "acceptance", "models", "checkout.json")
BRANCH = "eng-1"
OTHER_PROJECT = "other-project"
INTERPRETER_OR_EXTENSION = re.compile(r"\b(bash|sh|python3?)\b|\.(sh|py)\b")
OPERATION_MARKERS = ("rebase-merge", "rebase-apply", "MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD")


def assert_untouched(s, gh_log, record, root):
    """No gh call, origin's refs as the builder left them, and no `.tmp-*` dir left under the root."""
    if os.path.exists(gh_log):
        with open(gh_log) as f:
            calls = f.read()
        if calls:
            raise AssertionError(f"the script called gh: {calls!r}")
    refs = s.git("for-each-ref", "--format=%(refname) %(objectname)", cwd=s.origin)
    if refs != record["refs"]:
        raise AssertionError(f"origin refs changed:\n{record['refs']}\n->\n{refs}")
    left = [n for n in (os.listdir(root) if os.path.isdir(root) else []) if n.startswith(".tmp-")]
    if left:
        raise AssertionError(f"tmp dirs left under the root: {left}")


class World:
    """Builders (`state_*`), predicates (`is_*`), and argv (`input_*`) of the checkout model."""

    # Plumbing.

    def p(self, *parts):
        return os.path.join(self.root, *parts)

    def git(self, *args, cwd=None):
        return self.s.git(*args, cwd=cwd)

    def probe(self, path, *args, alternates=False):
        """Exit status and stdout of a read-only git call. With `alternates` the checkout can read
        origin's objects, so ancestry against an unfetched origin tip is answerable without fetching."""
        env = dict(self.s.env)
        if alternates:
            env["GIT_ALTERNATE_OBJECT_DIRECTORIES"] = os.path.join(self.s.origin, "objects")
        done = subprocess.run(["git", "-C", path, *args], env=env, capture_output=True, text=True,
                              timeout=TIMEOUT)
        return done.returncode, done.stdout.strip()

    def build(self, *args):
        done = self.s.run(self._sh_path(), *args)
        if done.returncode != 0:
            raise RuntimeError(f"building the world: checkout {args!r} exited {done.returncode}: {done.stderr}")

    def world(self):
        """A fresh scratch with origin holding `eng-1` (one commit, f.txt) and a gh that records calls."""
        s = self.s
        self.cache = None
        self.root = os.path.join(s.factory, "worktrees")
        self.others = 0
        gh_log = os.path.join(s.root, "gh-calls")
        with open(os.path.join(s.root, "bin", "gh"), "w") as f:
            f.write(f'#!/usr/bin/env bash\necho "$@" >> "{gh_log}"\nexit 1\n')
        os.chmod(os.path.join(s.root, "bin", "gh"), 0o755)
        self.git("checkout", "-q", "-b", BRANCH, "main")
        s.commit(s.code, "f.txt", "x\n", BRANCH)
        self.git("push", "-q", "origin", BRANCH)
        self.git("checkout", "-q", "main")
        self.git("branch", "-q", "-D", BRANCH)
        self.record = {"refs": self.origin_refs()}
        self.addCleanup(assert_untouched, s, gh_log, self.record, self.root)

    def origin_refs(self):
        return self.git("for-each-ref", "--format=%(refname) %(objectname)", cwd=self.s.origin)

    def origin_clone(self):
        self.others += 1
        other = os.path.join(self.s.root, f"other-{self.others}")
        self.git("clone", "-q", "-b", BRANCH, self.s.origin, other, cwd=self.s.root)
        return other

    def push_from(self, other, force=False):
        self.git("push", "-q", *(["-f"] if force else []), "origin", BRANCH, cwd=other)
        self.record["refs"] = self.origin_refs()

    def advance_origin(self, path="g.txt", text="g\n"):
        other = self.origin_clone()
        self.s.commit(other, path, text, "remote")
        self.push_from(other)

    def rewrite_origin(self):
        """Replaces origin's eng-1 tip with a commit that is not patch-identical to the old one."""
        other = self.origin_clone()
        self.git("reset", "-q", "--hard", "HEAD~1", cwd=other)
        self.s.commit(other, "f.txt", "w\n", "new base")
        self.s.commit(other, "f.txt", "w\nx\n", BRANCH)
        self.push_from(other, force=True)

    def make_clone(self, path):
        self.git("init", "-q", "-b", "side", path)
        self.s.commit(path, "w.txt", "w\n", "w")

    def make_task(self):
        self.build("task", self.s.project, BRANCH)

    def add_row(self, status):
        self.s.add_row(id="T-1", branch=BRANCH, status=status)

    # States: the target absent.

    def state_empty(self):
        self.world()

    def state_debug_task(self):
        self.world()
        self.build("task", self.s.project, f"debug/{BRANCH}", "origin/main")

    def state_stale_admin(self):
        self.world()
        gone = os.path.join(self.s.root, "wt-gone")
        self.git("worktree", "add", "-q", "--detach", gone)
        shutil.rmtree(gone)

    # States: a task checkout, by its row and its relation to origin.

    def state_task_clean(self):
        self.world()
        self.make_task()

    def state_task_live(self):
        self.state_task_clean()
        self.add_row("in_progress")

    def state_task_retired(self):
        self.state_task_clean()
        self.add_row("integrated")

    def state_task_archived(self):
        self.state_task_clean()
        self.add_row("integrated")
        self.s.run("scripts/graph.py", os.path.join(self.s.project, "TASK-GRAPH.md"), "archive", "T-1",
                   check=True)

    def state_task_bad_graph(self):
        self.state_task_clean()
        broken = os.path.join(self.s.factory, "projects", "broken")
        os.makedirs(broken)
        with open(os.path.join(broken, "TASK-GRAPH.md"), "w") as f:
            f.write("no table here\n")

    def state_task_behind(self):
        self.state_task_clean()
        self.advance_origin()

    def state_task_rewritten(self):
        self.state_task_clean()
        self.rewrite_origin()

    def state_task_replay(self):
        self.state_task_behind()
        self.s.commit(self.p(BRANCH), "l.txt", "l\n", "local")

    def state_task_conflict(self):
        self.state_task_clean()
        self.advance_origin("f.txt", "from origin\n")
        self.s.commit(self.p(BRANCH), "f.txt", "mine\n", "clash")
        self.silence_rebase()

    def silence_rebase(self):
        """git's conflict report (hints, advice) differs between versions, so a git wrapper drops it;
        the script's own failure line is what the model pins."""
        wrapper = os.path.join(self.s.root, "bin", "git")
        with open(wrapper, "w") as f:
            f.write('#!/usr/bin/env bash\ncase " $* " in *" rebase "*) exec %s "$@" >/dev/null 2>&1;; esac\n'
                    'exec %s "$@"\n' % ((shlex.quote(shutil.which("git")),) * 2))
        os.chmod(wrapper, 0o755)

    def state_task_stuck(self):
        self.state_task_clean()
        self.git("reset", "-q", "--hard", "HEAD~1", cwd=self.p(BRANCH))
        self.s.commit(self.p(BRANCH), "rewritten.txt", "r\n", "rewritten")

    def state_task_dirty(self):
        self.state_task_behind()
        with open(self.p(BRANCH, "f.txt"), "w") as f:
            f.write("modified\n")

    def state_task_untracked(self):
        self.state_task_behind()
        with open(self.p(BRANCH, "g.txt"), "w") as f:
            f.write("mine\n")

    # States: something else at the target.

    def state_legacy(self):
        self.world()
        self.s.legacy_worktree(BRANCH, f"origin/{BRANCH}")

    def state_legacy_detached(self):
        self.world()
        self.git("worktree", "add", "-q", "--detach", self.p(BRANCH), "main")

    def state_legacy_differs(self):
        self.world()
        self.git("worktree", "add", "-q", "-b", "other", self.p(BRANCH), "main")

    def state_legacy_operation(self):
        self.state_legacy_detached()
        os.mkdir(os.path.join(self.s.code, ".git", "worktrees", BRANCH, "rebase-merge"))

    def state_untagged(self):
        self.world()
        self.make_clone(self.p(BRANCH))

    def state_scratch_own(self):
        self.world()
        self.build("scratch", self.s.project, BRANCH, "origin/main")

    def state_scratch_other(self):
        self.state_scratch_own()
        self.git("config", "code-factory.project", OTHER_PROJECT, cwd=self.p(BRANCH))

    def state_plain(self):
        self.world()
        os.makedirs(self.p(BRANCH))
        with open(self.p(BRANCH, "keep"), "w") as f:
            f.write("k")

    def state_plain_holding(self):
        self.world()
        self.build("task", self.s.project, f"{BRANCH}/inner", "origin/main")

    def state_file(self):
        self.world()
        os.makedirs(self.root)
        with open(self.p(BRANCH), "w") as f:
            f.write("file")

    def state_link(self):
        self.world()
        os.makedirs(self.root)
        target = os.path.join(self.s.root, "link-target")
        os.makedirs(target)
        os.symlink(target, self.p(BRANCH))

    # Predicates.

    def facts(self):
        if self.cache is None:
            self.cache = self.read_world()
        return self.cache

    def read_world(self):
        path = self.p(BRANCH)
        facts = {"kind": self.kind_of(path)}
        facts["debug"] = self.kind_of(self.p("debug", BRANCH)) == "task"
        facts["stale"] = self.stale_admin_dirs()
        facts["broken_graph"] = os.path.exists(os.path.join(self.s.factory, "projects", "broken"))
        facts["row"] = self.row()
        if facts["kind"] == "legacy":
            facts["legacy"] = self.legacy_facts(path)
        if facts["kind"] == "plain":
            facts["holds_checkout"] = any(".git" in names + dirs for _, dirs, names in os.walk(path))
        if facts["kind"] == "task":
            facts["task"] = self.task_facts(path)
        return facts

    def kind_of(self, path):
        if os.path.islink(path):
            return "link"
        if not os.path.exists(path):
            return "absent"
        if not os.path.isdir(path):
            return "file"
        git = os.path.join(path, ".git")
        if os.path.islink(git):
            return "untagged"
        if os.path.isfile(git):
            return "legacy"
        if not os.path.isdir(git):
            return "untagged" if os.path.exists(git) else "plain"
        tag = self.probe(path, "config", "--local", "--get", "code-factory.checkout")[1]
        project = self.probe(path, "config", "--local", "--get", "code-factory.project")[1]
        if tag == "task":
            return "task"
        if tag == "scratch" and project == self.s.project.rsplit("/", 1)[1]:
            return "scratch-own"
        return "scratch-other" if tag == "scratch" and project else "untagged"

    def row(self):
        graph = self.s.project
        for name, kind in (("TASK-GRAPH.md", None), ("ARCHIVE.md", "archived")):
            full = os.path.join(graph, name)
            if not os.path.exists(full):
                continue
            with open(full) as f:
                lines = f.read().splitlines()
            for line in lines:
                if line.startswith("|") and f" {BRANCH} " in line:
                    return kind or ("retired" if " integrated " in line else "live")
        return None

    def stale_admin_dirs(self):
        admin = os.path.join(self.s.code, ".git", "worktrees")
        stale = 0
        for name in os.listdir(admin) if os.path.isdir(admin) else []:
            gitdir = os.path.join(admin, name, "gitdir")
            if not os.path.exists(gitdir):
                stale += 1
                continue
            with open(gitdir) as f:
                stale += not os.path.exists(f.read().strip())
        return stale

    def legacy_facts(self, path):
        head = self.probe(path, "symbolic-ref", "-q", "HEAD")[1]
        admin = os.path.join(self.s.code, ".git", "worktrees", os.path.basename(path))
        operation = any(os.path.exists(os.path.join(admin, m)) for m in OPERATION_MARKERS)
        return {"head": head, "operation": operation}

    def task_facts(self, path):
        facts = {"on_branch": self.probe(path, "symbolic-ref", "-q", "HEAD")[1] == f"refs/heads/{BRANCH}",
                 "status": self.probe(path, "status", "--porcelain")[1]}
        tip = self.probe(path, "rev-parse", f"refs/heads/{BRANCH}")[1]
        remote = self.git("rev-parse", f"refs/heads/{BRANCH}", cwd=self.s.origin)
        facts["known"] = self.probe(path, "rev-parse", "-q", "--verify", f"refs/remotes/origin/{BRANCH}")[1]
        facts["tip_is_remote"] = tip == remote
        facts["remote"] = remote
        facts["tip"] = tip
        facts["tip_in_remote"] = self.probe(path, "merge-base", "--is-ancestor", tip, remote,
                                            alternates=True)[0] == 0
        facts["remote_in_tip"] = self.probe(path, "merge-base", "--is-ancestor", remote, tip,
                                            alternates=True)[0] == 0
        facts["relation"] = self.relation(facts)
        if facts["relation"] == "diverged":
            facts["clash"] = self.clash(path, tip, remote)
            facts["known_in_tip"] = self.probe(path, "merge-base", "--is-ancestor", facts["known"], tip,
                                               alternates=True)[0] == 0
        return facts

    @staticmethod
    def relation(f):
        if f["tip_is_remote"]:
            return "equal"
        if f["remote_in_tip"]:
            return "ahead"
        return "behind" if f["tip_in_remote"] else "diverged"

    def clash(self, path, tip, remote):
        base = self.probe(path, "merge-base", tip, remote, alternates=True)[1]
        mine = set(self.probe(path, "diff", "--name-only", base, tip, alternates=True)[1].split())
        theirs = set(self.probe(path, "diff", "--name-only", base, remote, alternates=True)[1].split())
        return bool(mine & theirs)

    def task_in(self, relations, row=None, broken=False):
        f = self.facts()
        if f["kind"] != "task" or not f["task"]["on_branch"]:
            return False
        t = f["task"]
        return (t["status"] == "" and t["relation"] in relations and f["row"] == row
                and f["broken_graph"] == broken)

    def is_empty(self):
        f = self.facts()
        return f["kind"] == "absent" and not f["debug"] and f["stale"] == 0

    def is_debug_task(self):
        f = self.facts()
        return f["kind"] == "absent" and f["debug"]

    def is_stale_admin(self):
        f = self.facts()
        return f["kind"] == "absent" and not f["debug"] and f["stale"] > 0

    def is_task_clean(self):
        return self.task_in(("equal", "ahead"))

    def is_task_live(self):
        return self.task_in(("equal", "ahead"), "live")

    def is_task_retired(self):
        return self.task_in(("equal", "ahead"), "retired")

    def is_task_archived(self):
        return self.task_in(("equal", "ahead"), "archived")

    def is_task_bad_graph(self):
        return self.task_in(("equal", "ahead"), broken=True)

    def is_task_behind(self):
        return self.task_in(("behind",))

    def is_task_rewritten(self):
        t = self.facts().get("task")
        return self.task_in(("diverged",)) and t["known"] == t["tip"]

    def is_task_replay(self):
        t = self.facts().get("task")
        return (self.task_in(("diverged",)) and t["known"] != t["remote"] and t["known_in_tip"]
                and t["known"] != t["tip"] and not t["clash"])

    def is_task_conflict(self):
        t = self.facts().get("task")
        return (self.task_in(("diverged",)) and t["known"] != t["remote"] and t["known_in_tip"]
                and t["known"] != t["tip"] and t["clash"])

    def is_task_stuck(self):
        t = self.facts().get("task")
        return self.task_in(("diverged",)) and t["known"] == t["remote"] and t["tip"] != t["remote"]

    def dirty_behind(self, untracked):
        f = self.facts()
        if f["kind"] != "task" or not f["task"]["on_branch"] or f["task"]["relation"] != "behind":
            return False
        lines = f["task"]["status"].splitlines()
        return bool(lines) and all(line.startswith("??") for line in lines) == untracked

    def is_task_dirty(self):
        return self.dirty_behind(untracked=False)

    def is_task_untracked(self):
        return self.dirty_behind(untracked=True)

    def legacy_is(self, head, operation=False):
        f = self.facts()
        return f["kind"] == "legacy" and f["legacy"]["operation"] == operation and head(f["legacy"]["head"])

    def is_legacy(self):
        return self.legacy_is(lambda h: h == f"refs/heads/{BRANCH}")

    def is_legacy_detached(self):
        return self.legacy_is(lambda h: h == "")

    def is_legacy_differs(self):
        return self.legacy_is(lambda h: h not in ("", f"refs/heads/{BRANCH}"))

    def is_legacy_operation(self):
        return self.legacy_is(lambda h: h == "", operation=True)

    def is_untagged(self):
        return self.facts()["kind"] == "untagged"

    def is_scratch_own(self):
        return self.facts()["kind"] == "scratch-own"

    def is_scratch_other(self):
        return self.facts()["kind"] == "scratch-other"

    def is_plain(self):
        f = self.facts()
        return f["kind"] == "plain" and not f["holds_checkout"]

    def is_plain_holding(self):
        f = self.facts()
        return f["kind"] == "plain" and f["holds_checkout"]

    def is_file(self):
        return self.facts()["kind"] == "file"

    def is_link(self):
        return self.facts()["kind"] == "link"

    # Inputs.

    def args(self, *argv, env=None):
        self.cache = None
        return list(argv), ({"env": env} if env else {})

    def input_task(self):
        return self.args("task", self.s.project, BRANCH, "origin/main")

    def input_task_bad_base(self):
        return self.args("task", self.s.project, BRANCH, "origin/nope")

    def input_task_self_base(self):
        return self.args("task", self.s.project, BRANCH, BRANCH)

    def input_task_bad_timeout(self):
        return self.args("task", self.s.project, BRANCH, "origin/main",
                         env={"CODE_FACTORY_FETCH_TIMEOUT": "0"})

    def input_scratch(self):
        return self.args("scratch", self.s.project, BRANCH, "origin/main")

    def input_scratch_bad_ref(self):
        return self.args("scratch", self.s.project, "scr-bad", "origin/nope")

    def input_fetch(self):
        return self.args("fetch", self.s.project, self.p(BRANCH), "main")

    def input_fetch_missing(self):
        return self.args("fetch", self.s.project, self.p(BRANCH), "nope")

    def input_remove(self):
        return self.args("remove", self.s.project, BRANCH)

    def input_remove_nested(self):
        return self.args("remove", self.s.project, f"{BRANCH}/inner")

    def input_clean(self):
        return self.args("clean", self.s.project)

    def input_convert(self):
        return self.args("convert", self.s.factory)

    def input_convert_mounted(self):
        table = os.path.join(self.s.root, "mountinfo")
        with open(table, "w") as f:
            f.write(f"36 35 0:30 / {self.p(BRANCH, '.git')} rw - tmpfs tmpfs rw\n")
        return self.args("convert", self.s.factory, env={"CODE_FACTORY_MOUNTINFO": table})

    def input_no_args(self):
        return self.args()

    def input_bad_count(self):
        return self.args("remove", self.s.project)

    def input_bad_slug(self):
        return self.args("remove", os.path.join(self.s.factory, "projects", "a@b"), BRANCH)

    def input_no_repo_md(self):
        return self.args("remove", os.path.join(self.s.root, "nofactory", "projects", "p"), BRANCH)


class CheckoutModel(World, ModelCase):
    MODEL = "checkout"


class ModelFileTest(unittest.TestCase):
    def setUp(self):
        self.model = load_model(MODEL)

    def input_argv(self):
        case = CheckoutModel()
        case.s = Scratch()
        self.addCleanup(case.s.cleanup)
        case.root = os.path.join(case.s.factory, "worktrees")
        argv = {}
        for name in self.model.inputs:
            argv[name] = getattr(case, "input_" + name.replace("-", "_"))()[0]
        return argv

    def test_inputs_cover_every_subcommand_and_a_usage_error(self):
        argv = self.input_argv()
        subcommands = {a[0] for a in argv.values() if a}
        self.assertTrue({"task", "scratch", "fetch", "remove", "clean", "convert"} <= subcommands, subcommands)
        self.assertIn([], argv.values())

    def test_every_exit_code_is_produced_by_a_transition(self):
        self.assertEqual(sorted({t.exit for t in self.model.transitions}), [0, 1, 2, 3, 4, 5])

    def test_no_pattern_names_an_interpreter_or_the_script_extension(self):
        patterns = [(t.id, p) for t in self.model.transitions for p in t.stdout + t.stderr]
        self.assertTrue(any("{script}" in p for _, p in patterns))
        for tid, pattern in patterns:
            self.assertIsNone(INTERPRETER_OR_EXTENSION.search(pattern), f"{tid}: {pattern}")

    def git(self, *args):
        done = subprocess.run(["git", "-C", PLUGIN_ROOT, *args], capture_output=True, text=True, timeout=TIMEOUT)
        return done.returncode, done.stdout.strip()

    def test_origin_commit_holds_the_last_shell_original_and_the_tree_has_none(self):
        origin, path = self.model.origin_commit, self.model.origin_path
        self.assertEqual(path, "scripts/checkout.sh")
        self.assertFalse(os.path.lexists(os.path.join(PLUGIN_ROOT, path)), f"{path} is still in the tree")
        self.assertEqual(self.git("rev-parse", "-q", "--verify", origin + "^{commit}")[0], 0,
                         f"origin.commit {origin} does not resolve")
        self.assertEqual(self.git("merge-base", "--is-ancestor", origin, "HEAD")[0], 0,
                         f"origin.commit {origin} is not an ancestor of HEAD")
        deleting = self.git("log", "-1", "--format=%H", "--", path)[1]
        self.assertEqual(self.git("rev-parse", f"{origin}:{path}"), self.git("rev-parse", f"{deleting}^:{path}"),
                         f"{path} at origin.commit is not its last version before {deleting}")

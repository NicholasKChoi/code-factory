"""checkout.py save, and a second machine going on from what the first one saved."""
import json
import os
import re

from fixture import ScratchCase

WORK = "refs/heads/code-factory-work"
BRANCH = "eng-1-widget"


class SaveCase(ScratchCase):
    def setUp(self):
        super().setUp()
        path = os.path.join(self.s.factory, "REPO.md")
        with open(path) as f:
            text = re.sub(r"(?m)^pushState:.*$", "pushState: true   # shared", f.read())
        with open(path, "w") as f:
            f.write(text)
        self.row("ENG-1", BRANCH)
        self.mine = self.task(BRANCH, "origin/main")

    def row(self, rid, branch, status="needs_review"):
        self.s.add_row(id=rid, status=status, branch=branch)

    def co(self, *args, project=None, env=None):
        done = self.s.run("scripts/checkout.py", args[0], project or self.s.project, *args[1:], env=env)
        return done.returncode, done.stdout.strip(), done.stderr.strip()

    def ok(self, *args, **kw):
        code, out, err = self.co(*args, **kw)
        self.assertEqual((code, err), (0, ""), out)
        return out

    def task(self, *args, **kw):
        return self.ok("task", *args, **kw).split()[1]

    def work(self, path, name="f.txt", text="x\n"):
        return self.s.commit(path, name, text, "work")

    def head(self, path, ref="HEAD"):
        return self.s.git("rev-parse", ref, cwd=path)

    def origin(self, *args):
        return self.s.git(*args, cwd=self.s.origin)

    def saved(self):
        return json.loads(self.origin("show", WORK + ":test.json"))["branches"]

    def second_machine(self):
        """A new clone of the repo with the pushed state; its project dir."""
        self.s.git("add", "REPO.md", "projects", cwd=self.s.factory)
        self.s.git("commit", "-q", "-m", "state", cwd=self.s.factory)
        self.s.git("push", "-q", "origin", "HEAD", cwd=self.s.factory)
        code = os.path.join(self.s.root, "second")
        self.s.git("clone", "-q", self.s.origin, code)
        factory = os.path.join(code, ".claude", "code-factory")
        done = self.s.run("scripts/statesync.py", "clone", factory, cwd=code)
        self.assertEqual(done.returncode, 0, done.stderr)
        return os.path.join(factory, "projects", "test")


class SaveTest(SaveCase):
    def test_saves_only_commits_that_origin_lacks(self):
        os.rename(self.s.origin, self.s.origin + ".away")
        self.assertEqual(self.ok("save"), "current")  # no commit yet, and origin was not asked
        os.rename(self.s.origin + ".away", self.s.origin)
        sha = self.work(self.mine)
        self.assertEqual(self.ok("save"), "saved %s %s" % (BRANCH, sha))
        self.assertEqual(self.saved(), {BRANCH: sha})
        self.assertEqual(self.origin("for-each-ref", "--format=%(refname:short)"), "code-factory-work\nmain")
        self.assertEqual(self.origin("log", "-1", "--format=%an: %s", WORK), "code-factory: test: save eng-1-widget [skip ci]")
        before = self.origin("rev-parse", WORK)
        self.assertEqual(self.ok("save"), "current")
        self.assertEqual(self.origin("rev-parse", WORK), before)
        self.s.git("push", "-q", "origin", BRANCH, cwd=self.mine)
        self.assertEqual(self.ok("save"), "current")

    def test_a_retired_branch_leaves_the_record_and_its_commits_stay(self):
        old = self.work(self.mine)
        self.ok("save")
        graph = os.path.join(self.s.project, "TASK-GRAPH.md")
        self.s.run("scripts/graph.py", graph, "set", "ENG-1", "status=superseded", check=True)
        self.row("ENG-2", "eng-2-gear")
        new = self.work(self.task("eng-2-gear", "origin/main"), "g.txt")
        self.assertEqual(self.ok("save"), "saved eng-2-gear " + new)
        self.assertEqual(self.saved(), {"eng-2-gear": new})
        self.origin("merge-base", "--is-ancestor", old, WORK)

    def test_a_debug_branch_is_not_saved(self):
        self.row("ENG-3", "debug/ENG-3")
        self.work(self.task("debug/ENG-3", "origin/main"))
        self.assertEqual(self.ok("save"), "current")

    def test_off_when_state_is_not_shared(self):
        path = os.path.join(self.s.factory, "REPO.md")
        with open(path) as f:
            text = f.read().replace("pushState: true", "pushState: false")
        with open(path, "w") as f:
            f.write(text)
        self.work(self.mine)
        self.assertEqual(self.ok("save"), "off")

    def test_origin_out_of_reach_is_exit_1(self):
        self.work(self.mine)
        os.rename(self.s.origin, self.s.origin + ".away")
        code, out, err = self.co("save")
        self.assertEqual((code, out), (1, ""))
        self.assertRegex(err, r"^checkout\.py: not saved: eng-1-widget: cannot read origin: .+$")

    def test_usage(self):
        self.assertEqual(self.co("save", "extra")[0], 2)


class SecondMachineTest(SaveCase):
    def test_it_goes_on_from_the_saved_commit_and_back(self):
        sha = self.work(self.mine)
        self.ok("save")
        project = self.second_machine()
        theirs = self.task(BRANCH, "origin/main", project=project)
        self.assertEqual(self.head(theirs), sha)
        newer = self.work(theirs, text="y\n")
        self.assertEqual(self.ok("save", project=project), "saved %s %s" % (BRANCH, newer))
        self.assertEqual(self.ok("task", BRANCH), "updated %s %s" % (self.mine, newer))

    def test_a_branch_rebased_on_the_other_machine_is_taken_as_is(self):
        self.work(self.mine)
        self.ok("save")
        project = self.second_machine()
        theirs = self.task(BRANCH, project=project)
        self.s.git("commit", "-q", "--amend", "-m", "rewritten", cwd=theirs)
        self.ok("save", project=project)
        self.task(BRANCH)
        self.assertEqual(self.head(self.mine), self.head(theirs))

    def test_commits_never_saved_stay(self):
        self.work(self.mine)
        self.ok("save")
        project = self.second_machine()
        self.work(self.task(BRANCH, project=project), text="theirs\n")
        self.ok("save", project=project)
        mine = self.work(self.mine, text="mine\n")
        self.task(BRANCH)
        self.assertEqual(self.head(self.mine), mine)

    def test_a_changed_file_stops_the_move(self):
        sha = self.work(self.mine)
        self.ok("save")
        project = self.second_machine()
        self.work(self.task(BRANCH, project=project), text="theirs\n")
        self.ok("save", project=project)
        with open(os.path.join(self.mine, "f.txt"), "w") as f:
            f.write("editing\n")
        code, _, err = self.co("task", BRANCH)
        self.assertEqual(code, 4)
        self.assertIn("needs a move to the commit another machine saved", err)
        self.assertEqual(self.head(self.mine), sha)

    def test_a_branch_rebased_on_origin_since_wins_over_the_saved_commit(self):
        self.work(self.mine)
        self.ok("save")
        self.s.git("commit", "-q", "--amend", "-m", "rebased", cwd=self.mine)
        self.s.git("push", "-q", "origin", BRANCH, cwd=self.mine)
        theirs = self.task(BRANCH, project=self.second_machine())
        self.assertEqual(self.head(theirs), self.head(self.mine))

    def test_a_dependency_with_no_pr_is_a_usable_base(self):
        sha = self.work(self.mine)
        self.ok("save")
        self.row("ENG-2", "eng-2-gear", "ready")
        project = self.second_machine()
        theirs = self.task("eng-2-gear", BRANCH, project=project)
        self.assertEqual((self.head(theirs), self.head(theirs, BRANCH)), (sha, sha))

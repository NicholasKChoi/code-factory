"""scripts/state-sync.py: a second machine gets the state the first one pushed."""
import os
import shutil

from fixture import ScratchCase

BRANCH = "code-factory-state"


class StateSyncCase(ScratchCase):
    def setUp(self):
        super().setUp()
        self.push_state("true")
        self.push()

    def push_state(self, value):
        path = os.path.join(self.s.factory, "REPO.md")
        with open(path) as f:
            lines = [line for line in f if not line.startswith("pushState:")]
        lines.insert(1, "pushState: %s   # shared\n" % value)
        with open(path, "w") as f:
            f.writelines(lines)
        self.s.git("add", "REPO.md", "projects", cwd=self.s.factory)
        self.s.git("commit", "-q", "-m", "pushState " + value, cwd=self.s.factory)

    def push(self, cwd=None):
        self.s.git("push", "-q", "origin", BRANCH, cwd=cwd or self.s.factory)

    def other_machine_pushes(self, path="projects/test/BOARD.md", text="new\n"):
        """Another clone of the state branch commits and pushes; returns its commit."""
        other = os.path.join(self.s.root, "other")
        if not os.path.exists(other):
            self.s.git("clone", "-q", "-b", BRANCH, self.s.origin, other, cwd=self.s.root)
        self.s.git("pull", "-q", "--ff-only", cwd=other)
        sha = self.s.commit(other, path, text, "from the other machine")
        self.push(other)
        return sha

    def head(self):
        return self.s.git("rev-parse", "HEAD", cwd=self.s.factory)

    def call(self, cmd, factory=None, **env):
        done = self.s.run("scripts/state-sync.py", cmd, factory or self.s.factory, env=env)
        return done.returncode, done.stdout, done.stderr


class PullTest(StateSyncCase):
    def test_nothing_new_is_current_and_unpushed_commits_stay(self):
        self.assertEqual(self.call("pull"), (0, "current\n", ""))
        mine = self.s.commit(self.s.factory, "note.md", "x\n", "not pushed yet")
        self.assertEqual(self.call("pull"), (0, "current\n", ""))
        self.assertEqual(self.head(), mine)

    def test_new_state_is_fast_forwarded_past_unrelated_changes(self):
        old = self.head()
        new = self.other_machine_pushes()
        with open(os.path.join(self.s.factory, "BACKLOG.md"), "w") as f:
            f.write("being edited\n")
        self.assertEqual(self.call("pull"), (0, "updated %s %s\n" % (old, new), ""))
        self.assertEqual(self.head(), new)
        with open(os.path.join(self.s.factory, "BACKLOG.md")) as f:
            self.assertEqual(f.read(), "being edited\n")

    def test_commits_on_both_sides_stop_and_change_nothing(self):
        mine = self.s.commit(self.s.factory, "note.md", "x\n", "mine")
        self.other_machine_pushes()
        code, out, err = self.call("pull")
        self.assertEqual((code, out), (3, ""))
        self.assertRegex(err, r"^state-sync\.py: the state here and on origin/code-factory-state each have commits .*\n$")
        self.assertEqual(self.head(), mine)

    def test_a_changed_file_in_the_way_stops_and_is_kept(self):
        old = self.head()
        self.other_machine_pushes("REPO.md", "theirs\n")
        path = os.path.join(self.s.factory, "REPO.md")
        with open(path, "a") as f:
            f.write("mine\n")
        code, _, err = self.call("pull")
        self.assertEqual(code, 3)
        self.assertIn("are in the way", err)
        self.assertEqual(self.head(), old)
        with open(path) as f:
            self.assertTrue(f.read().endswith("mine\n"))

    def test_state_that_is_not_shared_is_left_alone(self):
        self.push_state("false")
        os.rename(self.s.origin, self.s.origin + ".gone")
        self.assertEqual(self.call("pull"), (0, "off\n", ""))

    def test_no_branch_on_origin_yet(self):
        self.s.git("update-ref", "-d", "refs/heads/" + BRANCH, cwd=self.s.origin)
        self.assertEqual(self.call("pull"), (0, "none\n", ""))

    def test_origin_out_of_reach_is_exit_1(self):
        os.rename(self.s.origin, self.s.origin + ".gone")
        code, out, err = self.call("pull")
        self.assertEqual((code, out), (1, ""))
        self.assertRegex(err, r"^state-sync\.py: git ls-remote: .+\n$")

    def test_usage(self):
        for args in ([], ["pull"], ["push", "x"], ["pull", ""]):
            with self.subTest(args):
                self.assertEqual(self.s.run("scripts/state-sync.py", *args).returncode, 2)
        self.assertEqual(self.call("pull", CODE_FACTORY_FETCH_TIMEOUT="soon")[0], 1)


class CloneTest(StateSyncCase):
    def test_a_machine_with_no_state_gets_the_pushed_state(self):
        head = self.head()
        self.assertEqual(self.call("clone")[:2], (3, "exists: %s\n" % self.s.factory))
        shutil.rmtree(self.s.factory)
        code, out, err = self.call("clone")
        self.assertEqual((code, err), (0, ""))
        self.assertTrue(out.startswith("cloned: %s" % self.s.factory), out)
        self.assertEqual(self.head(), head)
        self.assertTrue(os.path.isdir(self.s.project))
        self.assertEqual(self.s.git("status", "--porcelain"), "")

    def test_a_repo_with_no_factory_stays_untouched(self):
        shutil.rmtree(self.s.factory)
        self.s.git("update-ref", "-d", "refs/heads/" + BRANCH, cwd=self.s.origin)
        self.assertEqual(self.call("clone"), (3, "none: origin has no code-factory-state branch\n", ""))
        self.assertFalse(os.path.exists(self.s.factory))

    def test_origin_out_of_reach_is_exit_1_and_creates_nothing(self):
        shutil.rmtree(self.s.factory)
        os.rename(self.s.origin, self.s.origin + ".gone")
        self.assertEqual(self.call("clone")[0], 1)
        self.assertFalse(os.path.exists(self.s.factory))

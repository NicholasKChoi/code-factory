import os
import unittest

from fixture import ScratchCase

SCRIPT = "scripts/pull-main.sh"


class PullMainCase(ScratchCase):
    with_state = False

    def setUp(self):
        super().setUp()
        self.other = os.path.join(self.s.root, "other")
        self.s.git("clone", "-q", self.s.origin, self.other, cwd=self.s.root)

    def advance_origin(self, path="README.md", text="next\n"):
        self.s.commit(self.other, path, text, "advance")
        self.s.git("push", "-q", "origin", "main", cwd=self.other)
        return self.s.git("rev-parse", "HEAD", cwd=self.other)

    def pull(self, path=None, base="main"):
        return self.s.run(SCRIPT, path or self.s.code, base)

    def snapshot(self):
        with open(os.path.join(self.s.code, "README.md")) as f:
            readme = f.read()
        return (self.s.git("rev-parse", "HEAD"), self.s.git("status", "--porcelain"),
                self.s.git("diff", "HEAD"), self.s.git("for-each-ref", "refs/heads"), readme)

    def git_marker(self, name, text="x\n"):
        path = self.s.git("rev-parse", "--path-format=absolute", "--git-path", name)
        if text is None:
            os.makedirs(path)
        else:
            with open(path, "w") as f:
                f.write(text)

    def assert_skip(self, reason, done):
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len(done.stdout.splitlines()), 1)
        self.assertTrue(done.stdout.startswith("skipped"), done.stdout)
        self.assertIn(reason, done.stdout)


class PullMainTest(PullMainCase):
    def test_fast_forwards_a_clean_checkout_behind_origin(self):
        old = self.s.git("rev-parse", "HEAD")
        new = self.advance_origin()
        done = self.pull()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertTrue(done.stdout.startswith("pulled"), done.stdout)
        self.assertIn(old[:12], done.stdout)
        self.assertIn(new[:12], done.stdout)
        self.assertEqual(self.s.git("rev-parse", "HEAD"), new)
        self.assertEqual(self.s.git("rev-list", "--merges", "--count", "HEAD"), "0")

    def test_current_changes_nothing(self):
        before = self.snapshot()
        done = self.pull()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertTrue(done.stdout.startswith("current"), done.stdout)
        self.assertEqual(self.snapshot(), before)

    def test_a_checkout_path_resolves_to_the_main_checkout(self):
        new = self.advance_origin()
        task = os.path.join(self.s.root, "task")
        self.s.git("clone", "-q", self.s.origin, task, cwd=self.s.root)
        self.s.git("config", "code-factory.repo", self.s.code, cwd=task)
        done = self.pull(task)
        self.assertTrue(done.stdout.startswith("pulled"), done.stdout)
        self.assertEqual(self.s.git("rev-parse", "HEAD"), new)

    def test_untracked_files_do_not_block(self):
        new = self.advance_origin()
        with open(os.path.join(self.s.code, "notes.swp"), "w") as f:
            f.write("mine\n")
        self.assertTrue(self.pull().stdout.startswith("pulled"))
        self.assertEqual(self.s.git("rev-parse", "HEAD"), new)

    def test_an_untracked_file_the_commit_would_overwrite_skips_and_survives(self):
        self.advance_origin("incoming.txt", "theirs\n")
        mine = os.path.join(self.s.code, "incoming.txt")
        with open(mine, "w") as f:
            f.write("mine\n")
        before = self.s.git("rev-parse", "HEAD")
        self.assert_skip("pull failed", self.pull())
        self.assertEqual(open(mine).read(), "mine\n")
        self.assertEqual(self.s.git("rev-parse", "HEAD"), before)

    def test_unfetchable_origin_skips(self):
        self.s.git("remote", "set-url", "origin", os.path.join(self.s.root, "missing.git"))
        self.assert_skip("fetch failed", self.pull())

    def test_a_failing_git_guard_stops_the_script_without_pulling(self):
        self.advance_origin()
        before = self.s.git("rev-parse", "HEAD")
        with open(os.path.join(self.s.code, ".git", "index"), "w") as f:
            f.write("garbage\n")
        done = self.pull()
        self.assertNotIn(done.returncode, (0, 2), done.stderr)
        self.assertEqual(done.stdout, "")
        self.assertEqual(self.s.git("rev-parse", "HEAD"), before)

    def test_bad_arguments_and_unresolvable_path_exit_nonzero(self):
        self.assertEqual(self.s.run(SCRIPT, self.s.code).returncode, 2)
        self.assertEqual(self.pull(base="bad..name").returncode, 2)
        self.assertEqual(self.pull(os.path.join(self.s.root, "nowhere")).returncode, 2)


class PullMainStateDirTest(PullMainCase):
    with_state = True

    def test_the_factory_dir_acts_on_the_code_repo(self):
        new = self.advance_origin()
        done = self.pull(self.s.factory)
        self.assertTrue(done.stdout.startswith("pulled"), done.stdout)
        self.assertEqual(self.s.git("rev-parse", "HEAD"), new)


class PullMainSkipTest(PullMainCase):
    def setUp(self):
        super().setUp()
        self.advance_origin()

    def case_other_branch(self):
        self.s.git("checkout", "-q", "-b", "feature")

    def case_detached(self):
        self.s.git("checkout", "-q", "--detach")

    def case_modified_tracked(self):
        with open(os.path.join(self.s.code, "README.md"), "a") as f:
            f.write("edit\n")

    def case_staged(self):
        with open(os.path.join(self.s.code, "staged.txt"), "w") as f:
            f.write("s\n")
        self.s.git("add", "staged.txt")

    def case_diverged(self):
        self.s.commit(self.s.code, "local.txt", "l\n", "local")

    def case_merge(self):
        self.git_marker("MERGE_HEAD", self.s.git("rev-parse", "HEAD") + "\n")

    def case_rebase(self):
        self.git_marker("rebase-merge", None)

    def case_cherry_pick(self):
        self.git_marker("CHERRY_PICK_HEAD", self.s.git("rev-parse", "HEAD") + "\n")

    def case_bisect(self):
        self.s.git("bisect", "start")

    CASES = [
        ("case_other_branch", "wrong branch"),
        ("case_detached", "detached HEAD"),
        ("case_modified_tracked", "tracked changes"),
        ("case_staged", "tracked changes"),
        ("case_diverged", "not fast-forwardable"),
        ("case_merge", "operation in progress"),
        ("case_rebase", "operation in progress"),
        ("case_cherry_pick", "operation in progress"),
        ("case_bisect", "operation in progress"),
    ]

    def check_skip(self, setup, reason):
        getattr(self, setup)()
        before = self.snapshot()
        self.assert_skip(reason, self.pull())
        self.assertEqual(self.snapshot(), before)


for _setup, _reason in PullMainSkipTest.CASES:
    setattr(PullMainSkipTest, "test_skips_" + _setup[5:],
            lambda self, a=_setup, b=_reason: self.check_skip(a, b))


if __name__ == "__main__":
    unittest.main()

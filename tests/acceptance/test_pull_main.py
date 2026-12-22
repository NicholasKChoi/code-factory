import ast
import os
import subprocess
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase
from modelcheck import load_model

SCRIPT = "scripts/pull-main.py"
MODEL = load_model(os.path.join(PLUGIN_ROOT, "tests", "acceptance", "models", "pull-main.json"))
SKIPS = [t for t in MODEL.transitions if t.stdout and t.stdout[0].startswith("^skipped: ")]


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
        untracked = {}
        for name in self.s.git("ls-files", "--others", "--exclude-standard").splitlines():
            with open(os.path.join(self.s.code, name)) as f:
                untracked[name] = f.read()
        return (self.s.git("rev-parse", "HEAD"), self.s.git("status", "--porcelain"),
                self.s.git("diff", "HEAD"), self.s.git("diff", "--cached"),
                self.s.git("for-each-ref", "refs/heads"), readme, untracked)

    def git_marker(self, name, text="x\n"):
        path = self.s.git("rev-parse", "--path-format=absolute", "--git-path", name)
        if text is None:
            os.makedirs(path)
        else:
            with open(path, "w") as f:
                f.write(text)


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

    def test_ahead_of_origin_is_current_and_changes_nothing(self):
        self.s.commit(self.s.code, "local.txt", "l\n", "local")
        before = self.snapshot()
        done = self.pull()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertRegex(done.stdout, r"^current [0-9a-f]{12}\n$")
        self.assertEqual(self.snapshot(), before)

    def test_a_failing_git_guard_exits_with_gits_status_and_prints_no_line(self):
        self.advance_origin()
        before = self.s.git("rev-parse", "HEAD")
        with open(os.path.join(self.s.code, ".git", "index"), "w") as f:
            f.write("garbage\n")
        git_status = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=self.s.code,
                                    env=self.s.env, capture_output=True, timeout=TIMEOUT).returncode
        self.assertNotIn(git_status, (0, 1, 2))
        done = self.pull()
        self.assertEqual(done.returncode, git_status, done.stderr)
        self.assertEqual(done.stdout, "")
        self.assertEqual(self.s.git("rev-parse", "HEAD"), before)

    def test_each_usage_error_exits_2_naming_the_script_with_no_stdout(self):
        outside = os.path.join(self.s.root, "outside")
        os.mkdir(outside)
        cases = [
            ([self.s.code], {}, r"^usage: pull-main\.py "),
            ([self.s.code, "bad..name"], {}, r"^pull-main\.py: invalid branch name 'bad\.\.name'$"),
            ([os.path.join(self.s.root, "nowhere"), "main"], {}, r"^pull-main\.py: no directory at .+/nowhere$"),
            ([outside, "main"], {"GIT_CEILING_DIRECTORIES": self.s.root},
             r"^pull-main\.py: no code repo found for .+/outside$"),
        ]
        for argv, env, message in cases:
            with self.subTest(argv=argv[1:]):
                done = self.s.run(SCRIPT, *argv, env=env)
                self.assertEqual(done.returncode, 2, done.stderr)
                self.assertEqual(done.stdout, "")
                self.assertRegex(done.stderr.strip(), message)


class PullMainSourceTest(unittest.TestCase):
    path = os.path.join(PLUGIN_ROOT, "scripts", "pull-main.py")

    def test_the_sh_is_gone_and_the_py_starts_with_the_shebang(self):
        self.assertFalse(os.path.exists(os.path.join(PLUGIN_ROOT, "scripts", "pull-main.sh")))
        with open(self.path) as f:
            source = f.read()
        self.assertTrue(source.startswith("#!/usr/bin/env python3\n"))

    def test_the_docstring_names_the_py_and_no_sh_script(self):
        with open(self.path) as f:
            doc = ast.get_docstring(ast.parse(f.read()))
        self.assertIn("pull-main.py", doc)
        self.assertNotIn("pull-main.sh", doc)
        self.assertNotIn("code-repo.sh", doc)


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
        self.advance_origin("remote.txt", "theirs\n")

    def case_wrong_branch(self):
        self.s.git("checkout", "-q", "-b", "feature")

    def case_detached(self):
        self.s.git("checkout", "-q", "--detach")

    def case_unstaged(self):
        with open(os.path.join(self.s.code, "README.md"), "a") as f:
            f.write("edit\n")

    def case_staged(self):
        with open(os.path.join(self.s.code, "staged.txt"), "w") as f:
            f.write("s\n")
        self.s.git("add", "staged.txt")

    def case_diverged(self):
        self.s.commit(self.s.code, "local.txt", "l\n", "local")

    def case_merge_head(self):
        self.git_marker("MERGE_HEAD", self.s.git("rev-parse", "HEAD") + "\n")

    def case_cherry_pick_head(self):
        self.git_marker("CHERRY_PICK_HEAD", self.s.git("rev-parse", "HEAD") + "\n")

    def case_revert_head(self):
        self.git_marker("REVERT_HEAD", self.s.git("rev-parse", "HEAD") + "\n")

    def case_bisect_log(self):
        self.s.git("bisect", "start")

    def case_rebase_merge(self):
        self.git_marker("rebase-merge", None)

    def case_rebase_apply(self):
        self.git_marker("rebase-apply", None)

    def case_origin_unreachable(self):
        self.s.git("remote", "set-url", "origin", os.path.join(self.s.root, "missing.git"))

    def case_untracked_in_the_way(self):
        with open(os.path.join(self.s.code, "remote.txt"), "w") as f:
            f.write("mine\n")

    def check_skip(self, transition):
        setup = getattr(self, "case_" + transition.source.replace("-", "_"), None)
        if setup is None:
            self.fail("no case for the model state " + transition.source)
        setup()
        before = self.snapshot()
        done = self.pull()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len(done.stdout.splitlines()), 1)
        self.assertRegex(done.stdout.strip(), transition.stdout[0])
        self.assertEqual(self.snapshot(), before)


for _t in SKIPS:
    setattr(PullMainSkipTest, "test_skips_" + _t.id.replace("-", "_"), lambda self, t=_t: self.check_skip(t))


if __name__ == "__main__":
    unittest.main()

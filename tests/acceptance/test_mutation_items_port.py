"""The port against the shell original it replaced, and the properties the port must keep: the output of
both is identical, the interpreter's isolation from sibling modules holds, and a failed git command is not
an empty diff."""
import os
import shutil
import stat
import unittest

from fixture import PLUGIN_ROOT, Scratch, ScratchCase
from modelcheck import require_history

ORIGIN = "2c1610790a35209e655113371b8a35fe4e1da1ad"
PY = os.path.join(PLUGIN_ROOT, "scripts", "mutation-items.py")
BASE = "it('a', () => {});\nit('b', () => {});\n"


class PortTest(ScratchCase):
    with_state = False

    def setUp(self):
        super().setUp()
        require_history(self, PLUGIN_ROOT, ORIGIN)
        self.old = os.path.join(Scratch.old_scripts(ORIGIN), "scripts", "mutation-items.sh")
        self.s.commit(self.s.code, "a.test.ts", BASE, "base")

    def write(self, path, text):
        full = os.path.join(self.s.code, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as f:
            f.write(text)

    def both(self, *args):
        """(exit code, stdout, stderr) of the port and the original; the original's name is renamed."""
        py = self.s.run(PY, *args)
        sh = self.s.run(self.old, *args)
        old = (sh.returncode, sh.stdout, sh.stderr.replace("mutation-items.sh", "mutation-items.py"))
        return (py.returncode, py.stdout, py.stderr), old

    def assert_same(self, *args):
        port, old = self.both(*args)
        self.assertEqual(port, old)
        return port

    def test_listing_and_hash_match_the_original_in_each_work_tree_state(self):
        def tracked():
            self.write("a.test.ts", BASE + "expect(1).toBe(1);\n")

        def staged():
            tracked()
            self.s.git("add", "a.test.ts")

        def untracked():
            self.write("b.test.ts", "it('c', () => {});\n")

        def deleted():
            os.remove(os.path.join(self.s.code, "a.test.ts"))

        def moved():
            self.write("a.test.ts", "it('b', () => {});\nit('a', () => {});\n")

        def non_test():
            self.write("src/a.ts", "x\n")

        base = self.s.git("rev-parse", "HEAD")
        for make in (tracked, staged, untracked, deleted, moved, non_test):
            with self.subTest(state=make.__name__):
                self.s.git("reset", "-q", "--hard", base)
                self.s.git("clean", "-qfd")
                make()
                code, out, _ = self.assert_same(self.s.code, "HEAD")
                self.assertEqual(code, 0)
                self.assertTrue(out.startswith("at %s " % base))

    def test_check_matches_the_original_for_each_problem(self):
        self.write("b.test.ts", "it('c', () => {});\n")
        done = self.s.run(PY, self.s.code, "HEAD", check=True)
        stamp = done.stdout.split("\n")[0].split(" ")[2]
        row = "| `b.test.ts:1` | flip | t.py:1 |"
        reports = {
            "complete": ("at abcdef1 %s" % stamp, row),
            "none": ("at abcdef1 %s" % stamp, "| `b.test.ts:1` | flip | none |"),
            "stale": ("at abcdef1 %s" % ("0" * 16), row),
            "no-rows": ("at abcdef1 %s" % stamp, ""),
            "no-at": ("", row),
        }
        for label, (at, rows) in reports.items():
            with self.subTest(report=label):
                path = os.path.join(self.s.root, "impl-1.md")
                with open(path, "w") as f:
                    f.write("## Mutation checks\n\n`%s`\n\n| item | break | failing line |\n|---|---|---|\n%s\n"
                            % (at, rows))
                code, out, _ = self.assert_same("check", self.s.code, "HEAD", path)
                self.assertEqual(code, 0 if label == "complete" else 1)
        for label, report in (("no section", "## Report\n"), ("unreadable", None)):
            with self.subTest(report=label):
                path = os.path.join(self.s.root, "impl-1.md")
                if report is not None:
                    with open(path, "w") as f:
                        f.write(report)
                else:
                    os.remove(path)
                self.assertEqual(self.assert_same("check", self.s.code, "HEAD", path)[0], 1)

    def test_a_stdlib_named_module_beside_the_script_is_not_imported(self):
        beside = os.path.join(self.s.root, "beside")
        os.mkdir(beside)
        copy = shutil.copy(PY, beside)
        for name in ("hashlib", "re", "subprocess"):
            with open(os.path.join(beside, name + ".py"), "w") as f:
                f.write("raise ImportError('shadowed')\n")
        done = self.s.run(copy, self.s.code, "HEAD")
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        self.assertEqual(len(done.stdout.splitlines()), 1)

    def test_a_failed_git_command_is_not_an_empty_diff(self):
        self.write("b.test.ts", "it('c', () => {});\n")
        self.assertEqual(len(self.s.run(PY, self.s.code, "HEAD").stdout.splitlines()), 2)
        real = shutil.which("git", path=self.s.env["PATH"])
        wrapper = os.path.join(self.s.root, "bin", "git")
        with open(wrapper, "w") as f:
            f.write('#!/bin/sh\nfor a in "$@"; do [ "$a" = diff ] && exit 1; done\nexec %s "$@"\n' % real)
        os.chmod(wrapper, os.stat(wrapper).st_mode | stat.S_IXUSR)
        done = self.s.run(PY, self.s.code, "HEAD")
        self.assertEqual((done.returncode, done.stdout), (1, ""))
        self.assertIn("mutation-items.py: git diff failed", done.stderr)


if __name__ == "__main__":
    unittest.main()

import os
import unittest

from fixture import ScratchCase

SCRIPT = "scripts/tree-record.sh"


class TreeRecordTest(ScratchCase):
    with_state = False

    def record(self, directory=None):
        return self.s.run(SCRIPT, directory or self.s.code)

    def hash_of(self, directory=None):
        done = self.record(directory)
        self.assertEqual(done.returncode, 0, done.stderr)
        lines = done.stdout.splitlines()
        self.assertTrue(lines[-1].startswith("hash "), done.stdout)
        return lines[-1]

    def write(self, path, text):
        with open(os.path.join(self.s.code, path), "w") as f:
            f.write(text)

    def test_editing_an_untracked_file_changes_the_hash(self):
        clean = self.hash_of()
        self.write("new.txt", "one\n")
        created = self.hash_of()
        self.write("new.txt", "two\n")
        edited = self.hash_of()
        self.assertEqual(len({clean, created, edited}), 3)

    def test_two_edits_of_a_tracked_file_differ(self):
        self.write("README.md", "first\n")
        first = self.hash_of()
        self.write("README.md", "second\n")
        self.assertNotEqual(first, self.hash_of())

    def test_renaming_an_untracked_file_changes_the_hash(self):
        self.write("a.txt", "same\n")
        before = self.hash_of()
        os.rename(os.path.join(self.s.code, "a.txt"), os.path.join(self.s.code, "b.txt"))
        self.assertNotEqual(before, self.hash_of())

    def test_ignored_file_does_not_change_the_hash(self):
        self.write(".gitignore", "ignored.txt\n")
        with self.subTest(case="ignored file appears"):
            before = self.hash_of()
            self.write("ignored.txt", "one\n")
            self.assertEqual(before, self.hash_of())
        with self.subTest(case="ignored file content changes"):
            before = self.hash_of()
            self.write("ignored.txt", "two\n")
            self.assertEqual(before, self.hash_of())

    def test_status_listing_names_untracked_files(self):
        self.write("new.txt", "x\n")
        self.assertIn("?? new.txt", self.record().stdout.splitlines())

    def test_unchanged_tree_prints_identical_output(self):
        self.write("new.txt", "x\n")
        self.write("README.md", "changed\n")
        self.assertEqual(self.record().stdout, self.record().stdout)

    def test_failures_exit_non_zero_with_no_hash_line(self):
        plain = os.path.join(self.s.root, "plain")
        os.mkdir(plain)
        for target in (plain, os.path.join(self.s.root, "missing")):
            with self.subTest(target=target):
                done = self.record(target)
                self.assertEqual(done.returncode, 1)
                self.assertNotIn("hash ", done.stdout)

    def test_failed_diff_is_not_hashed_as_empty_input(self):
        empty = os.path.join(self.s.root, "empty-repo")
        self.s.git("init", "-q", empty)
        done = self.record(empty)
        self.assertEqual(done.returncode, 1)
        self.assertNotIn("hash ", done.stdout)

    def test_usage_error(self):
        self.assertEqual(self.s.run(SCRIPT).returncode, 2)

    def test_empty_dir_is_a_usage_error_not_the_cwd(self):
        done = self.s.run(SCRIPT, "")
        self.assertEqual(done.returncode, 2)
        self.assertNotIn("hash ", done.stdout)


if __name__ == "__main__":
    unittest.main()

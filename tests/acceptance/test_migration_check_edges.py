"""`migration-check.py` entry selection and stateVersion parsing at the CLI boundary."""
import os
import unittest

import test_migration_check as base


class EntrySelectionTest(base.MigrationCheckCase):
    def test_a_dangling_symlink_is_not_a_migration(self):
        self.tree(["020-a.md", "021-b.md"])
        os.symlink(os.path.join(self.migrations, "gone"), os.path.join(self.migrations, "021-dangling.md"))
        done = self.run_check()
        self.assertEqual((done.returncode, done.stdout), (0, ""), done.stderr)

    def test_a_live_symlink_counts_as_a_migration(self):
        self.tree(["020-a.md", "021-b.md"])
        os.symlink(os.path.join(self.migrations, "021-b.md"), os.path.join(self.migrations, "021-link.md"))
        lines = self.fails()
        self.assertEqual(len(lines), 1, lines)
        self.assertIn("021-link.md", lines[0])

    def test_entries_without_a_three_digit_dash_prefix_are_ignored(self):
        self.tree(["020-a.md", "021-b.md"])
        for name in ("README.md", "0100-x.md", "12-x.md", "003_x.md", "004x.md"):
            with open(os.path.join(self.migrations, name), "w") as f:
                f.write("x\n")
        done = self.run_check()
        self.assertEqual((done.returncode, done.stdout), (0, ""), done.stderr)


class StateVersionParsingTest(base.MigrationCheckCase):
    def test_blanks_after_the_colon_are_allowed(self):
        self.tree(["020-a.md", "021-b.md"])
        self.repo_md("stateVersion:\t  21\n")
        done = self.run_check()
        self.assertEqual((done.returncode, done.stdout), (0, ""), done.stderr)

    def test_the_first_stateversion_line_decides(self):
        self.tree(["020-a.md", "021-b.md"])
        self.repo_md("stateVersion: 21\nstateVersion: 28\n")
        done = self.run_check()
        self.assertEqual((done.returncode, done.stdout), (0, ""), done.stderr)
        self.repo_md("stateVersion: 28\nstateVersion: 21\n")
        lines = self.fails()
        self.assertEqual(len(lines), 1, lines)
        self.assertIn("stateVersion 28", lines[0])

    def test_leading_zeros_in_the_stateversion_are_read_as_decimal(self):
        self.tree([f"{n:03d}-m.md" for n in range(20, 29)])
        self.repo_md("stateVersion: 028\n")
        done = self.run_check()
        self.assertEqual((done.returncode, done.stdout), (0, ""), done.stderr)


if __name__ == "__main__":
    unittest.main()

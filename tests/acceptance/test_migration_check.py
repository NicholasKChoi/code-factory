"""`migration-check.sh` fails on duplicate or missing migration numbers and on a stateVersion that is not the highest."""
import os
import shutil
import subprocess
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase


class MigrationCheckCase(ScratchCase):
    def setUp(self):
        super().setUp()
        self.plugin = os.path.join(self.s.root, "plugin")
        self.migrations = os.path.join(self.plugin, "migrations")
        self.templates = os.path.join(self.plugin, "templates")
        os.makedirs(os.path.join(self.plugin, "scripts"))
        os.makedirs(self.migrations)
        os.makedirs(self.templates)
        shutil.copy(os.path.join(PLUGIN_ROOT, "scripts", "migration-check.sh"), os.path.join(self.plugin, "scripts"))

    def tree(self, names, version="stateVersion: {}"):
        for name in names:
            with open(os.path.join(self.migrations, name), "w") as f:
                f.write("x\n")
        highest = max(int(n[:3]) for n in names)
        self.repo_md(f"host: x\n{version.format(highest)}\n")

    def repo_md(self, text):
        with open(os.path.join(self.templates, "REPO.md"), "w") as f:
            f.write(text)

    def run_check(self):
        return subprocess.run(["bash", os.path.join(self.plugin, "scripts", "migration-check.sh")],
                              env=self.s.env, capture_output=True, text=True, timeout=TIMEOUT)

    def fails(self):
        done = self.run_check()
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        return done.stdout.splitlines()


class NumberingTest(MigrationCheckCase):
    def test_a_consistent_tree_mixing_extensions_passes(self):
        self.tree(["001-a.sh", "002-b.md", "003-c.sh"])
        done = self.run_check()
        self.assertEqual((done.returncode, done.stdout), (0, ""), done.stderr)

    def test_two_files_with_one_number_fail_naming_both_whatever_their_extensions(self):
        for names in (["001-a.sh", "002-x.sh", "002-y.sh"], ["001-a.sh", "002-x.sh", "002-y.md"]):
            with self.subTest(names=names):
                for old in os.listdir(self.migrations):
                    os.remove(os.path.join(self.migrations, old))
                self.tree(names)
                lines = self.fails()
                self.assertEqual(len(lines), 1, lines)
                self.assertIn("002", lines[0])
                self.assertIn(names[1], lines[0])
                self.assertIn(names[2], lines[0])

    def test_a_gap_fails_naming_the_missing_number(self):
        self.tree(["001-a.sh", "002-b.sh", "004-d.sh"])
        self.assertEqual(self.fails(), ["missing migration number 003"])

    def test_numbering_that_does_not_start_at_001_fails(self):
        self.tree(["002-b.sh", "003-c.sh"])
        self.assertEqual(self.fails(), ["missing migration number 001"])

    def test_a_000_migration_fails_naming_it_whatever_its_extension_or_company(self):
        for names in (["000-z.sh", "001-a.sh"], ["000-z.md", "001-a.sh"], ["000-z.sh"]):
            with self.subTest(names=names):
                for old in os.listdir(self.migrations):
                    os.remove(os.path.join(self.migrations, old))
                self.tree(names)
                lines = self.fails()
                self.assertEqual(len(lines), 1, lines)
                self.assertIn(names[0], lines[0])

    def test_a_stateversion_off_the_highest_number_fails_in_both_directions(self):
        for version in ("stateVersion: 4", "stateVersion: 2"):
            with self.subTest(version=version):
                self.tree(["001-a.sh", "002-b.sh", "003-c.sh"])
                self.repo_md(f"{version}\n")
                lines = self.fails()
                self.assertEqual(len(lines), 1, lines)
                self.assertIn("stateVersion", lines[0])

    def test_a_missing_template_or_stateversion_fails(self):
        self.tree(["001-a.sh"])
        self.repo_md("host: x\n")
        self.assertIn("no stateVersion", self.fails()[0])
        os.remove(os.path.join(self.templates, "REPO.md"))
        self.assertIn("missing", self.fails()[0])

    def test_numbers_with_leading_zeros_08_and_09_are_read_as_base_10(self):
        self.tree([f"{n:03d}-m.sh" for n in range(1, 11)])
        done = self.run_check()
        self.assertEqual((done.returncode, done.stdout), (0, ""), done.stderr)

    def test_the_repos_own_tree_passes(self):
        done = subprocess.run(["bash", os.path.join(PLUGIN_ROOT, "scripts", "migration-check.sh")],
                              env=self.s.env, capture_output=True, text=True, timeout=TIMEOUT)
        self.assertEqual((done.returncode, done.stdout), (0, ""), done.stderr)


if __name__ == "__main__":
    unittest.main()

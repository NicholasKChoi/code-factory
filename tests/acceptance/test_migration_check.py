"""`migration-check.py` fails on duplicate or missing migration numbers, a stateVersion that is not the highest, and a `.sh` migration."""
import os
import shutil
import subprocess
import sys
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
        shutil.copy(os.path.join(PLUGIN_ROOT, "scripts", "migration-check.py"), os.path.join(self.plugin, "scripts"))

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
        return subprocess.run([sys.executable, os.path.join(self.plugin, "scripts", "migration-check.py")],
                              env=self.s.env, capture_output=True, text=True, timeout=TIMEOUT)

    def fails(self):
        done = self.run_check()
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        return done.stdout.splitlines()


class NumberingTest(MigrationCheckCase):
    def test_a_consistent_tree_mixing_extensions_passes(self):
        self.tree(["020-a.py", "021-b.md", "022-c.py"])
        done = self.run_check()
        self.assertEqual((done.returncode, done.stdout), (0, ""), done.stderr)

    def test_two_files_with_one_number_fail_naming_both_whatever_their_extensions(self):
        for names in (["020-a.py", "021-x.py", "021-y.py"], ["020-a.py", "021-x.py", "021-y.md"]):
            with self.subTest(names=names):
                for old in os.listdir(self.migrations):
                    os.remove(os.path.join(self.migrations, old))
                self.tree(names)
                lines = self.fails()
                self.assertEqual(len(lines), 1, lines)
                self.assertIn("021", lines[0])
                self.assertIn(names[1], lines[0])
                self.assertIn(names[2], lines[0])

    def test_a_gap_fails_naming_the_missing_number(self):
        self.tree(["020-a.py", "021-b.py", "023-d.py"])
        self.assertEqual(self.fails(), ["missing migration number 022"])

    def test_numbering_that_does_not_start_at_020_fails(self):
        self.tree(["021-b.py", "022-c.py"])
        self.assertEqual(self.fails(), ["missing migration number 020"])

    def test_a_000_migration_fails_naming_it_whatever_its_extension_or_company(self):
        for names in (["000-z.py", "020-a.py"], ["000-z.md", "020-a.py"], ["000-z.py"]):
            with self.subTest(names=names):
                for old in os.listdir(self.migrations):
                    os.remove(os.path.join(self.migrations, old))
                self.tree(names)
                lines = self.fails()
                self.assertEqual(len(lines), 1, lines)
                self.assertIn(names[0], lines[0])

    def test_a_stateversion_off_the_highest_number_fails_in_both_directions(self):
        for version in ("stateVersion: 23", "stateVersion: 21"):
            with self.subTest(version=version):
                self.tree(["020-a.py", "021-b.py", "022-c.py"])
                self.repo_md(f"{version}\n")
                lines = self.fails()
                self.assertEqual(len(lines), 1, lines)
                self.assertIn("stateVersion", lines[0])

    def test_a_missing_template_or_stateversion_fails(self):
        self.tree(["020-a.py"])
        self.repo_md("host: x\n")
        self.assertIn("no stateVersion", self.fails()[0])
        os.remove(os.path.join(self.templates, "REPO.md"))
        self.assertIn("missing", self.fails()[0])

    def test_numbers_with_a_leading_zero_are_read_as_base_10(self):
        self.tree([f"{n:03d}-m.md" for n in range(20, 31)])
        done = self.run_check()
        self.assertEqual((done.returncode, done.stdout), (0, ""), done.stderr)

    def test_the_repos_own_tree_passes(self):
        done = subprocess.run([sys.executable, os.path.join(PLUGIN_ROOT, "scripts", "migration-check.py")],
                              env=self.s.env, capture_output=True, text=True, timeout=TIMEOUT)
        self.assertEqual((done.returncode, done.stdout), (0, ""), done.stderr)


class NewShRuleTest(MigrationCheckCase):
    def test_a_sh_fails_naming_it_but_py_and_md_pass(self):
        for ext, code in (("sh", 1), ("py", 0), ("md", 0)):
            with self.subTest(ext=ext):
                shutil.rmtree(self.migrations)
                os.makedirs(self.migrations)
                self.tree(["020-a.py", f"021-x.{ext}"])
                done = self.run_check()
                self.assertEqual(done.returncode, code, done.stdout + done.stderr)
                self.assertEqual(len(done.stdout.splitlines()), code, done.stdout)
                if code:
                    self.assertIn("021-x.sh", done.stdout)
                    self.assertIn(".py or .md", done.stdout)

    def test_it_is_reported_with_a_gap(self):
        self.tree(["020-a.py", "022-x.sh"])
        lines = self.fails()
        self.assertEqual(len(lines), 2, lines)
        self.assertIn("missing migration number 021", lines)

    def test_it_is_reported_beside_a_duplicate_that_names_the_same_file(self):
        self.tree(["020-x.sh", "020-y.md"])
        lines = self.fails()
        self.assertEqual(len(lines), 2, lines)
        self.assertTrue(any(line.startswith("duplicate") and "020-x.sh" in line for line in lines), lines)
        self.assertTrue(any(line.startswith("migration 020-x.sh") for line in lines), lines)


class CallerTest(unittest.TestCase):
    def test_the_sh_is_gone_and_the_ci_step_runs_the_py(self):
        self.assertFalse(os.path.exists(os.path.join(PLUGIN_ROOT, "scripts", "migration-check.sh")))
        self.assertTrue(os.path.isfile(os.path.join(PLUGIN_ROOT, "scripts", "migration-check.py")))
        with open(os.path.join(PLUGIN_ROOT, ".github", "workflows", "ci.yml")) as f:
            lines = f.read().splitlines()
        step = lines.index("      - name: Migration numbers")
        self.assertEqual(lines[step + 1].strip(), "run: python3 scripts/migration-check.py")


if __name__ == "__main__":
    unittest.main()

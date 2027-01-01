"""`state-version.py` lists the migrations newer than REPO.md's stateVersion and classifies each by its first five lines."""
import os
import shutil
import subprocess
import sys
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase


class StateVersionCase(ScratchCase):
    def setUp(self):
        super().setUp()
        self.plugin = os.path.join(self.s.root, "plugin")
        self.migrations = os.path.join(self.plugin, "migrations")
        os.makedirs(os.path.join(self.plugin, "scripts"))
        os.makedirs(self.migrations)
        shutil.copy(os.path.join(PLUGIN_ROOT, "scripts", "state-version.py"), os.path.join(self.plugin, "scripts"))
        self.state = os.path.join(self.s.root, "state-dir")
        os.makedirs(self.state)
        self.repo_md("stateVersion: 0\n")

    def repo_md(self, text):
        with open(os.path.join(self.state, "REPO.md"), "w") as f:
            f.write(text)

    def migration(self, name, text):
        path = os.path.join(self.migrations, name)
        with open(path, "wb" if isinstance(text, bytes) else "w") as f:
            f.write(text)
        return os.path.realpath(path)

    def call(self, *args, cwd=None):
        return subprocess.run([sys.executable, os.path.join(self.plugin, "scripts", "state-version.py"), *args],
                              env=self.s.env, cwd=cwd, capture_output=True, text=True, timeout=TIMEOUT)

    def run_state(self, code):
        done = self.call(self.state)
        self.assertEqual(done.returncode, code, done.stdout + done.stderr)
        self.assertEqual(done.stderr, "")
        return done.stdout.splitlines()

    def pending(self):
        return self.run_state(1)[1:]


class OutputTest(StateVersionCase):
    def test_missing_repo_md_prints_on_stdout_only_and_exits_2(self):
        os.remove(os.path.join(self.state, "REPO.md"))
        self.assertEqual(self.run_state(2), [f"no REPO.md in {self.state}"])

    def test_current_state_prints_only_the_version_line_also_when_ahead(self):
        self.migration("001-a.md", "required: yes\n")
        self.migration("002-b.md", "x\n")
        self.repo_md("stateVersion: 2\n")
        self.assertEqual(self.run_state(0), ["current 2 target 2"])
        self.repo_md("stateVersion: 9\n")
        self.assertEqual(self.run_state(0), ["current 9 target 2"])

    def test_behind_lists_only_higher_numbers_in_name_order_with_the_target_the_highest(self):
        self.migration("003-c.md", "x\n")
        second = self.migration("002-b.md", "x\n")
        self.migration("001-a.md", "required: yes\n")
        self.repo_md("stateVersion: 1\n")
        top = self.migration("010-z.md", "x\n")
        self.migration("005-e.md", "x\n")
        lines = self.run_state(1)
        self.assertEqual(lines[0], "current 1 target 10")
        self.assertEqual([line.rsplit(" ", 1)[0] for line in lines[1:]],
                         [second, os.path.join(self.migrations, "003-c.md"),
                          os.path.join(self.migrations, "005-e.md"), top])

    def test_an_empty_argument_ignores_a_repo_md_in_the_working_directory(self):
        done = self.call("", cwd=self.state)
        self.assertEqual((os.path.exists("/REPO.md"), done.returncode, done.stdout),
                         (False, 2, "no REPO.md in \n"), done.stderr)

    def test_no_argument_exits_1_with_a_message_on_stderr_and_nothing_on_stdout(self):
        done = self.call()
        self.assertEqual(done.returncode, 1)
        self.assertEqual(done.stdout, "")
        self.assertNotEqual(done.stderr.strip(), "")


class TooOldTest(StateVersionCase):
    def test_a_state_that_needs_a_removed_migration_exits_3_and_lists_none(self):
        self.migration("020-a.md", "x\n")
        self.migration("021-b.md", "required: yes\n")
        for text, version in (("stateVersion: 18\n", 18), ("name: x\n", 0)):
            with self.subTest(text=text):
                self.repo_md(text)
                lines = self.run_state(3)
                self.assertEqual(lines[0], f"current {version} target 21")
                self.assertEqual(len(lines), 2, lines)
                self.assertRegex(lines[1], r"too old .* version 19: .* commit [0-9a-f]{40}$")

    def test_the_version_just_below_the_lowest_migration_still_upgrades(self):
        kept = self.migration("020-a.md", "x\n")
        self.repo_md("stateVersion: 19\n")
        self.assertEqual(self.run_state(1), ["current 19 target 20", f"{kept} optional"])


class KindTest(StateVersionCase):
    def test_marker_in_the_first_five_lines_is_required_and_a_later_one_optional(self):
        top = self.migration("001-a.md", "required: yes\n\nDo it.\n")
        fifth = self.migration("002-b.md", "x\nx\nx\nx\nrequired: yes\n")
        sixth = self.migration("003-c.md", "x\nx\nx\nx\nx\nrequired: yes\n")
        none = self.migration("004-d.md", "required: no\n")
        self.assertEqual(self.pending(), [f"{top} required", f"{fifth} required",
                                          f"{sixth} optional", f"{none} optional"])

    def test_kind_by_content_and_extension(self):
        cases = [
            ("the marker is a substring of a longer line and short files work", [
                ("001-a.md", "not required: yesterday\n", "required"),
                ("002-b.md", "required: yes", "required"),
                ("003-c.md", "", "optional"),
            ]),
            ("a py migration is classified from its first five lines", [
                ("001-a.py", "#!/usr/bin/env python3\n# required: yes\nprint(1)\n", "required"),
                ("002-b.py", "#!/usr/bin/env python3\n# required: no\nprint(1)\n", "optional"),
            ]),
            ("invalid utf8 does not fail the run", [
                ("001-a.md", b"\xff\xfe required: yes\n\x80\n", "required"),
                ("002-b.md", b"x\n\xff\n", "optional"),
            ]),
            ("md, sh and py migrations are all listed", [
                ("001-a.md", "x\n", "optional"),
                ("002-b.sh", "x\n", "optional"),
                ("003-c.py", "x\n", "optional"),
            ]),
        ]
        for name, files in cases:
            with self.subTest(name):
                shutil.rmtree(self.migrations)
                os.makedirs(self.migrations)
                expected = [f"{self.migration(file, text)} {kind}" for file, text, kind in files]
                self.assertEqual(self.pending(), expected)


class VersionTest(StateVersionCase):
    def test_stateversion_parsing(self):
        self.migration("012-a.md", "x\n")
        cases = [
            ("no line", "name: x\n", 0),
            ("non-numeric", "stateVersion: abc\n", 0),
            ("leading zeros are decimal", "stateVersion: 007\n", 7),
            ("leading zero on a number that is not octal", "stateVersion: 010\n", 10),
            ("first matching line wins", "stateVersion: 3\nstateVersion: 5\n", 3),
            ("blanks after the colon", "stateVersion:    \t4\n", 4),
            ("no space after the colon", "stateVersion:6\n", 6),
            ("an indented line is not the field", " stateVersion: 6\n", 0),
        ]
        for name, text, version in cases:
            with self.subTest(name):
                self.repo_md(text)
                done = self.call(self.state)
                self.assertEqual(done.stdout.splitlines()[0], f"current {version} target 12")


class EntryTest(StateVersionCase):
    def test_a_symlinked_migration_is_printed_by_its_real_path(self):
        real = os.path.join(self.s.root, "elsewhere", "real.md")
        os.makedirs(os.path.dirname(real))
        with open(real, "w") as f:
            f.write("required: yes\n")
        os.symlink(real, os.path.join(self.migrations, "001-link.md"))
        self.assertEqual(self.pending(), [f"{os.path.realpath(real)} required"])

    def test_a_dangling_symlink_and_names_without_the_number_prefix_are_ignored(self):
        os.symlink(os.path.join(self.s.root, "nowhere"), os.path.join(self.migrations, "009-dangling.md"))
        for name in ("README.md", "10-short.md", "0001-long.md", "abc-x.md", "005x.md", "_005-a.md"):
            self.migration(name, "x\n")
        kept = self.migration("001-ok.md", "x\n")
        self.assertEqual(self.run_state(1), ["current 0 target 1", f"{kept} optional"])


class OriginTest(unittest.TestCase):
    def test_the_old_state_version_sh_is_deleted(self):
        self.assertFalse(os.path.exists(os.path.join(PLUGIN_ROOT, "scripts", "state-version.sh")))


if __name__ == "__main__":
    unittest.main()

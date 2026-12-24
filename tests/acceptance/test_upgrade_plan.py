import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase

ALICE = {"CLAUDE_CODE_SESSION_ID": "alice"}
BOB = {"CLAUDE_CODE_SESSION_ID": "bob"}
COPIED = ("upgrade-plan.py", "state-version.py", "lock.py", "plugin.py", "code-repo.py")
SAFE = "required: no\n\nDo it.\n"


class UpgradePlanCase(ScratchCase):
    """Runs a copy of upgrade-plan.py beside its own migrations dir, so each test picks what is pending.
    The state's REPO.md sits at stateVersion 0, so every migration the test writes is pending."""

    def setUp(self):
        super().setUp()
        self.plugin = os.path.join(self.s.root, "plugin")
        self.scripts = os.path.join(self.plugin, "scripts")
        self.migrations = os.path.join(self.plugin, "migrations")
        os.makedirs(self.scripts)
        os.makedirs(self.migrations)
        for name in COPIED:
            shutil.copy(os.path.join(PLUGIN_ROOT, "scripts", name), self.scripts)
            os.chmod(os.path.join(self.scripts, name), 0o644)
        repo_md = os.path.join(self.s.factory, "REPO.md")
        with open(repo_md) as f:
            text = f.read()
        with open(repo_md, "w") as f:
            f.write(re.sub(r"(?m)^stateVersion:.*$", "stateVersion: 0", text))

    def set_version(self, version):
        repo_md = os.path.join(self.s.factory, "REPO.md")
        with open(repo_md) as f:
            text = f.read()
        with open(repo_md, "w") as f:
            f.write(re.sub(r"(?m)^stateVersion:.*$", f"stateVersion: {version}", text))

    def migration(self, name, text=SAFE):
        path = os.path.join(self.migrations, name)
        with open(path, "wb" if isinstance(text, bytes) else "w") as f:
            f.write(text)
        return os.path.realpath(path)

    def run_script(self, name, *args):
        interpreter = sys.executable if name.endswith(".py") else "bash"
        return subprocess.run([interpreter, os.path.join(self.scripts, name), *args], cwd=self.s.code,
                              env=self.s.env, capture_output=True, text=True, timeout=TIMEOUT)

    def plan(self, *args):
        return self.run_script("upgrade-plan.py", *(args or (self.s.factory, self.s.project)))

    def stub(self, name, text):
        with open(os.path.join(self.scripts, name), "w") as f:
            f.write(text)

    def stub_lock_status(self, *lines):
        self.stub("lock.py", f"print({chr(10).join(lines)!r})\n")

    def acquire(self, owner, project, mode="drive"):
        os.makedirs(project, exist_ok=True)
        done = self.s.run("scripts/lock.py", "acquire", project, mode, env=owner)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def lapse(self, project):
        digest = hashlib.sha1(os.path.realpath(project).encode()).hexdigest()[:16]
        path = os.path.join(self.s.env["XDG_STATE_HOME"], "code-factory", f"manager-{digest}.json")
        with open(path) as f:
            lock = json.load(f)
        lock["renewedEpoch"] -= 3600
        with open(path, "w") as f:
            json.dump(lock, f)

    def live_projects(self):
        done = self.s.run("scripts/lock.py", "status", check=True)
        return sorted(json.loads(line)["project"] for line in done.stdout.splitlines())


class UpgradePlanRuleTest(UpgradePlanCase):
    def test_stops_at_the_first_unattended_no_and_lists_nothing_after_it(self):
        first = self.migration("001-a.md")
        second = self.migration("002-b.md", "required: yes\nunattended: no\n\nAsk the owner.\n")
        self.migration("003-c.md", "required: no\nunattended: yes\n")
        done = self.plan()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(done.stdout.splitlines(), [f"{first} optional", f"stop {second}"])

    def test_unattended_no_after_the_first_five_lines_is_runnable(self):
        late = self.migration("001-a.md", "required: yes\n\n\n\n\nunattended: no\n")
        after = self.migration("002-b.md")
        done = self.plan()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(done.stdout.splitlines(), [f"{late} required", f"{after} optional"])

    def test_the_marker_is_found_in_the_first_five_lines_of_any_migration_kind(self):
        cases = [
            ("a marker inside a longer line", "001-a.md", "required: no\nnote unattended: no, ask\n"),
            ("a .md migration", "001-a.md", "required: no\nunattended: no\n"),
            ("a .sh migration", "001-a.sh", "#!/usr/bin/env bash\n# unattended: no\n"),
            ("a .py migration", "001-a.py", "#!/usr/bin/env python3\n# unattended: no\n"),
            ("a marker on line 5", "001-a.md", "a\nb\nc\nd\nunattended: no\n"),
            ("a lone CR inside the first five lines", "001-a.md", "a\rb\rc\rd\re\rf\runattended: no\n"),
            ("invalid UTF-8 before the marker", "001-a.md", b"\xff\xfe\nunattended: no\n"),
        ]
        for name, file, text in cases:
            with self.subTest(name):
                for old in os.listdir(self.migrations):
                    os.remove(os.path.join(self.migrations, old))
                path = self.migration(file, text)
                done = self.plan()
                self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                self.assertEqual(done.stdout.splitlines(), [f"stop {path}"])

    def test_a_migration_without_the_marker_in_its_first_five_lines_is_runnable(self):
        cases = [
            ("no unattended line", "required: no\n"),
            ("marker on line 6", "a\nb\nc\nd\ne\nunattended: no\n"),
            ("fewer than five lines", "unattended: yes\n"),
            ("the marker cut by a line break", "unattended:\nno\n"),
            ("invalid UTF-8 and no marker", b"\xff\xfe\nrequired: no\n"),
        ]
        for name, text in cases:
            with self.subTest(name):
                for old in os.listdir(self.migrations):
                    os.remove(os.path.join(self.migrations, old))
                path = self.migration("001-a.md", text)
                done = self.plan()
                self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                self.assertEqual(done.stdout.splitlines(), [f"{path} optional"])

    def test_output_is_only_migration_lines_and_exit_0_while_state_version_exits_1(self):
        first = self.migration("001-a.md", "required: yes\nunattended: yes\n")
        second = self.migration("002-b.md")
        behind = self.run_script("state-version.py", self.s.factory)
        self.assertEqual(behind.returncode, 1, behind.stdout + behind.stderr)
        self.assertIn("current 0 target 2", behind.stdout)
        done = self.plan()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(done.stdout.splitlines(), [f"{first} required", f"{second} optional"])

    def test_nothing_pending_prints_nothing(self):
        self.migration("001-a.md")
        repo_md = os.path.join(self.s.factory, "REPO.md")
        with open(repo_md) as f:
            text = f.read()
        with open(repo_md, "w") as f:
            f.write(text.replace("stateVersion: 0", "stateVersion: 1"))
        self.assertEqual(self.run_script("state-version.py", self.s.factory).returncode, 0)
        done = self.plan()
        self.assertEqual((done.returncode, done.stdout), (0, ""), done.stderr)

    def test_nothing_pending_does_not_consult_the_guard_or_its_callees(self):
        self.migration("001-a.md")
        self.acquire(BOB, os.path.join(self.s.factory, "projects", "other"))
        self.set_version(1)
        done = self.plan()
        self.assertEqual((done.returncode, done.stdout, done.stderr), (0, "", ""))
        self.stub("lock.py", "import sys\nsys.exit(1)\n")
        os.remove(os.path.join(self.scripts, "code-repo.py"))
        done = self.plan()
        self.assertEqual((done.returncode, done.stdout, done.stderr), (0, "", ""))

    def test_the_script_has_a_python3_shebang_and_no_sh_is_left_in_the_tree(self):
        path = os.path.join(self.scripts, "upgrade-plan.py")
        with open(path) as f:
            self.assertEqual(f.readline(), "#!/usr/bin/env python3\n")
        self.assertFalse(os.path.exists(os.path.join(PLUGIN_ROOT, "scripts", "upgrade-plan.sh")))
        pending = self.migration("001-a.md")
        done = self.plan()
        self.assertEqual((done.returncode, done.stdout.splitlines()), (0, [f"{pending} optional"]), done.stderr)


class UpgradePlanGuardTest(UpgradePlanCase):
    def setUp(self):
        super().setUp()
        self.pending = self.migration("001-a.md")
        self.other = os.path.join(self.s.factory, "projects", "other")

    def test_same_repo_lock_of_another_project_trips_the_guard(self):
        self.acquire(BOB, self.other, "milestone M1")
        self.s.run("scripts/lock.py", "phase", self.other, "building", env=BOB, check=True)
        done = self.plan()
        self.assertEqual(done.returncode, 4, done.stdout + done.stderr)
        self.assertEqual(done.stdout.splitlines(),
                         [f"held {os.path.realpath(self.other)} mode milestone M1 phase building"])
        self.assertNotIn(self.pending, done.stdout)

    def test_design_lane_lock_of_this_project_trips_the_guard(self):
        self.acquire(ALICE, self.s.project)
        done = self.s.run("scripts/lock.py", "acquire", "--lane", "design", self.s.project,
                          "design-ahead M2", env=BOB)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        done = self.plan()
        self.assertEqual(done.returncode, 4, done.stdout + done.stderr)
        self.assertEqual(done.stdout.splitlines(),
                         [f"held {os.path.realpath(self.s.project)} mode design-ahead M2 phase starting"])

    def test_own_lock_other_repo_lock_and_lapsed_lease_leave_the_guard_clear(self):
        elsewhere = os.path.join(self.s.root, "elsewhere")
        self.s.git("init", "-q", elsewhere)
        foreign = os.path.join(elsewhere, "project")
        self.acquire(ALICE, self.s.project)
        self.acquire(BOB, foreign)
        self.acquire(BOB, self.other)
        self.lapse(self.other)
        self.assertEqual(self.live_projects(),
                         sorted([os.path.realpath(self.s.project), os.path.realpath(foreign)]))
        done = self.plan()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(done.stdout.splitlines(), [f"{self.pending} optional"])


    def test_a_project_dir_given_through_a_symlink_is_compared_by_realpath(self):
        self.acquire(ALICE, self.s.project)
        link = os.path.join(self.s.root, "project-link")
        os.symlink(self.s.project, link)
        done = self.plan(self.s.factory, link)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(done.stdout.splitlines(), [f"{self.pending} optional"])

    def test_the_repo_is_compared_with_the_code_repo_output_and_holders_print_in_status_order(self):
        self.stub("code-repo.py", "print('/cf/code-repo-output')\n")
        locks = [
            {"repo": "/cf/code-repo-output", "project": "/p/one", "mode": "run", "phase": "a"},
            {"repo": self.s.code, "project": "/p/toplevel", "mode": "run", "phase": "b"},
            {"repo": "/cf/code-repo-output", "project": "/p/two", "mode": "m 2", "phase": "c d", "lane": "design"},
        ]
        self.stub_lock_status(*(json.dumps(lock) for lock in locks))
        done = self.plan()
        self.assertEqual(done.returncode, 4, done.stdout + done.stderr)
        self.assertEqual(done.stdout.splitlines(), ["held /p/one mode run phase a", "held /p/two mode m 2 phase c d"])


class UpgradePlanErrorTest(UpgradePlanCase):
    def test_errors_exit_2_with_a_message_and_list_no_migration(self):
        pending = self.migration("001-a.md")
        empty = os.path.join(self.s.root, "empty")
        os.mkdir(empty)
        cases = [
            ("one argument", (self.s.factory,)),
            ("three arguments", (self.s.factory, self.s.project, "extra")),
            ("no REPO.md", (empty, self.s.project)),
        ]
        for name, args in cases:
            with self.subTest(name):
                done = self.plan(*args)
                self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
                self.assertTrue(done.stderr.strip())
                self.assertNotIn(pending, done.stdout)

    def test_every_error_names_its_py_callee_after_the_own_prefix_and_keeps_the_callees_stderr(self):
        pending = self.migration("001-a.md")
        loud = "import sys\nprint('boom')\nprint('callee says no', file=sys.stderr)\nsys.exit(7)\n"
        missing = os.path.join(self.s.root, "missing")
        cases = [
            ("state-version fails", {"state-version.py": loud}, (self.s.factory, self.s.project),
             "upgrade-plan.py: state-version.py exited 7: boom", True),
            ("state-version missing", {"state-version.py": None}, (self.s.factory, self.s.project),
             "upgrade-plan.py: state-version.py exited 2: ", False),
            ("code-repo fails", {"code-repo.py": loud}, (self.s.factory, missing),
             f"upgrade-plan.py: cannot resolve the code repo of {missing}", True),
            ("code-repo missing", {"code-repo.py": None}, (self.s.factory, self.s.project),
             f"upgrade-plan.py: cannot resolve the code repo of {self.s.project}", False),
            ("lock status fails", {"lock.py": loud}, (self.s.factory, self.s.project),
             "upgrade-plan.py: lock.py status failed; the repo guard cannot be checked", True),
            ("lock missing", {"lock.py": None}, (self.s.factory, self.s.project),
             "upgrade-plan.py: lock.py status failed; the repo guard cannot be checked", False),
            ("a status line that is not JSON", {"lock.py": "print('not json')\n"}, (self.s.factory, self.s.project),
             "upgrade-plan.py: unreadable lock.py status line: not json", False),
            *[(f"a status line that is JSON but not an object: {line}", {"lock.py": f"print({line!r})\n"},
               (self.s.factory, self.s.project), f"upgrade-plan.py: unreadable lock.py status line: {line}", False)
              for line in ("[1]", "1", "null", '"text"')],
        ]
        for name, stubs, args, message, callee_stderr in cases:
            with self.subTest(name):
                for file, text in stubs.items():
                    original = os.path.join(self.scripts, file)
                    shutil.copy(original, original + ".orig")
                    if text is None:
                        os.remove(original)
                    else:
                        self.stub(file, text)
                try:
                    done = self.plan(*args)
                finally:
                    for file in stubs:
                        original = os.path.join(self.scripts, file)
                        os.replace(original + ".orig", original)
                self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
                self.assertEqual(done.stderr.splitlines()[-1], message)
                self.assertEqual("callee says no" in done.stderr, callee_stderr)
                self.assertNotIn(pending, done.stdout)

    def test_a_status_line_that_is_not_an_object_after_a_holder_still_exits_2_with_no_holder_printed_as_exit_4(self):
        self.migration("001-a.md")
        held = json.dumps({"repo": self.s.code, "project": "/p/x", "mode": "run", "phase": "a"})
        self.stub_lock_status(held, "[1]")
        done = self.plan()
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertEqual(done.stderr.splitlines()[-1], "upgrade-plan.py: unreadable lock.py status line: [1]")
        self.assertNotIn("Traceback", done.stderr)
        self.assertNotIn("001-a.md", done.stdout)

    def test_a_listed_migration_that_cannot_be_read_exits_2_naming_it_and_lists_no_migration(self):
        before = self.migration("000-a.md")
        directory = os.path.join(self.migrations, "001-d.md")
        os.mkdir(directory)
        self.migration("003-c.md")
        done = self.plan()
        self.assertEqual((done.returncode, done.stdout), (2, ""), done.stderr)
        self.assertIn(f"upgrade-plan.py: cannot read migration {os.path.realpath(directory)}: ", done.stderr)
        self.assertNotIn("Traceback", done.stderr)
        self.assertNotIn(before, done.stdout)

    def test_a_callee_that_is_a_shell_script_only_still_runs_through_script_cmd(self):
        pending = self.migration("001-a.md")
        os.remove(os.path.join(self.scripts, "code-repo.py"))
        with open(os.path.join(self.scripts, "code-repo.sh"), "w") as f:
            f.write("#!/usr/bin/env bash\necho /cf/shell-repo\n")
        self.stub_lock_status(json.dumps({"repo": "/cf/shell-repo", "project": "/p/x", "mode": "run", "phase": "a"}))
        done = self.plan()
        self.assertEqual((done.returncode, done.stdout.splitlines()), (4, ["held /p/x mode run phase a"]), done.stderr)
        self.assertNotIn(pending, done.stdout)


class UpgradePlanAllowTest(ScratchCase):
    def test_plain_allow_adds_rules_for_the_auto_upgrade_scripts(self):
        settings = os.path.join(self.s.code, ".claude", "settings.local.json")
        scripts = os.path.join(os.path.realpath(PLUGIN_ROOT), "scripts")
        rules = [f"Bash(python3 {scripts}/upgrade-plan.py *)", f"Bash(python3 {scripts}/state-version.py *)"]
        out = self.s.run("scripts/allow.py", self.s.code, check=True).stdout
        with open(settings) as f:
            allow = json.load(f)["permissions"]["allow"]
        for rule in rules:
            self.assertIn(rule, out)
            self.assertIn(rule, allow)


if __name__ == "__main__":
    unittest.main()

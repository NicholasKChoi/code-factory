import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase, slow_shim

ALICE = {"CLAUDE_CODE_SESSION_ID": "alice"}
BOB = {"CLAUDE_CODE_SESSION_ID": "bob"}
COPIED = ("upgrade-plan.sh", "state-version.py", "lock.sh", "code-repo.sh")
SAFE = "required: no\n\nDo it.\n"


class UpgradePlanCase(ScratchCase):
    """Runs a copy of upgrade-plan.sh beside its own migrations dir, so each test picks what is pending.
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
        repo_md = os.path.join(self.s.factory, "REPO.md")
        with open(repo_md) as f:
            text = f.read()
        with open(repo_md, "w") as f:
            f.write(re.sub(r"(?m)^stateVersion:.*$", "stateVersion: 0", text))

    def migration(self, name, text=SAFE):
        path = os.path.join(self.migrations, name)
        with open(path, "w") as f:
            f.write(text)
        return os.path.realpath(path)

    def run_script(self, name, *args):
        interpreter = sys.executable if name.endswith(".py") else "bash"
        return subprocess.run([interpreter, os.path.join(self.scripts, name), *args], cwd=self.s.code,
                              env=self.s.env, capture_output=True, text=True, timeout=TIMEOUT)

    def plan(self, *args):
        return self.run_script("upgrade-plan.sh", *(args or (self.s.factory, self.s.project)))

    def acquire(self, owner, project, mode="drive"):
        os.makedirs(project, exist_ok=True)
        done = self.s.run("scripts/lock.sh", "acquire", project, mode, env=owner)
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
        done = self.s.run("scripts/lock.sh", "status", check=True)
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

    def test_a_head_that_keeps_writing_after_the_marker_does_not_hide_the_stop(self):
        first = self.migration("001-a.md")
        second = self.migration("002-b.md", "required: yes\nunattended: no\n\nAsk the owner.\n")
        self.migration("003-c.md")
        self.s.env["PATH"] = slow_shim(os.path.join(self.s.root, "shim"), "head", "[[ $1 == -5 && $# -eq 2 ]]")
        done = self.plan()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(done.stdout.splitlines(), [f"{first} optional", f"stop {second}"])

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


class UpgradePlanGuardTest(UpgradePlanCase):
    def setUp(self):
        super().setUp()
        self.pending = self.migration("001-a.md")
        self.other = os.path.join(self.s.factory, "projects", "other")

    def test_same_repo_lock_of_another_project_trips_the_guard(self):
        self.acquire(BOB, self.other, "milestone M1")
        self.s.run("scripts/lock.sh", "phase", self.other, "building", env=BOB, check=True)
        done = self.plan()
        self.assertEqual(done.returncode, 4, done.stdout + done.stderr)
        self.assertEqual(done.stdout.splitlines(),
                         [f"held {os.path.realpath(self.other)} mode milestone M1 phase building"])
        self.assertNotIn(self.pending, done.stdout)

    def test_design_lane_lock_of_this_project_trips_the_guard(self):
        self.acquire(ALICE, self.s.project)
        done = self.s.run("scripts/lock.sh", "acquire", "--lane", "design", self.s.project,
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

    def test_a_failing_state_version_is_exit_2_naming_the_script_and_its_code(self):
        self.migration("001-a.md")
        with open(os.path.join(self.scripts, "state-version.py"), "w") as f:
            f.write("import sys\nprint('boom')\nsys.exit(7)\n")
        done = self.plan()
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertIn("state-version.py exited 7: boom", done.stderr)
        self.assertEqual(done.stdout, "")

    def test_failed_lock_status_is_an_error_not_a_clear_guard(self):
        pending = self.migration("001-a.md")
        self.assertEqual(self.plan().returncode, 0)
        with open(os.path.join(self.scripts, "lock.sh"), "w") as f:
            f.write("#!/usr/bin/env bash\necho 'lock.sh: broken' >&2\nexit 1\n")
        done = self.plan()
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertIn("lock.sh status", done.stderr)
        self.assertNotIn(pending, done.stdout)


class UpgradePlanAllowTest(ScratchCase):
    def test_plain_allow_adds_rules_for_the_auto_upgrade_scripts(self):
        settings = os.path.join(self.s.code, ".claude", "settings.local.json")
        scripts = os.path.join(os.path.realpath(PLUGIN_ROOT), "scripts")
        rules = [f"Bash(bash {scripts}/upgrade-plan.sh *)", f"Bash(python3 {scripts}/state-version.py *)"]
        out = self.s.run("scripts/allow.py", self.s.code, check=True).stdout
        with open(settings) as f:
            allow = json.load(f)["permissions"]["allow"]
        for rule in rules:
            self.assertIn(rule, out)
            self.assertIn(rule, allow)


if __name__ == "__main__":
    unittest.main()

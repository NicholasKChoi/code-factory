"""State-machine model of scripts/upgrade-plan (tests/acceptance/models/upgrade-plan.json).

The script reads migrations beside the scripts dir it runs from, and the archived tree the `sh` impl runs
holds only `scripts/`. So every run executes a copy of the script and its three callees beside a per-test
`migrations/` dir that the state builders fill, and both impls read the same migrations whatever the live
repo holds. A state is the state dir's REPO.md (or its absence), that migrations dir, and the live locks in
the per-user state dir; lock files are written as JSON directly, so a builder never runs either impl.
"""
import hashlib
import json
import os
import re
import shutil
import tempfile
import time
import unittest

from fixture import PLUGIN_ROOT
from modelcheck import ModelCase

SCRIPTS = os.path.join(PLUGIN_ROOT, "scripts")
CALLEES = ("state-version.py", "code-repo.py", "lock.py", "plugin.py")
STARTED = "2026-01-01T00:00:00+0000"
ELSEWHERE = "/cf-model/elsewhere"

FULL = {
    "001-a.md": "required: no\n\nDo it.\n",
    "002-b.md": "required: yes\nunattended: yes\n\nDo it.\n",
}
STOPPING = {
    **FULL,
    "003-c.md": "required: yes\nunattended: no\n\nAsk the owner.\n",
    "004-d.md": "required: no\n\nAfter the stop.\n",
}

# (project, repo, lane, mode, phase, live): the locks a state holds, as `world` reads them back.
OWN = ("test", "code", None, "run", "starting", True)
FOREIGN_REPO = ("foreign", "elsewhere", None, "run", "starting", True)
LAPSED = ("lapsed", "code", None, "run", "starting", False)
OTHER = ("other", "code", None, "milestone M1", "building", True)
LANE = ("test", "code", "design", "design-ahead M2", "starting", True)

# state id -> (stateVersion or None, migrations, locks, per-user state dir kind)
STATES = {
    "no-repo-md": (None, FULL, [], "dir"),
    "nothing-pending": (2, FULL, [OTHER], "dir"),
    "pending-full": (0, FULL, [OWN, FOREIGN_REPO, LAPSED], "dir"),
    "pending-stop": (0, STOPPING, [], "dir"),
    "guard-other-project": (0, FULL, [OTHER], "dir"),
    "guard-design-lane": (0, FULL, [OWN, LANE], "dir"),
    "lock-unusable": (0, FULL, [], "file"),
    "migration-unreadable": (0, {**FULL, "003-c.md": None}, [], "dir"),
    "status-line-not-object": (0, FULL, [], "stub"),
}
NOT_AN_OBJECT = "print('[1]')\n"


class UpgradePlanModel(ModelCase):
    MODEL = "upgrade-plan"

    def _run_transition(self, t, impl, path):
        self.plugin = tempfile.mkdtemp(prefix="cf-upgrade-plan-model-")
        self.addCleanup(shutil.rmtree, self.plugin, True)
        scripts = os.path.join(self.plugin, "scripts")
        os.makedirs(scripts)
        os.makedirs(os.path.join(self.plugin, "migrations"))
        old = os.path.dirname(path)
        for name in (os.path.basename(path), *CALLEES):
            shutil.copy(os.path.join(old, name), scripts)
        super()._run_transition(t, impl, os.path.join(scripts, os.path.basename(path)))

    @property
    def repo_md(self):
        return os.path.join(self.s.factory, "REPO.md")

    @property
    def per_user_state(self):
        return os.path.join(self.s.root, "state")

    @property
    def outside(self):
        return os.path.join(self.s.root, "outside")

    def project_dir(self, name):
        return os.path.realpath(os.path.join(self.s.factory, "projects", name))

    def build(self, name):
        version, migrations, locks, state_kind = STATES[name]
        migrations_dir = os.path.join(self.plugin, "migrations")
        for old in os.listdir(migrations_dir):
            old_path = os.path.join(migrations_dir, old)
            if os.path.isdir(old_path):
                os.rmdir(old_path)
            else:
                os.remove(old_path)
        for file, text in migrations.items():
            if text is None:
                os.mkdir(os.path.join(migrations_dir, file))
                continue
            with open(os.path.join(migrations_dir, file), "w") as f:
                f.write(text)
        if version is None:
            os.remove(self.repo_md)
        else:
            with open(self.repo_md) as f:
                text = f.read()
            with open(self.repo_md, "w") as f:
                f.write(re.sub(r"(?m)^stateVersion:.*$", f"stateVersion: {version}", text))
        os.mkdir(self.outside)
        if state_kind == "file":
            shutil.rmtree(self.per_user_state)
            with open(self.per_user_state, "w") as f:
                f.write("not a directory\n")
            return
        os.makedirs(os.path.join(self.per_user_state, "code-factory"), exist_ok=True)
        if state_kind == "stub":
            with open(os.path.join(self.plugin, "scripts", "lock.py"), "w") as f:
                f.write(NOT_AN_OBJECT)
        for lock in locks:
            self.write_lock(*lock)

    def write_lock(self, project, repo, lane, mode, phase, live):
        real = self.project_dir(project)
        key = hashlib.sha1(real.encode()).hexdigest()[:16] + ("-" + lane if lane else "")
        epoch = int(time.time()) - (0 if live else 3600)
        lock = dict(project=real, slug=project, repo=self.s.code if repo == "code" else ELSEWHERE,
                    owner="owner-" + project, kind="interactive", session="session-" + project, mode=mode,
                    phase=phase, started=STARTED, updated=STARTED, renewedEpoch=epoch, updatedEpoch=epoch)
        if lane:
            lock["lane"] = lane
        with open(os.path.join(self.per_user_state, "code-factory", f"manager-{key}.json"), "w") as f:
            json.dump(lock, f)

    def world(self):
        version = None
        if os.path.exists(self.repo_md):
            with open(self.repo_md) as f:
                version = int(re.search(r"(?m)^stateVersion:\s*(\d+)", f.read()).group(1))
        migrations = {}
        migrations_dir = os.path.join(self.plugin, "migrations")
        for file in sorted(os.listdir(migrations_dir)):
            path = os.path.join(migrations_dir, file)
            if os.path.isdir(path):
                migrations[file] = None
                continue
            with open(path) as f:
                migrations[file] = f.read()
        if os.path.isfile(self.per_user_state):
            return version, migrations, [], "file"
        locks = []
        lock_dir = os.path.join(self.per_user_state, "code-factory")
        for file in sorted(os.listdir(lock_dir)):
            if not file.startswith("manager-") or not file.endswith(".json"):
                continue
            with open(os.path.join(lock_dir, file)) as f:
                lock = json.load(f)
            locks.append((lock["slug"], "code" if lock["repo"] == self.s.code else "elsewhere", lock.get("lane"),
                          lock["mode"], lock["phase"], time.time() - lock["renewedEpoch"] < 60))
        with open(os.path.join(self.plugin, "scripts", "lock.py")) as f:
            stubbed = f.read() == NOT_AN_OBJECT
        return version, migrations, locks, "stub" if stubbed else "dir"

    def holds(self, name):
        version, migrations, locks, state_kind = STATES[name]
        if not os.path.isdir(self.outside):
            return False
        got_version, got_migrations, got_locks, got_kind = self.world()
        return ((got_version, got_migrations, sorted(got_locks, key=repr), got_kind)
                == (version, migrations, sorted(locks, key=repr), state_kind))

    def state_no_repo_md(self):
        self.build("no-repo-md")

    def state_nothing_pending(self):
        self.build("nothing-pending")

    def state_pending_full(self):
        self.build("pending-full")

    def state_pending_stop(self):
        self.build("pending-stop")

    def state_guard_other_project(self):
        self.build("guard-other-project")

    def state_guard_design_lane(self):
        self.build("guard-design-lane")

    def state_lock_unusable(self):
        self.build("lock-unusable")

    def state_migration_unreadable(self):
        self.build("migration-unreadable")

    def state_status_line_not_object(self):
        self.build("status-line-not-object")

    def is_migration_unreadable(self):
        return self.holds("migration-unreadable")

    def is_status_line_not_object(self):
        return self.holds("status-line-not-object")

    def is_no_repo_md(self):
        return self.holds("no-repo-md")

    def is_nothing_pending(self):
        return self.holds("nothing-pending")

    def is_pending_full(self):
        return self.holds("pending-full")

    def is_pending_stop(self):
        return self.holds("pending-stop")

    def is_guard_other_project(self):
        return self.holds("guard-other-project")

    def is_guard_design_lane(self):
        return self.holds("guard-design-lane")

    def is_lock_unusable(self):
        return self.holds("lock-unusable")

    def input_plan(self):
        return [self.s.factory, self.s.project], {}

    def input_one_argument(self):
        return [self.s.factory], {}

    def input_outside_project(self):
        return [self.s.factory, self.outside], {"env": {"GIT_CEILING_DIRECTORIES": self.s.root}}


class ModelOriginTest(unittest.TestCase):
    def test_the_live_upgrade_plan_sh_is_gone_and_the_py_exists(self):
        self.assertFalse(os.path.exists(os.path.join(SCRIPTS, "upgrade-plan.sh")))
        self.assertTrue(os.path.isfile(os.path.join(SCRIPTS, "upgrade-plan.py")))


if __name__ == "__main__":
    unittest.main()

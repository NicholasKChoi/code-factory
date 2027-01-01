"""State-machine model of scripts/migration-check (tests/acceptance/models/migration-check.json).

The script reads `<its dir>/../migrations` and `<its dir>/../templates/REPO.md`, and the archived tree the
`sh` impl runs holds only `scripts/`. So every run executes a copy of the script beside a per-test plugin
tree that the state builders fill, and both impls read the same tree whatever the live repo holds. A state
is the migration names and the template's content (or absence).
"""
import os
import shutil
import tempfile
import unittest

from fixture import PLUGIN_ROOT
from modelcheck import ModelCase

THREE = ["020-a.py", "021-b.py", "022-c.py"]
STATES = {
    "consistent": (["020-a.py", "021-b.md", "022-c.py"], "stateVersion: 22\n"),
    "duplicate": (["020-a.py", "021-x.py", "021-y.md"], "stateVersion: 21\n"),
    "gap": (["020-a.py", "021-b.py", "023-d.py"], "stateVersion: 23\n"),
    "not_from_020": (["021-b.py", "022-c.py"], "stateVersion: 22\n"),
    "zero": (["000-z.py", "020-a.py"], "stateVersion: 20\n"),
    "version_ahead": (THREE, "stateVersion: 23\n"),
    "version_behind": (THREE, "stateVersion: 21\n"),
    "no_template": (THREE, None),
    "no_version_line": (THREE, "host: x\n"),
}


class MigrationCheckModel(ModelCase):
    MODEL = "migration-check"
    with_state = False

    def _run_transition(self, t, impl, path):
        self.plugin = tempfile.mkdtemp(prefix="cf-migration-check-model-")
        self.addCleanup(shutil.rmtree, self.plugin, True)
        scripts = os.path.join(self.plugin, "scripts")
        os.makedirs(scripts)
        os.makedirs(os.path.join(self.plugin, "migrations"))
        os.makedirs(os.path.join(self.plugin, "templates"))
        copy = os.path.join(scripts, os.path.basename(path))
        shutil.copy(path, copy)
        super()._run_transition(t, impl, copy)

    def build(self, key):
        names, template = STATES[key]
        for name in names:
            with open(os.path.join(self.plugin, "migrations", name), "w") as f:
                f.write("x\n")
        if template is not None:
            with open(os.path.join(self.plugin, "templates", "REPO.md"), "w") as f:
                f.write(template)

    def holds(self, key):
        names, template = STATES[key]
        if sorted(os.listdir(os.path.join(self.plugin, "migrations"))) != sorted(names):
            return False
        path = os.path.join(self.plugin, "templates", "REPO.md")
        if template is None or not os.path.exists(path):
            return template is None and not os.path.exists(path)
        with open(path) as f:
            return f.read() == template

    def state_consistent(self):
        self.build("consistent")

    def state_duplicate(self):
        self.build("duplicate")

    def state_gap(self):
        self.build("gap")

    def state_not_from_020(self):
        self.build("not_from_020")

    def state_zero(self):
        self.build("zero")

    def state_version_ahead(self):
        self.build("version_ahead")

    def state_version_behind(self):
        self.build("version_behind")

    def state_no_template(self):
        self.build("no_template")

    def state_no_version_line(self):
        self.build("no_version_line")

    def is_consistent(self):
        return self.holds("consistent")

    def is_duplicate(self):
        return self.holds("duplicate")

    def is_gap(self):
        return self.holds("gap")

    def is_not_from_020(self):
        return self.holds("not_from_020")

    def is_zero(self):
        return self.holds("zero")

    def is_version_ahead(self):
        return self.holds("version_ahead")

    def is_version_behind(self):
        return self.holds("version_behind")

    def is_no_template(self):
        return self.holds("no_template")

    def is_no_version_line(self):
        return self.holds("no_version_line")

    def input_no_arguments(self):
        return [], {}


class ModelOriginTest(unittest.TestCase):
    def test_the_live_sh_is_gone_and_the_py_exists(self):
        self.assertFalse(os.path.exists(os.path.join(PLUGIN_ROOT, "scripts", "migration-check.sh")))
        self.assertTrue(os.path.isfile(os.path.join(PLUGIN_ROOT, "scripts", "migration-check.py")))


if __name__ == "__main__":
    unittest.main()

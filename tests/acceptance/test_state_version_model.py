"""State-machine model of scripts/state-version (tests/acceptance/models/state-version.json).

The script reads `<its dir>/../migrations`, and the archived tree the `sh` impl runs holds only `scripts/`.
So every run executes a copy of the script beside a per-test `migrations/` dir that the state builders fill,
and both impls read the same three migrations whatever the live repo holds. A state is the state dir's
REPO.md (or its absence) plus that dir.
"""
import os
import shutil
import tempfile
import unittest

from fixture import PLUGIN_ROOT
from modelcheck import ModelCase

MIGRATIONS = {
    "001-first.md": "Add a thing.\n",
    "002-second.md": "required: yes\n\nDo it.\n",
    "003-third.sh": "#!/usr/bin/env bash\n",
}
VERSIONS = {"current": 3, "ahead": 9, "behind": 1}


class StateVersionModel(ModelCase):
    MODEL = "state-version"

    def _run_transition(self, t, impl, path):
        self.plugin = tempfile.mkdtemp(prefix="cf-state-version-model-")
        self.addCleanup(shutil.rmtree, self.plugin, True)
        scripts = os.path.join(self.plugin, "scripts")
        os.makedirs(scripts)
        os.makedirs(os.path.join(self.plugin, "migrations"))
        copy = os.path.join(scripts, os.path.basename(path))
        shutil.copy(path, copy)
        super()._run_transition(t, impl, copy)

    @property
    def repo_md(self):
        return os.path.join(self.state_dir, "REPO.md")

    @property
    def state_dir(self):
        return os.path.join(self.plugin, "state")

    def build(self, version):
        for name, text in MIGRATIONS.items():
            with open(os.path.join(self.plugin, "migrations", name), "w") as f:
                f.write(text)
        os.makedirs(self.state_dir)
        if version is not None:
            with open(self.repo_md, "w") as f:
                f.write(f"---\nstateVersion: {version}\n---\n")

    def holds(self, version):
        files = {}
        for name in sorted(os.listdir(os.path.join(self.plugin, "migrations"))):
            with open(os.path.join(self.plugin, "migrations", name)) as f:
                files[name] = f.read()
        if files != MIGRATIONS:
            return False
        if version is None or not os.path.exists(self.repo_md):
            return version is None and not os.path.exists(self.repo_md)
        with open(self.repo_md) as f:
            return f.read() == f"---\nstateVersion: {version}\n---\n"

    def state_no_repo_md(self):
        self.build(None)

    def state_current(self):
        self.build(VERSIONS["current"])

    def state_ahead(self):
        self.build(VERSIONS["ahead"])

    def state_behind(self):
        self.build(VERSIONS["behind"])

    def is_no_repo_md(self):
        return self.holds(None)

    def is_current(self):
        return self.holds(VERSIONS["current"])

    def is_ahead(self):
        return self.holds(VERSIONS["ahead"])

    def is_behind(self):
        return self.holds(VERSIONS["behind"])

    def input_state_dir(self):
        return [self.state_dir], {}


class ModelOriginTest(unittest.TestCase):
    def test_the_live_state_version_sh_is_gone(self):
        self.assertFalse(os.path.exists(os.path.join(PLUGIN_ROOT, "scripts", "state-version.sh")))


if __name__ == "__main__":
    unittest.main()

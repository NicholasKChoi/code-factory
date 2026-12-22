"""State-machine model of scripts/code-repo (tests/acceptance/models/code-repo.json).

A state is the `code-factory.repo` value in the scratch code repo's git config (absent, empty, a path, or
a path with surrounding spaces). Every state also holds a linked worktree at `<root>/linked` and a
directory `<root>/outside` in no git repo, which the inputs name. A run changes nothing.
"""
import os
import subprocess
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT
from modelcheck import ModelCase

SCRIPTS = os.path.join(PLUGIN_ROOT, "scripts")
VALUES = {"config-empty": "", "config-set": "/cf-model/elsewhere", "config-spaced": "  /cf-model/spaced  "}


class CodeRepoModel(ModelCase):
    MODEL = "code-repo"
    with_state = False

    @property
    def linked(self):
        return os.path.join(self.s.root, "linked")

    @property
    def outside(self):
        return os.path.join(self.s.root, "outside")

    def build(self, value):
        self.s.git("worktree", "add", "-q", "-b", "side", self.linked)
        os.mkdir(self.outside)
        if value is not None:
            self.s.git("config", "code-factory.repo", value)

    def holds(self, value):
        done = subprocess.run(["git", "-C", self.s.code, "config", "--get-all", "code-factory.repo"],
                              capture_output=True, text=True, timeout=TIMEOUT, env=self.s.env)
        stored = None if done.returncode == 1 else done.stdout
        return (os.path.isfile(os.path.join(self.linked, ".git")) and os.path.isdir(self.outside)
                and not os.path.exists(os.path.join(self.outside, "missing"))
                and stored == (None if value is None else value + "\n"))

    def state_no_config(self):
        self.build(None)

    def state_config_empty(self):
        self.build(VALUES["config-empty"])

    def state_config_set(self):
        self.build(VALUES["config-set"])

    def state_config_spaced(self):
        self.build(VALUES["config-spaced"])

    def is_no_config(self):
        return self.holds(None)

    def is_config_empty(self):
        return self.holds(VALUES["config-empty"])

    def is_config_set(self):
        return self.holds(VALUES["config-set"])

    def is_config_spaced(self):
        return self.holds(VALUES["config-spaced"])

    def input_no_path(self):
        return [], {}

    def input_worktree_path(self):
        return [self.linked], {}

    def input_outside_path(self):
        return [self.outside], {"env": {"GIT_CEILING_DIRECTORIES": self.s.root}}

    def input_missing_path(self):
        return [os.path.join(self.outside, "missing")], {"env": {"GIT_CEILING_DIRECTORIES": self.s.root}}


class ModelOriginTest(unittest.TestCase):
    def test_the_live_sh_is_gone_and_the_py_exists(self):
        self.assertFalse(os.path.exists(os.path.join(SCRIPTS, "code-repo.sh")))
        self.assertTrue(os.path.isfile(os.path.join(SCRIPTS, "code-repo.py")))


if __name__ == "__main__":
    unittest.main()

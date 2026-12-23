"""State-machine model of scripts/locate (tests/acceptance/models/locate.json).

A state is the scratch code repo's `.claude/code-factory.json` (absent, or one of several contents) plus
which of the default state dir (`<code>/.claude/code-factory`, a clone recording `code-factory.repo`) and
the legacy sibling (`<root>/code-factory`, a git repo or a plain directory) exist. An input names the
environment and the directory the script runs in; a run changes nothing. `<root>/outside` is a
directory in no git repo, created by the inputs that run there.
"""
import os
import unittest

from fixture import PLUGIN_ROOT
from modelcheck import ModelCase

SCRIPTS = os.path.join(PLUGIN_ROOT, "scripts")
ENV_DIR = "/cf-model/env"
CONFIGS = {
    "config-relative": '{"stateDir": "custom/state"}',
    "config-absolute": '{"stateDir": "/cf-model/abs"}',
    "config-empty": '{"stateDir": ""}',
    "config-missing-key": "{}",
    "config-invalid": "not json",
    "config-list": "[1]",
    "config-number": '{"stateDir": 5}',
    "config-null": '{"stateDir": null}',
}
LAYOUTS = {
    "bare": (None, "none", "none"),
    "default-git": (None, "clone", "none"),
    "legacy-only": (None, "none", "git"),
    "legacy-and-default": (None, "clone", "git"),
    "legacy-not-git": (None, "none", "plain"),
    "config-relative": (CONFIGS["config-relative"], "clone", "none"),
    "config-absolute": (CONFIGS["config-absolute"], "clone", "none"),
    "config-empty": (CONFIGS["config-empty"], "none", "git"),
    "config-missing-key": (CONFIGS["config-missing-key"], "clone", "none"),
    "config-invalid": (CONFIGS["config-invalid"], "clone", "none"),
    "config-list": (CONFIGS["config-list"], "clone", "none"),
    "config-number": (CONFIGS["config-number"], "clone", "none"),
    "config-null": (CONFIGS["config-null"], "clone", "none"),
}


class LocateModel(ModelCase):
    MODEL = "locate"
    with_state = False

    def _fresh_scratch(self):
        super()._fresh_scratch()
        self.cwd = None
        run = self.s.run
        self.s.run = lambda path, *args, **kw: run(path, *args, **{**kw, "cwd": self.cwd})

    @property
    def config(self):
        return os.path.join(self.s.code, ".claude", "code-factory.json")

    @property
    def default_dir(self):
        return os.path.join(self.s.code, ".claude", "code-factory")

    @property
    def legacy_dir(self):
        return os.path.join(self.s.root, "code-factory")

    @property
    def outside(self):
        return os.path.join(self.s.root, "outside")

    def build(self, name):
        config, default, legacy = LAYOUTS[name]
        if config is not None:
            os.makedirs(os.path.dirname(self.config), exist_ok=True)
            with open(self.config, "w") as f:
                f.write(config)
        if default == "clone":
            os.makedirs(self.default_dir)
            self.s.git("init", "-q", self.default_dir)
            self.s.git("config", "code-factory.repo", self.s.code, cwd=self.default_dir)
        if legacy == "git":
            os.makedirs(self.legacy_dir)
            self.s.git("init", "-q", self.legacy_dir)
        elif legacy == "plain":
            os.makedirs(self.legacy_dir)

    def holds(self, name):
        config, default, legacy = LAYOUTS[name]
        stored = None
        if os.path.exists(self.config):
            with open(self.config) as f:
                stored = f.read()
        return (stored == config
                and os.path.isdir(os.path.join(self.default_dir, ".git")) == (default == "clone")
                and (not os.path.exists(self.default_dir) or default == "clone")
                and os.path.isdir(os.path.join(self.legacy_dir, ".git")) == (legacy == "git")
                and os.path.isdir(self.legacy_dir) == (legacy != "none"))

    def state_bare(self): self.build("bare")
    def state_default_git(self): self.build("default-git")
    def state_legacy_only(self): self.build("legacy-only")
    def state_legacy_and_default(self): self.build("legacy-and-default")
    def state_legacy_not_git(self): self.build("legacy-not-git")
    def state_config_relative(self): self.build("config-relative")
    def state_config_absolute(self): self.build("config-absolute")
    def state_config_empty(self): self.build("config-empty")
    def state_config_missing_key(self): self.build("config-missing-key")
    def state_config_invalid(self): self.build("config-invalid")
    def state_config_list(self): self.build("config-list")
    def state_config_number(self): self.build("config-number")
    def state_config_null(self): self.build("config-null")

    def is_bare(self): return self.holds("bare")
    def is_default_git(self): return self.holds("default-git")
    def is_legacy_only(self): return self.holds("legacy-only")
    def is_legacy_and_default(self): return self.holds("legacy-and-default")
    def is_legacy_not_git(self): return self.holds("legacy-not-git")
    def is_config_relative(self): return self.holds("config-relative")
    def is_config_absolute(self): return self.holds("config-absolute")
    def is_config_empty(self): return self.holds("config-empty")
    def is_config_missing_key(self): return self.holds("config-missing-key")
    def is_config_invalid(self): return self.holds("config-invalid")
    def is_config_list(self): return self.holds("config-list")
    def is_config_number(self): return self.holds("config-number")
    def is_config_null(self): return self.holds("config-null")

    def away(self, env):
        os.mkdir(self.outside)
        self.cwd = self.outside
        return [], {"env": {"GIT_CEILING_DIRECTORIES": self.s.root, **env}}

    def input_from_repo(self): return [], {}
    def input_from_repo_env(self): return [], {"env": {"CODE_FACTORY_DIR": ENV_DIR}}
    def input_from_repo_env_empty(self): return [], {"env": {"CODE_FACTORY_DIR": ""}}
    def input_from_state_dir(self):
        self.cwd = self.default_dir
        return [], {}
    def input_outside_repo(self): return self.away({})
    def input_outside_repo_env(self): return self.away({"CODE_FACTORY_DIR": ENV_DIR})


class ModelOriginTest(unittest.TestCase):
    def test_the_live_sh_is_gone_and_the_py_exists(self):
        self.assertFalse(os.path.exists(os.path.join(SCRIPTS, "locate.sh")))
        self.assertTrue(os.path.isfile(os.path.join(SCRIPTS, "locate.py")))


if __name__ == "__main__":
    unittest.main()

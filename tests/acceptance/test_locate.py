import json
import os
import unittest

from fixture import ScratchCase


class LocateTest(ScratchCase):
    with_state = False

    def locate(self, cwd=None, env=None):
        done = self.s.run("scripts/locate.sh", cwd=cwd, env=env, check=True)
        return done.stdout.strip()

    @property
    def default_dir(self):
        return os.path.join(self.s.code, ".claude", "code-factory")

    @property
    def legacy_dir(self):
        return os.path.join(self.s.root, "code-factory")

    def make_git_dir(self, path):
        os.makedirs(path)
        self.s.git("init", "-q", path)

    def write_config(self, state_dir):
        os.makedirs(os.path.join(self.s.code, ".claude"), exist_ok=True)
        with open(os.path.join(self.s.code, ".claude", "code-factory.json"), "w") as f:
            json.dump({"stateDir": state_dir}, f)

    def test_env_var_wins_over_config_and_default(self):
        self.write_config("from-config")
        self.make_git_dir(self.default_dir)
        self.assertEqual(self.locate(env={"CODE_FACTORY_DIR": "/elsewhere"}), "/elsewhere")

    def test_relative_state_dir_resolves_under_code(self):
        self.write_config("custom/state")
        self.assertEqual(self.locate(), os.path.join(self.s.code, "custom/state"))

    def test_default_when_nothing_is_set(self):
        self.assertEqual(self.locate(), self.default_dir)

    def test_legacy_dir_used_only_when_default_has_no_git(self):
        self.make_git_dir(self.legacy_dir)
        self.assertEqual(self.locate(), self.legacy_dir)

    def test_legacy_dir_ignored_when_default_has_git(self):
        self.make_git_dir(self.legacy_dir)
        self.make_git_dir(self.default_dir)
        self.assertEqual(self.locate(), self.default_dir)


class LocateInsideStateTest(ScratchCase):
    def test_inside_state_dir_matches_repo_root(self):
        expected = os.path.join(self.s.code, ".claude", "code-factory")
        self.assertEqual(self.s.run("scripts/locate.sh", check=True).stdout.strip(), expected)
        inside = self.s.run("scripts/locate.sh", cwd=self.s.project, check=True)
        self.assertEqual(inside.stdout.strip(), expected)


if __name__ == "__main__":
    unittest.main()

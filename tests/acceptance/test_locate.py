import json
import os
import shutil
import sys
import unittest

from fixture import PLUGIN_ROOT, ScratchCase

sys.path.insert(0, os.path.join(PLUGIN_ROOT, "scripts"))
import plugin  # noqa: E402


class LocateTest(ScratchCase):
    with_state = False

    def locate(self, cwd=None, env=None):
        done = self.s.run("scripts/locate.py", cwd=cwd, env=env, check=True)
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

    def test_empty_env_var_is_ignored(self):
        self.write_config("from-config")
        self.assertEqual(self.locate(env={"CODE_FACTORY_DIR": ""}), os.path.join(self.s.code, "from-config"))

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


class LocateStubbedCodeRepoTest(ScratchCase):
    with_state = False

    def plugin_copy(self, code_repo_body):
        scripts = os.path.join(self.s.root, "plugin", "scripts")
        os.makedirs(scripts)
        for name in ("locate.py", "plugin.py"):
            shutil.copy(os.path.join(PLUGIN_ROOT, "scripts", name), scripts)
        with open(os.path.join(scripts, "code-repo.py"), "w") as f:
            f.write(code_repo_body)
        return os.path.join(scripts, "locate.py")

    def test_runs_the_code_repo_py_it_finds_beside_it(self):
        locate = self.plugin_copy("print('/stub/repo')\n")
        done = self.s.run(locate, check=True)
        self.assertEqual(done.stdout, "/stub/repo/.claude/code-factory\n")

    def test_a_failing_code_repo_is_not_turned_into_success(self):
        locate = self.plugin_copy("import sys\nsys.stderr.write('no repo here\\n')\nsys.exit(7)\n")
        done = self.s.run(locate, env={"CODE_FACTORY_DIR": "/elsewhere"})
        self.assertEqual((done.returncode, done.stdout, done.stderr), (7, "", "no repo here\n"))


class LocateScriptTest(unittest.TestCase):
    def test_script_cmd_names_the_py_and_its_docstring_names_no_sh(self):
        self.assertEqual(plugin.script_cmd("locate")[1], os.path.join(PLUGIN_ROOT, "scripts", "locate.py"))
        with open(os.path.join(PLUGIN_ROOT, "scripts", "locate.py")) as f:
            self.assertNotIn("locate.sh", f.read())


class LocateInsideStateTest(ScratchCase):
    def test_inside_state_dir_matches_repo_root(self):
        expected = os.path.join(self.s.code, ".claude", "code-factory")
        self.assertEqual(self.s.run("scripts/locate.py", check=True).stdout.strip(), expected)
        inside = self.s.run("scripts/locate.py", cwd=self.s.project, check=True)
        self.assertEqual(inside.stdout.strip(), expected)


if __name__ == "__main__":
    unittest.main()

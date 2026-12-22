"""The next and design-ahead wrappers are gone: the plugin resolves both to their `.py`, and `allow`
writes only the `.py` rule for them."""
import importlib.util
import os

from fixture import PLUGIN_ROOT, ScratchCase

NAMES = ("next", "design-ahead")
ALL_FLAGS = ("--with-run", "--with-prs", "--with-merge")


class RetiredWrappersTest(ScratchCase):
    with_state = False

    def scripts(self, name):
        return os.path.join(PLUGIN_ROOT, "scripts", name)

    def test_neither_wrapper_file_exists_and_each_py_does(self):
        for name in NAMES:
            with self.subTest(name):
                self.assertFalse(os.path.exists(self.scripts(name + ".sh")))
                self.assertTrue(os.path.isfile(self.scripts(name + ".py")))

    def test_script_cmd_runs_the_py_of_each(self):
        spec = importlib.util.spec_from_file_location("plugin_live", self.scripts("plugin.py"))
        plugin = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(plugin)
        for name in NAMES:
            with self.subTest(name):
                self.assertEqual(plugin.script_cmd(name, "x")[1:], [self.scripts(name + ".py"), "x"])

    def test_allow_lists_the_py_rule_of_each_and_no_sh_rule(self):
        out = self.s.run("scripts/allow.py", "--print", *ALL_FLAGS, self.s.code, check=True).stdout
        rules = [line.strip() for line in out.splitlines() if line.strip().startswith("Bash(")]
        for name in NAMES:
            with self.subTest(name):
                self.assertIn(f"Bash(python3 {self.scripts(name + '.py')} *)", rules)
                self.assertEqual([r for r in rules if f"/{name}.sh" in r], [])

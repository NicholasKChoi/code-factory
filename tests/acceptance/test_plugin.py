"""scripts/plugin.py: script_cmd's choice of `.py` or `.sh`, made at each call, and the `exec` command form.

Each case runs a copy of plugin.py in a temp scripts dir, so the files beside it are the case's own.
"""
import importlib.util
import os
import shutil
import subprocess
import sys
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase

SH_STUB = 'echo "sh $$ $*"\nexit 5\n'
PY_STUB = 'import os, sys\nprint("py", os.getpid(), *sys.argv[1:])\nsys.exit(6)\n'


def load(path):
    spec = importlib.util.spec_from_file_location("plugin_copy", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class PluginCase(ScratchCase):
    with_state = False

    def setUp(self):
        super().setUp()
        self.scripts = self.scripts_dir(self.s.root)

    @staticmethod
    def scripts_dir(parent):
        scripts = os.path.join(parent, "plugin", "scripts")
        os.makedirs(scripts)
        shutil.copy(os.path.join(PLUGIN_ROOT, "scripts", "plugin.py"), scripts)
        return scripts

    def put(self, name, text="", scripts=None):
        path = os.path.join(scripts or self.scripts, name)
        with open(path, "w") as f:
            f.write(text)
        return path


class ScriptCmdTest(PluginCase):
    def test_each_file_set_resolves_to_its_argv(self):
        # name, files to create ("dir:" a directory, "link:" a symlink to a file elsewhere), expected
        # (interpreter, file) or None for FileNotFoundError
        rows = [
            ("x", ["x.sh"], ("bash", "x.sh")),
            ("x", ["x.py"], (sys.executable, "x.py")),
            ("x", ["x.py", "x.sh"], (sys.executable, "x.py")),
            ("x", ["link:x.py", "x.sh"], (sys.executable, "x.py")),
            ("x", ["dir:x.py", "x.sh"], ("bash", "x.sh")),
            ("x", ["dir:x.sh"], None),
            ("x", ["y.py", "y.sh"], None),
            ("run", ["run-command.py", "run.sh"], (sys.executable, "run-command.py")),
            ("run", ["run.py", "run.sh"], ("bash", "run.sh")),
            ("run", ["run.sh"], ("bash", "run.sh")),
        ]
        target = self.put("target", "", scripts=self.s.root)
        for i, (name, files, want) in enumerate(rows):
            with self.subTest(name=name, files=files):
                scripts = self.scripts_dir(os.path.join(self.s.root, str(i)))
                for f in files:
                    kind, _, base = f.rpartition(":")
                    path = os.path.join(scripts, base)
                    if kind == "dir":
                        os.mkdir(path)
                    elif kind == "link":
                        os.symlink(target, path)
                    else:
                        self.put(base, scripts=scripts)
                plugin = load(os.path.join(scripts, "plugin.py"))
                if want is None:
                    with self.assertRaises(FileNotFoundError) as cm:
                        plugin.script_cmd(name, "a")
                    self.assertEqual(str(cm.exception), name)
                else:
                    self.assertEqual(plugin.script_cmd(name, "a", "b c"),
                                     [want[0], os.path.join(scripts, want[1]), "a", "b c"])

    def test_the_answer_follows_the_files_at_each_call(self):
        plugin = load(os.path.join(self.scripts, "plugin.py"))
        with self.assertRaises(FileNotFoundError):
            plugin.script_cmd("x")
        sh = self.put("x.sh")
        self.assertEqual(plugin.script_cmd("x"), ["bash", sh])
        py = self.put("x.py")
        self.assertEqual(plugin.script_cmd("x"), [sys.executable, py])
        os.remove(py)
        self.assertEqual(plugin.script_cmd("x"), ["bash", sh])
        os.remove(sh)
        with self.assertRaises(FileNotFoundError):
            plugin.script_cmd("x")

    def test_a_symlinked_plugin_root_keeps_the_symlink_path(self):
        self.put("x.sh")
        real = os.path.dirname(self.scripts)
        link = os.path.join(self.s.root, "linked")
        os.symlink(real, link)
        plugin = load(os.path.join(link, "scripts", "plugin.py"))
        got = plugin.script_cmd("x")[1]
        self.assertEqual(got, os.path.join(link, "scripts", "x.sh"))


class ExecTest(PluginCase):
    def exec(self, *args):
        p = subprocess.Popen([sys.executable, os.path.join(self.scripts, "plugin.py"), *args],
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        out, err = p.communicate(timeout=TIMEOUT)
        return p.pid, p.returncode, out, err

    def test_exec_runs_the_file_present_at_each_run_in_place_of_itself(self):
        self.put("stubx.sh", SH_STUB)
        pid, code, out, err = self.exec("exec", "stubx", "a b", "c")
        self.assertEqual((code, out, err), (5, "sh %d a b c\n" % pid, ""))
        py = self.put("stubx.py", PY_STUB)
        pid, code, out, err = self.exec("exec", "stubx", "a b", "c")
        self.assertEqual((code, out, err), (6, "py %d a b c\n" % pid, ""))
        os.remove(py)
        os.remove(os.path.join(self.scripts, "stubx.sh"))
        _, code, out, err = self.exec("exec", "stubx")
        self.assertEqual((code, out), (127, ""))
        self.assertEqual(len(err.splitlines()), 1, err)
        self.assertIn("stubx", err)

    def test_a_bad_call_exits_2_with_usage(self):
        self.put("stubx.sh", SH_STUB)
        for args in ([], ["exec"], ["exec", ""], ["run", "stubx"]):
            with self.subTest(args=args):
                _, code, out, err = self.exec(*args)
                self.assertEqual((code, out), (2, ""))
                self.assertTrue(err.startswith("usage: "), err)


if __name__ == "__main__":
    unittest.main()

"""Migration 001 resolves each script call at run time, in a fake plugin copy whose callees are stubs."""
import os
import shutil
import subprocess
import tempfile
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT

MIGRATION = "001-state-clone.sh"
CALLEES = ("migrate-state", "code-repo", "init-state")


class FakePlugin:
    """A temp plugin root holding one real migration and stub scripts. Each stub appends
    `<ext> <name> <cwd> <args...>` to the log, prints `stdout` when given, and exits `code`."""

    def __init__(self, case, migration):
        self.root = os.path.realpath(tempfile.mkdtemp(prefix="cf-fake-plugin-"))
        case.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.scripts = os.path.join(self.root, "scripts")
        os.makedirs(self.scripts)
        os.makedirs(os.path.join(self.root, "migrations"))
        self.migration = os.path.join(self.root, "migrations", migration)
        shutil.copy(os.path.join(PLUGIN_ROOT, "migrations", migration), self.migration)
        self.log = os.path.join(self.root, "calls.log")

    def stub(self, name, ext, code=0, stdout=""):
        path = os.path.join(self.scripts, f"{name}.{ext}")
        if ext == "py":
            body = ("import os, sys\n"
                    f"with open({self.log!r}, 'a') as f:\n"
                    f"    f.write(' '.join(['py', {name!r}, os.getcwd(), *sys.argv[1:]]) + '\\n')\n"
                    f"sys.stdout.write({stdout!r})\n"
                    f"sys.exit({code})\n")
        else:
            body = (f"printf '%s\\n' \"sh {name} $PWD $*\" >> '{self.log}'\n"
                    f"printf '%s' '{stdout}'\n"
                    f"exit {code}\n")
        with open(path, "w") as f:
            f.write(body)

    def calls(self):
        if not os.path.exists(self.log):
            return []
        with open(self.log) as f:
            return f.read().splitlines()

    def run(self, *args, env=None):
        return subprocess.run(["bash", self.migration, *args], cwd=self.root, capture_output=True,
                              text=True, timeout=TIMEOUT, env=env)


class StateCloneResolverTest(unittest.TestCase):
    def setUp(self):
        self.p = FakePlugin(self, MIGRATION)
        self.state = os.path.join(self.p.root, "state")
        self.code = os.path.join(self.p.root, "code")
        os.makedirs(self.state)
        os.makedirs(self.code)

    def stubs(self, ext, codes=None):
        for name in CALLEES:
            out = self.code + "\n" if name == "code-repo" else ""
            self.p.stub(name, ext, (codes or {}).get(name, 0), out)

    def expected(self, ext, names=CALLEES):
        cwd = {"migrate-state": self.p.root, "code-repo": self.p.root, "init-state": self.code}
        return [f"{ext} {name} {cwd[name]} {self.state}" for name in names]

    def test_each_call_runs_the_form_that_exists_and_the_py_wins(self):
        rows = [("py only", ("py",), "py"), ("sh only", ("sh",), "sh"), ("both", ("sh", "py"), "py")]
        for name, exts, ran in rows:
            with self.subTest(name):
                for f in os.listdir(self.p.scripts):
                    os.remove(os.path.join(self.p.scripts, f))
                if os.path.exists(self.p.log):
                    os.remove(self.p.log)
                for ext in exts:
                    self.stubs(ext)
                done = self.p.run(self.state)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(self.p.calls(), self.expected(ran))

    def test_a_failing_py_stops_the_migration_with_its_code_and_no_sh_runs(self):
        for failing in ("migrate-state", "init-state"):
            with self.subTest(failing):
                if os.path.exists(self.p.log):
                    os.remove(self.p.log)
                self.stubs("sh")
                self.stubs("py", {failing: 5})
                done = self.p.run(self.state)
                self.assertEqual(done.returncode, 5, done.stderr)
                upto = CALLEES[:CALLEES.index(failing) + 1]
                self.assertEqual(self.p.calls(), self.expected("py", upto))


if __name__ == "__main__":
    unittest.main()

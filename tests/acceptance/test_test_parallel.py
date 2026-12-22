"""scripts/test-parallel.py: job cap, module order, per-module environment, failure report, log dir.

Each case runs a copy of the script inside a fake plugin root whose tests/acceptance holds stub modules.
"""
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT

SCRIPT = os.path.join(PLUGIN_ROOT, "scripts", "test-parallel.py")


def passing_module(body="pass"):
    return f"import unittest\n\n\nclass T(unittest.TestCase):\n    def test_ok(self):\n        {body}\n"


def failing_module(name):
    return (f"import sys\nsys.stdout.write('OUT-{name}\\n')\nsys.stdout.flush()\n"
            f"sys.stderr.write('ERR-{name}\\n')\nsys.stderr.flush()\nsys.exit(3)\n")


def touch(path):
    return f"open({path!r}, 'w').close()"


def waiting_module(own, other):
    """Passes only when `other` has also started: writes `own`, then waits (bounded) for `other`."""
    return passing_module(
        f"import os, time\n"
        f"        {touch(own)}\n"
        f"        end = time.time() + 20\n"
        f"        while not os.path.exists({other!r}):\n"
        f"            self.assertLess(time.time(), end, 'the other module never started')\n"
        f"            time.sleep(0.02)")


def exclusive_module(lock):
    """Passes only when no other module holds `lock` at the same time."""
    return passing_module(
        f"import os, time\n"
        f"        fd = os.open({lock!r}, os.O_CREAT | os.O_EXCL)\n"
        f"        time.sleep(0.4)\n"
        f"        os.close(fd)\n"
        f"        os.remove({lock!r})")


class ParallelCase(unittest.TestCase):
    def setUp(self):
        self.dir = os.path.realpath(tempfile.mkdtemp(prefix="cf-test-parallel-case-"))
        self.addCleanup(shutil.rmtree, self.dir, True)
        self.root = os.path.join(self.dir, "plugin")
        self.acceptance = os.path.join(self.root, "tests", "acceptance")
        self.tmp = os.path.join(self.dir, "tmp")
        self.marks = os.path.join(self.dir, "marks")
        for path in (os.path.join(self.root, "scripts"), self.acceptance, self.tmp, self.marks):
            os.makedirs(path)
        shutil.copy(SCRIPT, os.path.join(self.root, "scripts", "test-parallel.py"))

    def module(self, name, source, size=0):
        with open(os.path.join(self.acceptance, name + ".py"), "w") as f:
            f.write(source + "#" * size)

    def mark(self, name):
        return os.path.join(self.marks, name)

    def run_script(self, *args):
        env = dict(os.environ, TMPDIR=self.tmp)
        return subprocess.run([sys.executable, os.path.join(self.root, "scripts", "test-parallel.py"), *args],
                              cwd=self.dir, env=env, capture_output=True, text=True, timeout=TIMEOUT)

    def run_ok(self, *args):
        done = self.run_script(*args)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return done

    def logs_left(self):
        return glob.glob(os.path.join(self.tmp, "cf-test-parallel.*"))


class ArgumentTest(ParallelCase):
    CASES = [
        (["-j", "0"], "test-parallel.py: -j needs a positive integer, got '0'"),
        (["-j", "01"], "test-parallel.py: -j needs a positive integer, got '01'"),
        (["-j", "2x"], "test-parallel.py: -j needs a positive integer, got '2x'"),
        (["-j"], "usage: test-parallel.py "),
        (["-x"], "usage: test-parallel.py "),
        (["test_ok", "test_missing"], "test-parallel.py: no module tests/acceptance/test_missing.py"),
        (["test_ok", "-j", "1"], "test-parallel.py: no module tests/acceptance/-j.py"),
    ]

    def test_a_bad_argument_exits_2_naming_the_script_before_any_module_runs(self):
        marker = self.mark("test_ok")
        self.module("test_ok", passing_module(touch(marker)))
        for argv, message in self.CASES:
            with self.subTest(argv=argv):
                if os.path.exists(marker):
                    os.remove(marker)
                done = self.run_script(*argv)
                self.assertEqual(done.returncode, 2, done.stderr)
                self.assertFalse(os.path.exists(marker), "a module started before the arguments were rejected")
                self.assertEqual(done.stdout, "")
                self.assertIn(message, done.stderr)


class OrderTest(ParallelCase):
    def lines(self, *args):
        done = self.run_ok(*args)
        return [re.sub(r" \d+s$", "", line) for line in done.stdout.splitlines()]

    def test_default_modules_are_the_test_files_largest_first(self):
        self.module("test_a", passing_module())
        self.module("test_b", passing_module(), size=5000)
        self.module("test_c", passing_module(), size=500)
        self.module("helper", passing_module(), size=9000)
        self.assertEqual(self.lines("-j", "1"),
                         ["ok test_b", "ok test_c", "ok test_a", "3/3 modules passed in"])

    def test_named_modules_run_in_the_order_given(self):
        for name, size in (("test_a", 5000), ("test_b", 0), ("test_c", 500)):
            self.module(name, passing_module(), size=size)
        self.assertEqual(self.lines("-j", "1", "test_c", "test_b", "test_a"),
                         ["ok test_c", "ok test_b", "ok test_a", "3/3 modules passed in"])


class ConcurrencyTest(ParallelCase):
    def test_two_jobs_run_two_modules_at_once(self):
        a, b = self.mark("a"), self.mark("b")
        self.module("test_a", waiting_module(a, b))
        self.module("test_b", waiting_module(b, a))
        self.run_ok("-j", "2", "test_a", "test_b")

    def test_one_job_never_overlaps_modules(self):
        lock = self.mark("lock")
        for name in ("test_a", "test_b", "test_c"):
            self.module(name, exclusive_module(lock))
        self.run_ok("-j", "1", "test_a", "test_b", "test_c")


class ModuleEnvironmentTest(ParallelCase):
    def test_a_module_runs_from_the_repo_root_with_the_acceptance_dir_on_pythonpath(self):
        with open(os.path.join(self.acceptance, "helper_mod.py"), "w") as f:
            f.write("\n")
        self.module("test_env", passing_module(
            f"import os, helper_mod\n"
            f"        self.assertEqual(os.path.realpath(os.getcwd()), {self.root!r})"))
        self.run_ok("test_env")


class ReportTest(ParallelCase):
    def test_failed_logs_follow_the_status_lines_in_module_list_order(self):
        b = self.mark("b")
        self.module("test_a", failing_module("test_a").replace(
            "import sys\n", f"import os, sys, time\nwhile not os.path.exists({b!r}): time.sleep(0.02)\ntime.sleep(0.5)\n", 1))
        self.module("test_b", f"{touch(b)}\n" + failing_module("test_b"))
        done = self.run_script("-j", "2", "test_a", "test_b")
        self.assertEqual(done.returncode, 1, done.stderr)
        lines = [re.sub(r" \d+s$", "", line) for line in done.stdout.splitlines()]
        self.assertEqual(lines, [
            "FAIL test_b", "FAIL test_a",
            "=== test_a ===", "OUT-test_a", "ERR-test_a", "=== test_a ===",
            "=== test_b ===", "OUT-test_b", "ERR-test_b", "=== test_b ===",
            "0/2 modules passed in"])

    def test_a_run_where_all_pass_prints_no_log(self):
        self.module("test_a", passing_module())
        done = self.run_ok("test_a")
        self.assertNotIn("===", done.stdout)
        self.assertRegex(done.stdout, r"^ok test_a \d+s\n1/1 modules passed in \d+s\n$")


class LogDirTest(ParallelCase):
    def test_logs_live_under_tmpdir_while_running_and_are_removed_after_a_passing_run(self):
        seen = self.mark("seen")
        self.module("test_a", passing_module(
            "import glob, os\n"
            f"        pattern = os.path.join({self.tmp!r}, 'cf-test-parallel.*')\n"
            f"        open({seen!r}, 'w').write(' '.join(glob.glob(pattern)))"))
        self.run_ok("test_a")
        with open(seen) as f:
            self.assertEqual(len(f.read().split()), 1)
        self.assertEqual(self.logs_left(), [])

    def test_the_log_dir_is_removed_after_a_failing_run(self):
        self.module("test_a", failing_module("test_a"))
        self.assertEqual(self.run_script("test_a").returncode, 1)
        self.assertEqual(self.logs_left(), [])


if __name__ == "__main__":
    unittest.main()

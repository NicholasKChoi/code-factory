"""State-machine model of scripts/test-parallel (tests/acceptance/models/test-parallel.json).

Each state is the content of tests/acceptance in a fake plugin root that holds a copy of the impl under test
(both impls find the repo root from their own location). Stub modules mark failure with a fixed two-line
output, so a failing log is known line for line. Predicates compare every file in the directory and also
assert that no `cf-test-parallel.*` dir remains under the call's TMPDIR.
"""
import glob
import os
import shutil
import unittest

from fixture import PLUGIN_ROOT
from modelcheck import ModelCase
from test_test_parallel import failing_module, passing_module

PADDING = "# " + "x" * 2000 + "\n"
HELPER = "# not a test module\n"


def module_source(name, passing):
    body = passing_module() if passing else failing_module(name)
    return body + PADDING if name == "test_wide" else body


WORLDS = {
    "all-pass": {"test_wide.py": True, "test_small.py": True},
    "one-fails": {"test_wide.py": True, "test_small.py": False},
    "both-fail": {"test_wide.py": False, "test_small.py": False},
    "no-modules": {},
}


class TestParallelModel(ModelCase):
    MODEL = "test-parallel"

    def _run_transition(self, t, impl, path):
        self.impl_path = path
        super()._run_transition(t, impl, path)

    def _fresh_scratch(self):
        super()._fresh_scratch()
        self.fake = os.path.join(self.s.root, "plugin")
        copy = os.path.join(self.fake, "scripts", os.path.basename(self.impl_path))
        os.makedirs(os.path.dirname(copy))
        os.makedirs(self.acceptance)
        shutil.copy(self.impl_path, copy)
        run, original = self.s.run, self.impl_path
        self.s.run = lambda path, *a, **kw: run(copy if path == original else path, *a, **kw)

    @property
    def acceptance(self):
        return os.path.join(self.fake, "tests", "acceptance")

    def build(self, world):
        for name, passing in WORLDS[world].items():
            with open(os.path.join(self.acceptance, name), "w") as f:
                f.write(module_source(name[:-3], passing))
        with open(os.path.join(self.acceptance, "helper.py"), "w") as f:
            f.write(HELPER)

    def holds(self, world):
        expected = {name: module_source(name[:-3], ok) for name, ok in WORLDS[world].items()}
        expected["helper.py"] = HELPER
        found = {}
        for name in os.listdir(self.acceptance):
            full = os.path.join(self.acceptance, name)
            if os.path.isfile(full):
                with open(full) as f:
                    found[name] = f.read()
        leftover = glob.glob(os.path.join(self.s.env["TMPDIR"], "cf-test-parallel.*"))
        return found == expected and not leftover

    def state_all_pass(self):
        self.build("all-pass")

    def state_one_fails(self):
        self.build("one-fails")

    def state_both_fail(self):
        self.build("both-fail")

    def state_no_modules(self):
        self.build("no-modules")

    def is_all_pass(self):
        return self.holds("all-pass")

    def is_one_fails(self):
        return self.holds("one-fails")

    def is_both_fail(self):
        return self.holds("both-fail")

    def is_no_modules(self):
        return self.holds("no-modules")

    @staticmethod
    def args(*argv):
        return list(argv), {"env": {"LC_ALL": "C"}}

    def input_default(self):
        return self.args()

    def input_serial(self):
        return self.args("-j", "1")

    def input_named(self):
        return self.args("-j", "1", "test_small", "test_wide")

    def input_repeat_last(self):
        return self.args("-j", "0", "-j", "1")

    def input_repeat_bad(self):
        return self.args("-j", "1", "-j", "0")

    def input_jobs_zero(self):
        return self.args("-j", "0")

    def input_jobs_leading_zero(self):
        return self.args("-j", "01")

    def input_jobs_word(self):
        return self.args("-j", "2x")

    def input_jobs_missing(self):
        return self.args("-j")

    def input_unknown_option(self):
        return self.args("-x")

    def input_missing_module(self):
        return self.args("-j", "1", "test_nope")

    def input_missing_last(self):
        return self.args("-j", "1", "test_small", "test_nope")

    def input_option_after_module(self):
        return self.args("test_small", "-j", "1")


class ModelOriginTest(unittest.TestCase):
    def test_the_live_test_parallel_sh_is_gone(self):
        self.assertFalse(os.path.exists(os.path.join(PLUGIN_ROOT, "scripts", "test-parallel.sh")))


if __name__ == "__main__":
    unittest.main()

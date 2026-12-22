"""State-machine model of scripts/batch-risk (tests/acceptance/models/batch-risk.json).

The script reads no state and writes nothing, so the one state is the scratch clone's working directory
as the fixture leaves it; the cases are the inputs. A run changes nothing, which `is_clean` checks after
every transition.
"""
import os
import subprocess
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT
from modelcheck import ModelCase

SCRIPTS = os.path.join(PLUGIN_ROOT, "scripts")


class BatchRiskModel(ModelCase):
    MODEL = "batch-risk"
    with_state = False

    def state_clean(self):
        pass

    def is_clean(self):
        status = subprocess.run(["git", "-C", self.s.code, "status", "--porcelain", "--ignored"],
                                capture_output=True, text=True, timeout=TIMEOUT, env=self.s.env)
        return (status.returncode == 0 and status.stdout == ""
                and sorted(os.listdir(self.s.code)) == [".git", "README.md"])

    def input_all_low(self):
        return ["a", "low", "b", "low"], {}

    def input_low_and_standard(self):
        return ["a", "low", "b", "standard", "c", "low"], {}

    def input_high_bottom(self):
        return ["a", "high", "b", "standard", "c", "low"], {}

    def input_high_middle(self):
        return ["a", "low", "b", "high", "c", "standard"], {}

    def input_high_top(self):
        return ["a", "standard", "b", "low", "c", "high"], {}

    def input_unknown_typo(self):
        return ["a", "low", "b", "hgih", "c", "standard"], {}

    def input_unknown_case(self):
        return ["a", "High", "b", "low"], {}

    def input_unknown_empty(self):
        return ["a", ""], {}

    def input_no_arguments(self):
        return [], {}

    def input_odd_count(self):
        return ["a", "low", "b"], {}

    def input_dash_h(self):
        return ["-h", "low"], {}

    def input_dash_help(self):
        return ["--help", "standard", "a", "high"], {}


class ModelOriginTest(unittest.TestCase):
    def test_the_live_sh_is_gone_and_the_py_exists(self):
        self.assertFalse(os.path.exists(os.path.join(SCRIPTS, "batch-risk.sh")))
        self.assertTrue(os.path.isfile(os.path.join(SCRIPTS, "batch-risk.py")))


if __name__ == "__main__":
    unittest.main()

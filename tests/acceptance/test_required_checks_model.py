"""State-machine model of scripts/required-checks (tests/acceptance/models/required-checks.json).

Each state is what the factory dir's REPO.md holds; a builder writes it and a predicate reads the file back,
so a run that touched the file would leave its state.
"""
import os
import shutil
import unittest

from fixture import PLUGIN_ROOT
from modelcheck import ModelCase

FRONT = "---\nhost: github.com\nautoMerge:\n  maxMergeRisk: high\n"
BACK = "babysit: true\n---\n"
TEXTS = {
    "no_block": FRONT.replace("autoMerge:\n  maxMergeRisk: high\n", "") + BACK,
    "empty_list": FRONT + "  requiredChecks: []\n" + BACK,
    "flow_list": FRONT + '  requiredChecks: [zeta, "e2e / chrome"]\n' + BACK,
    "block_list": FRONT + "  requiredChecks:\n    - mid\n    - 'beta'\n" + BACK,
    "malformed": FRONT + "  requiredChecks: ci\n" + BACK,
}


class RequiredChecksModel(ModelCase):
    MODEL = "required-checks"
    with_state = False

    @property
    def repo_md(self):
        return os.path.join(self.s.factory, "REPO.md")

    def write(self, text):
        os.makedirs(self.s.factory, exist_ok=True)
        with open(self.repo_md, "w") as f:
            f.write(text)

    def holds(self, text):
        if not os.path.isfile(self.repo_md):
            return False
        with open(self.repo_md) as f:
            return f.read() == text

    def state_absent(self):
        shutil.rmtree(self.s.factory, ignore_errors=True)
        os.makedirs(self.s.factory)

    def state_unreadable(self):
        os.makedirs(self.repo_md)

    def is_absent(self):
        return os.path.isdir(self.s.factory) and not os.path.lexists(self.repo_md)

    def is_unreadable(self):
        return os.path.isdir(self.repo_md)

    def state_no_block(self):
        self.write(TEXTS["no_block"])

    def state_empty_list(self):
        self.write(TEXTS["empty_list"])

    def state_flow_list(self):
        self.write(TEXTS["flow_list"])

    def state_block_list(self):
        self.write(TEXTS["block_list"])

    def state_malformed(self):
        self.write(TEXTS["malformed"])

    def is_no_block(self):
        return self.holds(TEXTS["no_block"])

    def is_empty_list(self):
        return self.holds(TEXTS["empty_list"])

    def is_flow_list(self):
        return self.holds(TEXTS["flow_list"])

    def is_block_list(self):
        return self.holds(TEXTS["block_list"])

    def is_malformed(self):
        return self.holds(TEXTS["malformed"])

    def input_factory(self):
        return [self.s.factory], {}

    def input_factory_slash(self):
        return [self.s.factory + "/"], {}

    def input_no_arg(self):
        return [], {}

    def input_two_args(self):
        return [self.s.factory, "extra"], {}

    def input_empty_arg(self):
        return [""], {}


class ModelOriginTest(unittest.TestCase):
    def test_the_live_required_checks_sh_is_gone(self):
        self.assertFalse(os.path.exists(os.path.join(PLUGIN_ROOT, "scripts", "required-checks.sh")))


if __name__ == "__main__":
    unittest.main()

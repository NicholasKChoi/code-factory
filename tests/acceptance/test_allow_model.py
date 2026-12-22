"""State-machine model of scripts/allow (tests/acceptance/models/allow.json).

Each state is the code repo's settings.local.json. The `.py` prints rules the `.sh` does not, and the two
impls name different scripts dirs, so a builder fills the file with every Bash rule either impl prints
(the union of both `--print` outputs) and leaves out only the three state-dir rules both impls emit
alike: a run then adds exactly those three, whichever impl runs. Predicates compare the whole file.
"""
import json
import os
import unittest

from fixture import PLUGIN_ROOT
from modelcheck import ModelCase, py_name

HOSTS = ["api.anthropic.com", "api.github.com", "github.com", "platform.claude.com",
         "http-intake.logs.us5.datadoghq.com", "browser-intake-us5-datadoghq.com", "claude.ai",
         "mcp-proxy.anthropic.com"]


class AllowModel(ModelCase):
    MODEL = "allow"

    @property
    def settings(self):
        return os.path.join(self.s.code, ".claude", "settings.local.json")

    def state_rules(self):
        return [f"{kind}(/{self.s.factory}/**)" for kind in ("Read", "Write", "Edit")]

    def printed(self, path, impl):
        done = self.s.run(path, "--print", self.s.code, impl=impl)
        if done.returncode != 0:
            raise RuntimeError(f"{path} --print exited {done.returncode}: {done.stderr}")
        return done.stdout.splitlines()

    def build(self, sandbox=None):
        union = self.printed(self._sh_path(), "sh")
        py = os.path.join(self.SCRIPTS_DIR, py_name("allow", self.SCRIPTS_DIR) + ".py")
        if os.path.isfile(py):
            union += [r for r in self.printed(py, "py") if r not in union]
        missing = [r for r in self.state_rules() if r not in union]
        if missing:
            raise RuntimeError(f"--print lacks the state-dir rules {missing}")
        self.rules = [r for r in union if r not in self.state_rules()]
        self.write(self.expected(granted=sandbox is not None, sandbox=sandbox))

    def expected(self, granted, sandbox=None):
        data = {"permissions": {"allow": self.rules + (self.state_rules() if granted else [])}}
        if sandbox is not None:
            data["sandbox"] = sandbox
        return data

    def write(self, data):
        os.makedirs(os.path.dirname(self.settings), exist_ok=True)
        with open(self.settings, "w") as f:
            json.dump(data, f)

    def holds(self, data):
        if os.path.exists(self.settings + ".tmp") or not os.path.isfile(self.settings):
            return False
        with open(self.settings) as f:
            return json.load(f) == data

    def state_partial(self):
        self.build()

    def state_granted(self):
        self.build()
        self.write(self.expected(granted=True))

    def state_networked(self):
        self.build(sandbox={"network": {"allowedDomains": HOSTS}})

    def state_bad_sandbox(self):
        self.build(sandbox="x")

    def is_partial(self):
        return self.holds(self.expected(granted=False))

    def is_granted(self):
        return self.holds(self.expected(granted=True))

    def is_networked(self):
        return self.holds(self.expected(granted=True, sandbox={"network": {"allowedDomains": HOSTS}}))

    def is_bad_sandbox(self):
        return self.holds(self.expected(granted=True, sandbox="x"))

    def input_plain(self):
        return [self.s.code], {}

    def input_network(self):
        return ["--with-network", self.s.code], {}

    def input_unknown_flag(self):
        return ["--bogus", self.s.code], {}

    def input_print_unknown_flag(self):
        return ["--print", "--bogus", self.s.code], {}


class ModelOriginTest(unittest.TestCase):
    def test_the_live_sh_is_gone_so_the_archived_one_is_modeled(self):
        self.assertFalse(os.path.exists(os.path.join(PLUGIN_ROOT, "scripts", "allow.sh")))


if __name__ == "__main__":
    unittest.main()

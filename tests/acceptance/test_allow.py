import json
import os
import unittest

from fixture import PLUGIN_ROOT, ScratchCase

HOSTS = [
    "api.anthropic.com",
    "api.github.com",
    "github.com",
    "platform.claude.com",
    "http-intake.logs.us5.datadoghq.com",
    "browser-intake-us5-datadoghq.com",
    "claude.ai",
    "mcp-proxy.anthropic.com",
]
DOMAIN_LINE = ": added %d domain(s) to sandbox.network.allowedDomains"


def domains(data):
    return data.get("sandbox", {}).get("network", {}).get("allowedDomains")


class AllowNetworkTest(ScratchCase):
    def setUp(self):
        super().setUp()
        self.settings = os.path.join(self.s.code, ".claude", "settings.local.json")

    def allow(self, *flags, env=None):
        return self.s.run("scripts/allow.sh", *flags, self.s.code, env=env)

    def write(self, data):
        os.makedirs(os.path.dirname(self.settings), exist_ok=True)
        with open(self.settings, "w") as f:
            json.dump(data, f)

    def read(self, path=None):
        with open(path or self.settings) as f:
            return json.load(f)

    def test_with_network_writes_exactly_the_host_set(self):
        home = os.path.join(self.s.root, "home")
        os.mkdir(home)
        for flags, path in (((), self.settings),
                            (("--user",), os.path.join(home, ".claude", "settings.json"))):
            with self.subTest(flags=flags):
                done = self.allow(*flags, "--with-network", env={"HOME": home})
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertTrue(os.path.exists(path))
                self.assertEqual(domains(self.read(path)), HOSTS)
                lines = done.stdout.splitlines()
                count = path + DOMAIN_LINE % len(HOSTS)
                self.assertIn(count, lines)
                self.assertEqual(lines[lines.index(count) + 1:], ["  " + h for h in HOSTS])

    def test_merge_keeps_existing_entries_and_a_rerun_adds_nothing(self):
        self.write({"model": "x",
                    "permissions": {"allow": ["Bash(true)"]},
                    "sandbox": {"enabled": True,
                                "network": {"allowUnixSockets": ["/tmp/s"],
                                            "allowedDomains": ["example.com", "github.com"]}}})
        first = self.allow("--with-network")
        self.assertEqual(first.returncode, 0, first.stderr)
        data = self.read()
        sandbox = data.get("sandbox", {})
        self.assertEqual(data.get("model"), "x")
        self.assertIn("Bash(true)", data.get("permissions", {}).get("allow", []))
        self.assertIs(sandbox.get("enabled"), True)
        self.assertEqual(sandbox.get("network", {}).get("allowUnixSockets"), ["/tmp/s"])
        self.assertEqual(domains(data), ["example.com", "github.com"] + [h for h in HOSTS if h != "github.com"])
        self.assertIn(self.settings + DOMAIN_LINE % (len(HOSTS) - 1), first.stdout.splitlines())

        with open(self.settings, "rb") as f:
            before = f.read()
        second = self.allow("--with-network")
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(second.stdout.splitlines(),
                         [self.settings + ": added 0 rule(s)", self.settings + DOMAIN_LINE % 0])
        with open(self.settings, "rb") as f:
            self.assertEqual(f.read(), before)

    def test_wrong_typed_sandbox_value_exits_and_leaves_the_file_alone(self):
        cases = []
        for bad in (None, "x"):
            cases += [("sandbox", {"sandbox": bad}),
                      ("sandbox.network", {"sandbox": {"network": bad}}),
                      ("sandbox.network.allowedDomains", {"sandbox": {"network": {"allowedDomains": bad}}})]
        for key, data in cases:
            with self.subTest(key=key, data=data):
                self.write({"permissions": {"allow": []}, **data})
                with open(self.settings, "rb") as f:
                    before = f.read()
                done = self.allow("--with-network")
                self.assertNotEqual(done.returncode, 0)
                self.assertIn(": %s is " % key, done.stderr)
                with open(self.settings, "rb") as f:
                    self.assertEqual(f.read(), before)
                self.assertFalse(os.path.exists(self.settings + ".tmp"))

    def test_without_the_flag_no_sandbox_key_and_flags_combine(self):
        done = self.allow("--with-prs")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertNotIn("sandbox", self.read())
        self.assertNotIn("domain(s)", done.stdout)

        os.remove(self.settings)
        done = self.allow("--with-run", "--with-network", "--with-prs", "--with-merge")
        self.assertEqual(done.returncode, 0, done.stderr)
        data = self.read()
        self.assertEqual(domains(data), HOSTS)
        allow = " ".join(data["permissions"]["allow"])
        for script in ("checkout.sh", "run.sh", "pr.sh", "merge.sh"):
            self.assertIn("/scripts/%s " % script, allow)


class RunPassAllowTest(ScratchCase):
    def test_plain_allow_adds_the_run_pass_rule(self):
        rule = "Bash(python3 %s/scripts/run-pass.py *)" % os.path.realpath(PLUGIN_ROOT)
        out = self.s.run("scripts/allow.sh", self.s.code, check=True).stdout
        self.assertIn(rule, out)


class DriverHandoffAllowTest(ScratchCase):
    def test_plain_allow_adds_the_driver_handoff_rule(self):
        rule = "Bash(python3 %s/scripts/driver-handoff.py *)" % os.path.realpath(PLUGIN_ROOT)
        out = self.s.run("scripts/allow.sh", self.s.code, check=True).stdout
        self.assertIn(rule, out)


if __name__ == "__main__":
    unittest.main()

import glob
import json
import os
import re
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


class AllowPrintTest(ScratchCase):
    FLAG_SETS = ((), ("--with-prs",), ("--with-merge",), ("--with-run",),
                 ("--with-run", "--with-prs", "--with-merge"))

    def setUp(self):
        super().setUp()
        self.settings = os.path.join(self.s.code, ".claude", "settings.local.json")
        self.home = os.path.join(self.s.root, "home")
        os.mkdir(self.home)
        self.user_settings = os.path.join(self.home, ".claude", "settings.json")

    def run_allow(self, *args):
        return self.s.run("scripts/allow.sh", *args, self.s.code, env={"HOME": self.home}, check=True)

    def test_print_lists_exactly_the_rules_a_normal_run_adds(self):
        for flags in self.FLAG_SETS:
            with self.subTest(flags=flags):
                printed = self.run_allow("--print", *flags).stdout.splitlines()
                if os.path.exists(self.settings):
                    os.remove(self.settings)
                added = self.run_allow(*flags).stdout.splitlines()[1:]
                self.assertGreater(len(printed), 30)
                self.assertEqual(printed, [line[2:] for line in added])
                with open(self.settings) as f:
                    self.assertEqual(printed, json.load(f)["permissions"]["allow"])

    def test_print_writes_no_settings_file_or_directory(self):
        for flags in ((), ("--user",), ("--user", "--with-network")):
            with self.subTest(flags=flags):
                done = self.run_allow("--print", *flags)
                self.assertNotIn("added", done.stdout)
                self.assertFalse(os.path.exists(self.settings))
                self.assertFalse(os.path.exists(os.path.dirname(self.user_settings)))

    def test_print_leaves_an_existing_file_untouched_and_still_prints_present_rules(self):
        self.run_allow()
        self.run_allow("--user")
        for path in (self.settings, self.user_settings):
            with open(path, "rb") as f:
                before = f.read()
            for flags in ((), ("--user",)):
                with self.subTest(path=path, flags=flags):
                    done = self.run_allow("--print", *flags)
                    self.assertGreater(len(done.stdout.splitlines()), 30)
                    with open(path, "rb") as f:
                        self.assertEqual(f.read(), before)

    def test_print_does_not_change_unknown_flag_handling(self):
        done = self.s.run("scripts/allow.sh", "--print", "--with-everything", self.s.code)
        self.assertEqual(done.returncode, 2)
        self.assertIn("allow.sh: unknown flag --with-everything", done.stderr)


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


class PythonScriptAllowTest(ScratchCase):
    NEW = ("batch.py", "backlog.py", "reconcile.py", "rework.py", "model.py", "gate-skip.py", "runlog.py")

    def printed(self):
        home = os.path.join(self.s.root, "home")
        os.makedirs(home, exist_ok=True)
        out = self.s.run("scripts/allow.sh", "--print", self.s.code, env={"HOME": home}, check=True).stdout
        return out.splitlines()

    def test_print_lists_one_rule_for_each_new_script_and_none_for_automerge_or_intake(self):
        scripts = os.path.realpath(PLUGIN_ROOT) + "/scripts"
        printed = self.printed()
        for name in self.NEW:
            self.assertEqual(printed.count("Bash(python3 %s/%s *)" % (scripts, name)), 1, name)
        for name in ("automerge.py", "intake.py"):
            self.assertNotIn("Bash(python3 %s/%s *)" % (scripts, name), printed)

    def test_plain_allow_adds_the_new_rules(self):
        out = self.s.run("scripts/allow.sh", self.s.code, check=True).stdout
        for name in self.NEW:
            self.assertIn("/scripts/%s *)" % name, out)

    def test_no_script_name_equals_a_bot_module(self):
        modules = {os.path.basename(p) for p in glob.glob(os.path.join(PLUGIN_ROOT, "bot", "*.py"))}
        self.assertIn("intake.py", modules)
        names = {m.group(1) for m in (re.search(r"python3 \S+/([^/ ]+\.py) \*\)", r) for r in self.printed()) if m}
        names |= {"state.py", "automerge.py"}
        self.assertEqual(sorted(names & modules), [])


if __name__ == "__main__":
    unittest.main()

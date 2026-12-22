import glob
import json
import os
import re
import shutil
import unittest

from fixture import PLUGIN_ROOT, Scratch, ScratchCase
from modelcheck import load_model, py_name, require_history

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
        return self.s.run("scripts/allow.py", *flags, self.s.code, env=env)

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
        return self.s.run("scripts/allow.py", *args, self.s.code, env={"HOME": self.home}, check=True)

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
        done = self.s.run("scripts/allow.py", "--print", "--with-everything", self.s.code)
        self.assertEqual(done.returncode, 2)
        self.assertIn("allow.py: unknown flag --with-everything", done.stderr)


class RunPassAllowTest(ScratchCase):
    def test_plain_allow_adds_the_run_pass_rule(self):
        rule = "Bash(python3 %s/scripts/run-pass.py *)" % os.path.realpath(PLUGIN_ROOT)
        out = self.s.run("scripts/allow.py", self.s.code, check=True).stdout
        self.assertIn(rule, out)


class DriverHandoffAllowTest(ScratchCase):
    def test_plain_allow_adds_the_driver_handoff_rule(self):
        rule = "Bash(python3 %s/scripts/driver-handoff.py *)" % os.path.realpath(PLUGIN_ROOT)
        out = self.s.run("scripts/allow.py", self.s.code, check=True).stdout
        self.assertIn(rule, out)


class PythonScriptAllowTest(ScratchCase):
    NEW = ("batch.py", "backlog.py", "reconcile.py", "rework.py", "model.py", "gate-skip.py", "runlog.py")

    def printed(self):
        home = os.path.join(self.s.root, "home")
        os.makedirs(home, exist_ok=True)
        out = self.s.run("scripts/allow.py", "--print", self.s.code, env={"HOME": home}, check=True).stdout
        return out.splitlines()

    def test_print_lists_one_rule_for_each_new_script_and_none_for_automerge_or_intake(self):
        scripts = os.path.realpath(PLUGIN_ROOT) + "/scripts"
        printed = self.printed()
        for name in self.NEW:
            self.assertEqual(printed.count("Bash(python3 %s/%s *)" % (scripts, name)), 1, name)
        for name in ("automerge.py", "intake.py"):
            self.assertNotIn("Bash(python3 %s/%s *)" % (scripts, name), printed)

    def test_plain_allow_adds_the_new_rules(self):
        out = self.s.run("scripts/allow.py", self.s.code, check=True).stdout
        for name in self.NEW:
            self.assertIn("/scripts/%s *)" % name, out)

    def test_no_script_name_equals_a_bot_module(self):
        modules = {os.path.basename(p) for p in glob.glob(os.path.join(PLUGIN_ROOT, "bot", "*.py"))}
        self.assertIn("intake.py", modules)
        names = {m.group(1) for m in (re.search(r"python3 \S+/([^/ ]+\.py) \*\)", r) for r in self.printed()) if m}
        names |= {"state.py", "automerge.py"}
        self.assertEqual(sorted(names & modules), [])


SCRIPTS = os.path.join(PLUGIN_ROOT, "scripts")
FLAG_SETS = ((), ("--with-run",), ("--with-prs",), ("--with-merge",), ("--with-run", "--with-prs", "--with-merge"))
SCRIPT_RULE = re.compile(r"^Bash\((bash|python3) (\S+)/scripts/([\w.-]+)\.(sh|py)((?: [a-z]+)?(?: \*)?)\)$")


class AllowBothFormsTest(ScratchCase):
    def printed(self, path, *flags, impl=None):
        return self.s.run(path, "--print", *flags, self.s.code, impl=impl, check=True).stdout.splitlines()

    def old_root(self):
        commit = load_model(os.path.join(PLUGIN_ROOT, "tests", "acceptance", "models", "allow.json")).origin_commit
        require_history(self, PLUGIN_ROOT, commit)
        return Scratch.old_scripts(commit)

    def counterparts(self, rule):
        """The rules allow.py prints for one rule of the archived allow.sh."""
        m = SCRIPT_RULE.match(rule)
        if not m:
            return [rule]
        interp, _, name, ext, tail = m.groups()
        if interp == "python3":
            return [f"Bash(python3 {SCRIPTS}/{name}.py{tail})"]
        out = [f"Bash(python3 {SCRIPTS}/{py_name(name, SCRIPTS)}.py{tail})"]
        if os.path.isfile(os.path.join(SCRIPTS, name + ".sh")):
            out.append(f"Bash(bash {SCRIPTS}/{name}.sh{tail})")
        return out

    def test_every_archived_rule_has_its_counterparts_and_nothing_else_is_printed(self):
        old = os.path.join(self.old_root(), "scripts", "allow.sh")
        for flags in FLAG_SETS:
            with self.subTest(flags=flags):
                archived = self.printed(old, *flags, impl="sh")
                self.assertGreater(len(archived), 40)
                wanted = [r for rule in archived for r in self.counterparts(rule)]
                printed = self.printed("scripts/allow.py", *flags)
                self.assertEqual(sorted(printed), sorted(set(wanted)))
                self.assertFalse([r for r in printed if "/run.py" in r])
        printed = self.printed("scripts/allow.py", "--with-run")
        self.assertIn(f"Bash(python3 {SCRIPTS}/run-command.py *)", printed)
        self.assertIn(f"Bash(python3 {SCRIPTS}/graph.py *)", printed)
        self.assertFalse(os.path.exists(os.path.join(SCRIPTS, "graph.py")))

    def test_a_bash_rule_is_printed_only_while_its_sh_exists(self):
        scripts = temp_scripts(self)
        write(os.path.join(scripts, "locate.py"), "print('/f')\n")
        run = lambda: self.s.run(os.path.join(scripts, "allow.py"), "--print", self.s.code,
                                 check=True).stdout.splitlines()
        sh_rule = f"Bash(bash {scripts}/graph.sh *)"
        py_rule = f"Bash(python3 {scripts}/graph.py *)"
        without = run()
        write(os.path.join(scripts, "graph.sh"), "")
        with_sh = run()
        self.assertEqual((sh_rule in without, py_rule in without), (False, True))
        self.assertEqual((sh_rule in with_sh, py_rule in with_sh), (True, True))
        self.assertEqual([r for r in with_sh if r not in without], [sh_rule])
        os.remove(os.path.join(scripts, "graph.sh"))
        self.assertEqual(run(), without)

    def test_rules_name_the_invocation_path_through_a_symlink(self):
        link_new = os.path.join(self.s.root, "plugin-link")
        link_old = os.path.join(self.s.root, "old-link")
        os.symlink(PLUGIN_ROOT, link_new)
        os.symlink(self.old_root(), link_old)
        new = self.printed(os.path.join(link_new, "scripts", "allow.py"))
        old = self.printed(os.path.join(link_old, "scripts", "allow.sh"), impl="sh")
        for link, rules in ((link_new, new), (link_old, old)):
            scripted = [SCRIPT_RULE.match(r) for r in rules if r.startswith("Bash(")]
            self.assertGreater(len(scripted), 40)
            self.assertEqual({m.group(2) for m in scripted}, {link})
        self.assertEqual(new, [r.replace(SCRIPTS, link_new + "/scripts") for r in self.printed("scripts/allow.py")])


class AllowMergeTest(ScratchCase):
    def setUp(self):
        super().setUp()
        self.settings = os.path.join(self.s.code, ".claude", "settings.local.json")
        os.makedirs(os.path.dirname(self.settings), exist_ok=True)

    def test_merge_keeps_existing_entries_adds_both_forms_and_a_rerun_is_byte_identical(self):
        kept = ["Bash(bash /old/plugin/scripts/x.sh *)", "Bash(bash /other/plugin/scripts/graph.sh *)",
                "Bash(true)", f"Bash(bash {SCRIPTS}/graph.sh *)"]
        write(self.settings, json.dumps({"model": "x", "permissions": {"allow": kept, "deny": ["Bash(rm)"]}}))
        first = self.s.run("scripts/allow.py", self.s.code, check=True).stdout.splitlines()
        with open(self.settings) as f:
            data = json.load(f)
        allow = data["permissions"]["allow"]
        self.assertEqual((data["model"], data["permissions"]["deny"]), ("x", ["Bash(rm)"]))
        self.assertEqual(allow[:len(kept)], kept)
        self.assertEqual(allow.count(kept[3]), 1)
        self.assertIn(f"Bash(python3 {SCRIPTS}/graph.py *)", allow[len(kept):])
        self.assertEqual(first[0], f"{self.settings}: added {len(allow) - len(kept)} rule(s)")
        self.assertEqual(first[1:], ["  " + r for r in allow[len(kept):]])
        with open(self.settings, "rb") as f:
            before = f.read()
        second = self.s.run("scripts/allow.py", self.s.code, check=True).stdout
        self.assertEqual(second, f"{self.settings}: added 0 rule(s)\n")
        with open(self.settings, "rb") as f:
            self.assertEqual(f.read(), before)
        self.assertFalse(os.path.exists(self.settings + ".tmp"))


class AllowFailureTest(ScratchCase):
    def setUp(self):
        super().setUp()
        self.settings = os.path.join(self.s.code, ".claude", "settings.local.json")

    def test_wrong_typed_sandbox_value_exits_1_with_no_stdout(self):
        for data in ({"sandbox": None}, {"sandbox": {"network": "x"}},
                     {"sandbox": {"network": {"allowedDomains": None}}}):
            with self.subTest(data=data):
                os.makedirs(os.path.dirname(self.settings), exist_ok=True)
                write(self.settings, json.dumps(data))
                done = self.s.run("scripts/allow.py", "--with-network", self.s.code)
                self.assertEqual((done.returncode, done.stdout), (1, ""))
                self.assertRegex(done.stderr, r"^allow\.py: \S+: sandbox\S* is .*; nothing written\n$")

    def test_an_unknown_flag_exits_2_and_writes_nothing(self):
        for flags in (("--bogus",), ("--print", "--bogus"), ("--with-run", "--bogus")):
            with self.subTest(flags=flags):
                done = self.s.run("scripts/allow.py", *flags, self.s.code)
                self.assertEqual((done.returncode, done.stdout, done.stderr),
                                 (2, "", "allow.py: unknown flag --bogus\n"))
                self.assertFalse(os.path.exists(self.settings))

    def test_invalid_json_exits_non_zero_and_leaves_the_file(self):
        os.makedirs(os.path.dirname(self.settings), exist_ok=True)
        write(self.settings, "{ not json")
        done = self.s.run("scripts/allow.py", self.s.code)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn(self.settings, done.stderr)
        with open(self.settings) as f:
            self.assertEqual(f.read(), "{ not json")
        self.assertFalse(os.path.exists(self.settings + ".tmp"))

    def test_a_repo_dir_that_is_not_a_git_repo_exits_non_zero_and_creates_nothing(self):
        plain = os.path.join(self.s.root, "plain")
        os.mkdir(plain)
        done = self.s.run("scripts/allow.py", plain)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("not a git repository", done.stderr)
        self.assertEqual(os.listdir(plain), [])


class AllowLocateTest(ScratchCase):
    def setUp(self):
        super().setUp()
        self.scripts = temp_scripts(self)
        self.cwd_log = os.path.join(self.s.root, "locate-cwd")
        self.settings = os.path.join(self.s.code, ".claude", "settings.local.json")

    def allow(self):
        return self.s.run(os.path.join(self.scripts, "allow.py"), self.s.code)

    def granted(self):
        with open(self.settings) as f:
            return [r for r in json.load(f)["permissions"]["allow"] if not r.startswith("Bash(")]

    def test_locate_runs_from_repo_dir_as_py_or_sh_and_names_the_state_dir_rules(self):
        for ext, body in (("py", f"import os\nopen({self.cwd_log!r}, 'w').write(os.getcwd())\nprint('/py-factory')\n"),
                          ("sh", f"pwd > '{self.cwd_log}'\necho /sh-factory\n")):
            with self.subTest(ext):
                for old in ("locate.py", "locate.sh"):
                    if os.path.exists(os.path.join(self.scripts, old)):
                        os.remove(os.path.join(self.scripts, old))
                if os.path.exists(self.settings):
                    os.remove(self.settings)
                write(os.path.join(self.scripts, "locate." + ext), body)
                done = self.allow()
                self.assertEqual(done.returncode, 0, done.stderr)
                with open(self.cwd_log) as f:
                    self.assertEqual(f.read().strip(), self.s.code)
                self.assertEqual(self.granted(), [f"{k}(//{ext}-factory/**)" for k in ("Read", "Write", "Edit")])

    def test_a_failing_locate_ends_the_run_with_its_code_and_writes_nothing(self):
        write(os.path.join(self.scripts, "locate.py"), "import sys\nsys.exit('locate: no repo')\n")
        done = self.allow()
        self.assertEqual(done.returncode, 1)
        self.assertIn("locate: no repo", done.stderr)
        self.assertEqual(done.stdout, "")
        self.assertFalse(os.path.exists(self.settings))


def write(path, text):
    with open(path, "w") as f:
        f.write(text)


def temp_scripts(case):
    """A temp scripts dir holding copies of allow.py and plugin.py and nothing else."""
    scripts = os.path.join(case.s.root, "fake", "scripts")
    os.makedirs(scripts)
    for name in ("allow.py", "plugin.py"):
        shutil.copy(os.path.join(SCRIPTS, name), scripts)
    return scripts


if __name__ == "__main__":
    unittest.main()

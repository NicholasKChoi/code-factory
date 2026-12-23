"""migrations/020-python-allow-rules.py adds the python3 allow rules to the settings files that hold
this plugin's rules."""
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase

MIGRATION = "020-python-allow-rules.py"
COPIED = ("plugin.py", "allow.py", "code-repo.py", "locate.py")
FOREIGN = "Bash(bash /other/plugin/scripts/lock.sh *)"
NETWORK = ("api.anthropic.com", "api.github.com")
IS_ROOT = hasattr(os, "geteuid") and os.geteuid() == 0
GIT_ENV = {"GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1"}


def slurp(path):
    """The file's bytes, or None when it is not a regular file."""
    if not os.path.isfile(path):
        return None
    with open(path, "rb") as f:
        return f.read()


def stamp(path):
    """The file's inode and bytes: allow's os.replace gives a rewritten file a new inode."""
    return os.stat(path).st_ino, slurp(path)


def write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=2)


class World:
    """A plugin copy (the migration, plugin.py, the real allow.py, code-repo.py and locate.py), a code repo,
    a state dir whose code-factory.repo names it, and a temp HOME. `real` runs the plugin tree itself."""

    def __init__(self, case, plugin_name="plugin", code_name="code", real=False):
        self.root = os.path.realpath(tempfile.mkdtemp(prefix="cf-migration-020-"))
        case.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        if real:
            self.plugin = PLUGIN_ROOT
        else:
            self.plugin = os.path.join(self.root, plugin_name)
            os.makedirs(os.path.join(self.plugin, "scripts"))
            os.makedirs(os.path.join(self.plugin, "migrations"))
            shutil.copy(os.path.join(PLUGIN_ROOT, "migrations", MIGRATION),
                        os.path.join(self.plugin, "migrations"))
            for name in COPIED:
                shutil.copy(os.path.join(PLUGIN_ROOT, "scripts", name), os.path.join(self.plugin, "scripts"))
        self.scripts = os.path.join(self.plugin, "scripts")
        self.migration = os.path.join(self.plugin, "migrations", MIGRATION)
        self.code = os.path.join(self.root, code_name)
        self.state = os.path.join(self.root, "state")
        self.home = os.path.join(self.root, "home")
        os.makedirs(self.home)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("CODE_FACTORY_")}
        self.env.update(GIT_ENV, HOME=self.home)
        self.git("init", "-q", self.code)
        self.git("init", "-q", self.state)
        self.git("-C", self.state, "config", "code-factory.repo", self.code)
        self.repo_file = os.path.join(self.code, ".claude", "settings.local.json")
        self.user_file = os.path.join(self.home, ".claude", "settings.json")
        self._printed = {}

    def git(self, *args):
        subprocess.run(["git", *args], env=self.env, check=True, capture_output=True, timeout=TIMEOUT)

    def rule(self, word, name, tail=" *"):
        return f"Bash({word} {self.scripts}/{name}{tail})"

    def printed(self, *flags):
        """The rules allow.py --print lists for these flags."""
        if flags not in self._printed:
            done = subprocess.run([sys.executable, os.path.join(self.scripts, "allow.py"), *flags, "--print",
                                   self.code], env=self.env, capture_output=True, text=True, timeout=TIMEOUT)
            assert done.returncode == 0, done.stderr
            self._printed[flags] = done.stdout.splitlines()
        return self._printed[flags]

    def migrate(self, *args):
        return subprocess.run([sys.executable, self.migration, *(args or (self.state,))], cwd=self.root,
                              env=self.env, capture_output=True, text=True, timeout=TIMEOUT)

    def line(self, *flags):
        return " ".join(["normal-shell:", "python3", shlex.quote(os.path.join(self.scripts, "allow.py")),
                         *flags, shlex.quote(self.code)])


class MigrationCase(unittest.TestCase):
    def world(self, **kw):
        return World(self, **kw)

    def ok(self, done):
        self.assertEqual((done.returncode, done.stdout, done.stderr), (0, "", ""))

    def allow_of(self, path):
        self.assertTrue(os.path.isfile(path), f"{path} was not written")
        with open(path) as f:
            return json.load(f)["permissions"]["allow"]

    def assert_granted(self, w, path, before, *flags):
        """The file holds `before` first, in order, then exactly the rules allow prints for `flags`."""
        allow = self.allow_of(path)
        self.assertEqual(allow[:len(before)], before)
        self.assertEqual(sorted(set(allow)), sorted(set(before) | set(w.printed(*flags))))

    def make_read_only(self, *paths):
        for path in paths:
            os.chmod(path, 0o555 if os.path.isdir(path) else 0o444)
            self.addCleanup(os.chmod, path, 0o755 if os.path.isdir(path) else 0o644)


class Rewrite(MigrationCase):
    def test_old_sh_rules_get_python_rules_and_the_rest_of_the_file_is_kept(self):
        w = self.world()
        before = [w.rule("bash", "lock.sh"), FOREIGN, w.rule("bash", "graph.sh")]
        write_json(w.repo_file, {"model": "opus", "permissions": {"allow": before, "deny": ["Bash(rm *)"]},
                                 "env": {"A": "1"}})
        self.ok(w.migrate())
        self.assert_granted(w, w.repo_file, before)
        with open(w.repo_file) as f:
            data = json.load(f)
        self.assertEqual((data.get("model"), data.get("env"), data["permissions"].get("deny")),
                         ("opus", {"A": "1"}, ["Bash(rm *)"]))
        self.assertFalse(os.path.exists(w.user_file))

    def test_settings_file_selection(self):
        rows = [
            ("both files hold our rules: both are updated", True, True, "both"),
            ("only the user file holds them: the repo file is not created", False, True, "user"),
            ("neither holds them: the repo file is created", False, False, "repo"),
            ("the user file holds only another plugin's rule: it is not selected", False, "foreign", "repo"),
        ]
        for name, repo_has, user_has, updated in rows:
            with self.subTest(name):
                w = self.world()
                repo_before = [w.rule("bash", "lock.sh")] if repo_has else None
                user_before = {True: [w.rule("python3", "graph.py")], "foreign": [FOREIGN], False: None}[user_has]
                if repo_before:
                    write_json(w.repo_file, {"permissions": {"allow": repo_before}})
                if user_before:
                    write_json(w.user_file, {"permissions": {"allow": user_before}})
                user_bytes = slurp(w.user_file) if user_before else None
                self.ok(w.migrate())
                if updated in ("both", "repo"):
                    self.assert_granted(w, w.repo_file, repo_before or [])
                else:
                    self.assertFalse(os.path.exists(w.repo_file))
                if updated in ("both", "user"):
                    self.assert_granted(w, w.user_file, user_before, "--user")
                elif user_before:
                    self.assertEqual(slurp(w.user_file), user_bytes)
                else:
                    self.assertFalse(os.path.exists(w.user_file))

    def test_idempotent_second_run_changes_no_byte_and_leaves_no_tmp(self):
        w = self.world()
        write_json(w.repo_file, {"permissions": {"allow": [w.rule("bash", "run.sh")]}})
        write_json(w.user_file, {"permissions": {"allow": [w.rule("bash", "pr.sh")]}})
        self.ok(w.migrate())
        first = (stamp(w.repo_file), stamp(w.user_file))
        self.ok(w.migrate())
        self.assertEqual((stamp(w.repo_file), stamp(w.user_file)), first)
        for d in (os.path.dirname(w.repo_file), os.path.dirname(w.user_file)):
            self.assertEqual([n for n in os.listdir(d) if n.endswith(".tmp")], [])


class FlagInference(MigrationCase):
    def test_a_rule_of_one_group_infers_only_that_group(self):
        rows = [("bash", f"{n}.sh", "--with-prs") for n in ("pr", "push", "rebase", "rebases")]
        rows += [("python3", f"{n}.py", "--with-prs") for n in ("pr", "push", "rebase", "rebases")]
        rows += [("bash", "merge.sh", "--with-merge"), ("python3", "merge.py", "--with-merge")]
        rows += [("bash", "run.sh", "--with-run"), ("python3", "run-command.py", "--with-run")]
        rows += [("bash", "serve.sh", "--with-run", " start *"), ("python3", "serve.py", "--with-run", " start *")]
        rows += [("bash", "serve.sh", None, " stop *")]
        for word, file, flag, *tail in rows:
            with self.subTest(f"{word} {file}{tail[0] if tail else ''}"):
                w = self.world()
                # Without a merge.sh the merge group's only rule is merge.py, which the python3 row holds.
                open(os.path.join(w.scripts, "merge.sh"), "w").close()
                before = [w.rule(word, file, *tail)]
                write_json(w.repo_file, {"permissions": {"allow": before}})
                self.ok(w.migrate())
                self.assert_granted(w, w.repo_file, before, *([flag] if flag else []))
                self.assertNotIn("sandbox", json.loads(slurp(w.repo_file)))

    def test_each_file_gets_only_its_own_flags(self):
        w = self.world()
        repo_before = [w.rule("bash", "pr.sh")]
        user_before = [w.rule("python3", "merge.py")]
        write_json(w.repo_file, {"permissions": {"allow": repo_before}})
        write_json(w.user_file, {"permissions": {"allow": user_before}})
        self.ok(w.migrate())
        self.assert_granted(w, w.repo_file, repo_before, "--with-prs")
        self.assert_granted(w, w.user_file, user_before, "--with-merge", "--user")
        for path in (w.repo_file, w.user_file):
            text = slurp(path).decode()
            for host in NETWORK:
                self.assertNotIn(host, text)

    def test_every_rule_allow_adds_for_a_flag_infers_that_flag(self):
        probe = self.world(real=True)
        for flag in ("--with-run", "--with-prs", "--with-merge"):
            added = [r for r in probe.printed(flag) if r not in probe.printed()]
            self.assertTrue(added, flag)
            for rule in added:
                with self.subTest(rule):
                    w = self.world(real=True)
                    write_json(w.repo_file, {"permissions": {"allow": [rule]}})
                    self.ok(w.migrate())
                    self.assert_granted(w, w.repo_file, [rule], flag)


class NotWritable(MigrationCase):
    def test_a_regular_file_in_the_path_exits_3_and_writes_nothing(self):
        w = self.world()
        with open(os.path.join(w.code, ".claude"), "w") as f:
            f.write("not a dir\n")
        done = w.migrate()
        self.assertEqual(slurp(os.path.join(w.code, ".claude")), b"not a dir\n")
        self.assertEqual((done.returncode, done.stdout, done.stderr), (3, w.line() + "\n", ""))
        self.assertFalse(os.path.exists(os.path.join(w.home, ".claude")))

    @unittest.skipIf(IS_ROOT, "root ignores permission bits")
    def test_a_read_only_user_file_exits_3_before_any_write(self):
        w = self.world()
        write_json(w.repo_file, {"permissions": {"allow": [w.rule("bash", "lock.sh")]}})
        write_json(w.user_file, {"permissions": {"allow": [w.rule("bash", "lock.sh")]}})
        before = (slurp(w.repo_file), slurp(w.user_file))
        self.make_read_only(w.user_file, os.path.dirname(w.user_file))
        done = w.migrate()
        self.assertEqual((done.returncode, done.stdout), (3, w.line("--user") + "\n"))
        self.assertEqual((slurp(w.repo_file), slurp(w.user_file)), before)

    @unittest.skipIf(IS_ROOT, "root ignores permission bits")
    def test_a_read_only_file_in_a_writable_directory_exits_3_without_writing(self):
        w = self.world()
        write_json(w.repo_file, {"permissions": {"allow": [w.rule("bash", "lock.sh")]}})
        before = slurp(w.repo_file)
        self.make_read_only(w.repo_file)
        done = w.migrate()
        self.assertEqual((done.returncode, done.stdout, done.stderr), (3, w.line() + "\n", ""))
        self.assertEqual(slurp(w.repo_file), before)

    @unittest.skipIf(IS_ROOT, "root ignores permission bits")
    def test_a_read_only_directory_without_the_file_exits_3_before_allow_runs(self):
        w = self.world()
        os.makedirs(os.path.dirname(w.repo_file))
        self.make_read_only(os.path.dirname(w.repo_file))
        done = w.migrate()
        self.assertEqual((done.returncode, done.stdout, done.stderr), (3, w.line() + "\n", ""))
        self.assertFalse(os.path.exists(w.repo_file))

    def test_a_write_that_fails_past_the_check_exits_3_and_the_rerun_converges(self):
        w = self.world()
        write_json(w.repo_file, {"permissions": {"allow": [w.rule("bash", "lock.sh")]}})
        write_json(w.user_file, {"permissions": {"allow": [w.rule("bash", "lock.sh")]}})
        user_bytes = slurp(w.user_file)
        os.mkdir(w.user_file + ".tmp")
        done = w.migrate()
        self.assertEqual((done.returncode, done.stdout), (3, w.line("--user") + "\n"))
        self.assertIn(f"allow.py: {w.user_file}: cannot write:", done.stderr)
        self.assert_granted(w, w.repo_file, [w.rule("bash", "lock.sh")])
        self.assertEqual(slurp(w.user_file), user_bytes)
        os.rmdir(w.user_file + ".tmp")
        repo_stamp = stamp(w.repo_file)
        self.ok(w.migrate())
        self.assert_granted(w, w.user_file, [w.rule("bash", "lock.sh")], "--user")
        self.assertEqual(stamp(w.repo_file), repo_stamp)

    def test_the_normal_shell_line_is_one_shell_command_with_spaced_paths(self):
        w = self.world(plugin_name="plug in", code_name="co de")
        write_json(w.repo_file, {"permissions": {"allow": [w.rule("bash", "pr.sh")]}})
        write_json(w.user_file, {"permissions": {"allow": [w.rule("bash", "merge.sh")]}})
        os.mkdir(w.repo_file + ".tmp")
        done = w.migrate()
        self.assertEqual(done.returncode, 3, done.stderr)
        lines = done.stdout.splitlines()
        self.assertEqual(len(lines), 2, done.stdout)
        allow = os.path.join(w.scripts, "allow.py")
        self.assertEqual([shlex.split(line[len("normal-shell: "):]) for line in lines],
                         [["python3", allow, "--with-prs", w.code],
                          ["python3", allow, "--with-merge", "--user", w.code]])

    @unittest.skipIf(IS_ROOT, "root ignores permission bits")
    def test_a_rerun_after_the_owner_ran_the_command_needs_no_write_access(self):
        w = self.world()
        write_json(w.repo_file, {"permissions": {"allow": [w.rule("bash", "lock.sh")]}})
        repo_dir = os.path.dirname(w.repo_file)
        os.chmod(repo_dir, 0o555)
        done = w.migrate()
        os.chmod(repo_dir, 0o755)
        self.assertEqual((done.returncode, done.stdout), (3, w.line() + "\n"))
        owner = subprocess.run(shlex.split(done.stdout[len("normal-shell: "):].strip()), env=w.env,
                               capture_output=True, text=True, timeout=TIMEOUT)
        self.assertEqual(owner.returncode, 0, owner.stderr)
        self.make_read_only(w.repo_file, repo_dir)
        self.ok(w.migrate())


class Failures(MigrationCase):
    def test_an_unreadable_selected_file_stops_the_run_before_any_write(self):
        rows = [("not valid JSON", "{not json"),
                ("permissions.allow is a string", json.dumps({"permissions": {"allow": "x"}}))]
        for name, text in rows:
            with self.subTest(name):
                w = self.world()
                write_json(w.repo_file, {"permissions": {"allow": [w.rule("bash", "lock.sh")]}})
                os.makedirs(os.path.dirname(w.user_file))
                with open(w.user_file, "w") as f:
                    f.write(text)
                before = (slurp(w.repo_file), slurp(w.user_file))
                done = w.migrate()
                self.assertNotIn(done.returncode, (0, 3), done.stderr)
                self.assertIn("allow.py", done.stderr)
                self.assertEqual((slurp(w.repo_file), slurp(w.user_file)), before)

    def test_an_unresolvable_code_repo_or_a_missing_script_writes_nothing(self):
        rows = [("state dir outside any git repo", None, None),
                ("no allow script", "allow.py", "allow"),
                ("no code-repo script", "code-repo.py", "code-repo")]
        for name, removed, named in rows:
            with self.subTest(name):
                w = self.world()
                state = w.state
                if removed:
                    os.remove(os.path.join(w.scripts, removed))
                else:
                    state = os.path.join(w.root, "plain")
                    os.mkdir(state)
                done = w.migrate(state)
                self.assertNotEqual(done.returncode, 0)
                self.assertTrue(done.stderr.strip())
                if named:
                    self.assertEqual(done.returncode, 1)
                    self.assertEqual(len(done.stderr.splitlines()), 1, done.stderr)
                    self.assertRegex(done.stderr, rf"\bno {re.escape(named)} script\b")
                self.assertFalse(os.path.exists(os.path.join(w.code, ".claude")))
                self.assertFalse(os.path.exists(os.path.join(w.home, ".claude")))

    def test_wrong_argument_count_exits_2(self):
        w = self.world()
        for args in ((), (w.state, w.state)):
            with self.subTest(len(args)):
                done = subprocess.run([sys.executable, w.migration, *args], env=w.env, capture_output=True,
                                      text=True, timeout=TIMEOUT)
                self.assertEqual(done.returncode, 2)
                self.assertRegex(done.stderr, r"^usage: ")


class Headers(ScratchCase):
    def test_state_version_lists_it_as_required_and_upgrade_plan_as_runnable(self):
        number = int(MIGRATION[:3])
        with open(os.path.join(PLUGIN_ROOT, "templates", "REPO.md")) as f:
            template = int(re.search(r"(?m)^stateVersion:\s*(\d+)", f.read()).group(1))
        self.assertGreaterEqual(template, number)
        repo_md = os.path.join(self.s.factory, "REPO.md")
        with open(repo_md) as f:
            text = f.read()
        with open(repo_md, "w") as f:
            f.write(re.sub(r"(?m)^stateVersion:.*$", f"stateVersion: {number - 1}", text))
        path = os.path.realpath(os.path.join(PLUGIN_ROOT, "migrations", MIGRATION))
        versions = self.s.run("scripts/state-version.py", self.s.factory)
        self.assertIn(f"{path} required", versions.stdout.splitlines())
        plan = self.s.run("scripts/upgrade-plan.py", self.s.factory, self.s.project)
        self.assertIn(f"{path} required", plan.stdout.splitlines())


if __name__ == "__main__":
    unittest.main()

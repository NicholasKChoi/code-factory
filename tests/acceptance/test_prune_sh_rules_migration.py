"""migrations/021-prune-sh-rules.py removes stale bash .sh allow rules from the settings files that hold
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

MIGRATION = "021-prune-sh-rules.py"
COPIED = ("plugin.py", "allow.py", "code-repo.py", "locate.py")
FOREIGN = "Bash(bash /other/plugin/scripts/gone.sh *)"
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
    a state dir whose code-factory.repo names it, and a temp HOME."""

    def __init__(self, case, plugin_name="plugin", code_name="code"):
        self.root = os.path.realpath(tempfile.mkdtemp(prefix="cf-migration-021-"))
        case.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.plugin = os.path.join(self.root, plugin_name)
        os.makedirs(os.path.join(self.plugin, "scripts"))
        os.makedirs(os.path.join(self.plugin, "migrations"))
        shutil.copy(os.path.join(PLUGIN_ROOT, "migrations", MIGRATION), os.path.join(self.plugin, "migrations"))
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

    def git(self, *args):
        subprocess.run(["git", *args], env=self.env, check=True, capture_output=True, timeout=TIMEOUT)

    def rule(self, word, name, tail=" *"):
        return f"Bash({word} {self.scripts}/{name}{tail})"

    def migrate(self, *args):
        return subprocess.run([sys.executable, self.migration, *(args or (self.state,))], cwd=self.root,
                              env=self.env, capture_output=True, text=True, timeout=TIMEOUT)

    def line(self, *flags):
        return " ".join(["normal-shell:", "python3", shlex.quote(os.path.join(self.scripts, "allow.py")),
                         "--prune", *flags, shlex.quote(self.code)])

    def stale(self, name="gone"):
        return self.rule("bash", name + ".sh")


class MigrationCase(unittest.TestCase):
    def world(self, **kw):
        return World(self, **kw)

    def ok(self, done):
        self.assertEqual((done.returncode, done.stdout, done.stderr), (0, "", ""))

    def allow_of(self, path):
        with open(path) as f:
            return json.load(f)["permissions"]["allow"]

    def make_read_only(self, *paths):
        for path in paths:
            os.chmod(path, 0o555 if os.path.isdir(path) else 0o444)
            self.addCleanup(os.chmod, path, 0o755 if os.path.isdir(path) else 0o644)


class Result(MigrationCase):
    def test_only_the_rule_for_a_missing_sh_is_removed_and_a_rerun_changes_nothing(self):
        w = self.world()
        open(os.path.join(w.scripts, "live.sh"), "w").close()
        kept = [w.rule("bash", "live.sh"), w.rule("python3", "gone.py"), FOREIGN, "Read(//f/**)"]
        write_json(w.repo_file, {"model": "opus", "permissions": {"allow": [w.stale(), *kept]}})
        self.ok(w.migrate())
        self.assertEqual(self.allow_of(w.repo_file), kept)
        with open(w.repo_file) as f:
            self.assertEqual(json.load(f)["model"], "opus")
        first = stamp(w.repo_file)
        self.ok(w.migrate())
        self.assertEqual(stamp(w.repo_file), first)
        self.assertEqual([n for n in os.listdir(os.path.dirname(w.repo_file)) if n.endswith(".tmp")], [])

    def test_settings_file_selection(self):
        rows = [
            ("both files hold our rules: both are pruned", True, True, "both"),
            ("only the user file holds them: the repo file is not created", False, True, "user"),
            ("neither holds them: nothing is created", False, False, "none"),
            ("the user file holds only another plugin's stale-looking rule: it is left byte-identical", False,
             "foreign", "none"),
        ]
        for name, repo_has, user_has, pruned in rows:
            with self.subTest(name):
                w = self.world()
                if repo_has:
                    write_json(w.repo_file, {"permissions": {"allow": [w.stale()]}})
                user_rules = {True: [w.stale()], "foreign": [FOREIGN], False: None}[user_has]
                if user_rules:
                    write_json(w.user_file, {"permissions": {"allow": user_rules}})
                user_bytes = slurp(w.user_file)
                self.ok(w.migrate())
                if pruned in ("both",):
                    self.assertEqual(self.allow_of(w.repo_file), [])
                else:
                    self.assertFalse(os.path.exists(w.repo_file))
                if pruned in ("both", "user"):
                    self.assertEqual(self.allow_of(w.user_file), [])
                else:
                    self.assertEqual(slurp(w.user_file), user_bytes)


class NotWritable(MigrationCase):
    @unittest.skipIf(IS_ROOT, "root ignores permission bits")
    def test_a_read_only_file_exits_3_before_any_write(self):
        w = self.world()
        for path in (w.repo_file, w.user_file):
            write_json(path, {"permissions": {"allow": [w.stale()]}})
        before = (slurp(w.repo_file), slurp(w.user_file))
        self.make_read_only(w.user_file, os.path.dirname(w.user_file))
        done = w.migrate()
        self.assertEqual((done.returncode, done.stdout, done.stderr), (3, w.line("--user") + "\n", ""))
        self.assertEqual((slurp(w.repo_file), slurp(w.user_file)), before)

    @unittest.skipIf(IS_ROOT, "root ignores permission bits")
    def test_a_rerun_after_the_owner_ran_the_command_needs_no_write_access(self):
        w = self.world()
        write_json(w.repo_file, {"permissions": {"allow": [w.stale()]}})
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

    @unittest.skipIf(IS_ROOT, "root ignores permission bits")
    def test_a_file_with_nothing_to_prune_needs_no_write_access_beside_a_stale_one(self):
        w = self.world()
        write_json(w.repo_file, {"permissions": {"allow": [w.rule("python3", "lock.py")]}})
        write_json(w.user_file, {"permissions": {"allow": [w.stale()]}})
        self.make_read_only(w.repo_file, os.path.dirname(w.repo_file))
        self.ok(w.migrate())
        self.assertEqual(self.allow_of(w.user_file), [])

    def test_a_failed_write_exits_3_with_one_quoted_line_for_it_and_each_later_file(self):
        w = self.world(plugin_name="plug in", code_name="co de")
        write_json(w.repo_file, {"permissions": {"allow": [w.stale()]}})
        write_json(w.user_file, {"permissions": {"allow": [w.stale()]}})
        user_bytes = slurp(w.user_file)
        # A directory at <file>.tmp fails allow's write even for root, which passes every os.access check.
        os.mkdir(w.repo_file + ".tmp")
        done = w.migrate()
        self.assertEqual(done.returncode, 3, done.stderr)
        self.assertIn(f"allow.py: {w.repo_file}: cannot write: ", done.stderr)
        self.assertEqual(slurp(w.user_file), user_bytes)
        lines = done.stdout.splitlines()
        allow = os.path.join(w.scripts, "allow.py")
        self.assertEqual([shlex.split(line[len("normal-shell: "):]) for line in lines],
                         [["python3", allow, "--prune", w.code], ["python3", allow, "--prune", "--user", w.code]])


class Failures(MigrationCase):
    def test_an_unreadable_selected_file_stops_the_run_before_any_write(self):
        rows = [("not valid JSON", "{not json"),
                ("permissions.allow is a string", json.dumps({"permissions": {"allow": "x"}}))]
        for name, text in rows:
            with self.subTest(name):
                w = self.world()
                write_json(w.repo_file, {"permissions": {"allow": [w.stale()]}})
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
    def test_state_version_lists_it_as_optional_and_upgrade_plan_as_runnable(self):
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
        self.assertIn(f"{path} optional", versions.stdout.splitlines())
        plan = self.s.run("scripts/upgrade-plan.py", self.s.factory, self.s.project)
        self.assertIn(f"{path} optional", plan.stdout.splitlines())


if __name__ == "__main__":
    unittest.main()

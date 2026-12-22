"""`ci-wait.sh` waits on a PR's checks, and with autoMerge.requiredChecks set, on each required name."""
import json
import os
import shutil
import time
import unittest

from fixture import PLUGIN_ROOT, ScratchCase

REPO = "github.com/owner/repo"
CONFIG = 5
NO_CHECKS = "no checks reported on the 'eng-1' branch"

GH_STUB = r'''#!/usr/bin/env python3
import json, os, sys, time
d = os.environ["GH_STUB_DIR"]
with open(os.path.join(d, "calls"), "a") as f:
    f.write(" ".join(sys.argv[1:]) + "\n")
cfg = json.load(open(os.path.join(d, "gh.json")))
if sys.argv[1:3] == ["pr", "checks"]:
    if cfg.get("hang") == ("watch" if "--watch" in sys.argv else "json"):
        with open(os.path.join(d, "pids"), "a") as f:
            f.write(str(os.getpid()) + "\n")
        time.sleep(600)
    if "--watch" in sys.argv:
        sys.stderr.write(cfg.get("watch_err", ""))
        sys.exit(cfg.get("watch", 0))
    if "--json" in sys.argv:
        if cfg.get("json") is None:
            sys.stderr.write(NO_CHECKS + "\n")
            sys.exit(1)
        print(json.dumps(cfg["json"]))
        sys.exit(cfg.get("json_code", 0))
sys.exit(99)
'''.replace("NO_CHECKS", repr(NO_CHECKS))


STUB_REQUIRED = """import os, sys
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "args"), "a") as f:
    f.write(repr(sys.argv[1:]) + "\\n")
code = int(os.environ["STUB_CODE"])
if code:
    sys.exit(code)
print("ci")
"""


def check(name, bucket, workflow=""):
    return {"name": name, "workflow": workflow, "bucket": bucket}


class CiWaitCase(ScratchCase):
    with_state = False

    def setUp(self):
        super().setUp()
        self.stub_dir = os.path.join(self.s.root, "stub")
        os.makedirs(self.stub_dir)
        os.makedirs(self.s.factory)
        path = os.path.join(self.s.root, "bin", "gh")
        with open(path, "w") as f:
            f.write(GH_STUB)
        os.chmod(path, 0o755)

    def required(self, value):
        """Writes the factory's REPO.md with `requiredChecks: <value>` (None: no requiredChecks line)."""
        line = "" if value is None else f"  requiredChecks: {value}\n"
        with open(os.path.join(self.s.factory, "REPO.md"), "w") as f:
            f.write("---\nautoMerge:\n  maxMergeRisk: high\n  requireChecks: true\n" + line
                    + "  method: squash\n---\n")

    def gh(self, **cfg):
        with open(os.path.join(self.stub_dir, "gh.json"), "w") as f:
            json.dump(cfg, f)
        calls = os.path.join(self.stub_dir, "calls")
        if os.path.exists(calls):
            os.remove(calls)

    def calls(self):
        path = os.path.join(self.stub_dir, "calls")
        return open(path).read().splitlines() if os.path.exists(path) else []

    def json_calls(self):
        return [c for c in self.calls() if "--json" in c]

    def wait(self, *args):
        return self.s.run("scripts/ci-wait.sh", *args, env={"GH_STUB_DIR": self.stub_dir})

    def bounded(self, bound="2"):
        return self.wait(REPO, "12", "1", "--factory", self.s.factory, "--bound", bound)


class RequiredNamesTest(CiWaitCase):
    def test_buckets_and_matching(self):
        cases = [
            # name, requiredChecks, watch exit, watch stderr, --json entries (None: no checks), exit
            ("only a passing vercel check", "[ci]", 0, "", [check("vercel", "pass")], 124),
            ("every ci entry pass", "[ci]", 0, "", [check("ci", "pass"), check("ci", "pass")], 0),
            ("ci pending", "[ci]", 0, "", [check("ci", "pending")], 124),
            ("ci fail", "[ci]", 0, "", [check("ci", "fail")], 1),
            ("ci cancel", "[ci]", 0, "", [check("ci", "cancel")], 1),
            ("ci skipping", "[ci]", 0, "", [check("ci", "skipping")], 1),
            ("duplicate ci pass and fail", "[ci]", 0, "", [check("ci", "pass"), check("ci", "fail")], 1),
            ("duplicate ci pass and pending", "[ci]", 0, "", [check("ci", "pass"), check("ci", "pending")], 124),
            ("ci-extra is not ci", "[ci]", 0, "", [check("ci-extra", "pass"), check("lint", "pass", "ci-x")], 124),
            ("workflow ci matches", "[ci]", 0, "", [check("build", "pass", "ci")], 0),
            ("one of two names absent", "[ci, e2e]", 0, "", [check("ci", "pass")], 124),
            ("both names pass", "[ci, e2e]", 0, "", [check("ci", "pass"), check("e2e", "pass", "x")], 0),
            ("watch saw no checks yet, then ci passes", "[ci]", 1, NO_CHECKS + "\n", [check("ci", "pass")], 0),
            ("watch saw no checks, --json too", "[ci]", 1, NO_CHECKS + "\n", None, 124),
        ]
        for name, value, watch, watch_err, entries, code in cases:
            with self.subTest(name):
                self.required(value)
                self.gh(watch=watch, watch_err=watch_err, json=entries, json_code=8 if code == 124 else 0)
                done = self.bounded()
                self.assertEqual(done.returncode, code, done.stdout + done.stderr)
                self.assertTrue(self.json_calls(), self.calls())
                if code == 1:
                    self.assertIn("required check failed: ci", done.stderr)
                if code == 124:
                    missing = "e2e" if "e2e" in value else "ci"
                    self.assertIn(f"required checks absent or pending: {missing}\n", done.stderr)

    def test_failing_watch_ends_the_run_before_any_json_poll(self):
        self.required("[ci]")
        self.gh(watch=1, watch_err="X  ci  1m  https://example.invalid\n", json=[check("ci", "pass")])
        done = self.bounded()
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertEqual(self.json_calls(), [])

    def test_unparsable_json_read_fails_the_run(self):
        self.required("[ci]")
        self.gh(json={"ci": "pass"})
        done = self.bounded()
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn("printed no list of checks", done.stderr)

    def test_bound_ends_a_wait_that_would_keep_polling(self):
        self.required("[ci]")
        self.gh(json=[check("vercel", "pass")])
        start = time.monotonic()
        done = self.bounded("3")
        elapsed = time.monotonic() - start
        self.assertEqual(done.returncode, 124, done.stderr)
        self.assertGreater(len(self.json_calls()), 1, "the wait never polled again")
        self.assertLess(elapsed, 5.5)

    def test_malformed_value_exits_the_config_code_before_any_gh_call(self):
        self.required("ci")
        self.gh(json=[check("ci", "pass")])
        done = self.bounded()
        self.assertEqual(done.returncode, CONFIG, done.stderr)
        self.assertIn("autoMerge.requiredChecks", done.stderr)
        self.assertEqual(self.calls(), [])


class RequiredChecksCallTest(CiWaitCase):
    def scripts_dir(self):
        """A scripts dir holding ci-wait.sh and a stub required-checks.py."""
        d = os.path.join(self.s.root, "scripts-copy")
        os.makedirs(d)
        shutil.copy(os.path.join(PLUGIN_ROOT, "scripts", "ci-wait.sh"), d)
        with open(os.path.join(d, "required-checks.py"), "w") as f:
            f.write(STUB_REQUIRED)
        return d

    def run_copy(self, d, code):
        return self.s.run(os.path.join(d, "ci-wait.sh"), REPO, "12", "1", "--factory", self.s.factory,
                          "--bound", "2", env={"GH_STUB_DIR": self.stub_dir, "STUB_CODE": str(code)})

    def stub_calls(self, d):
        path = os.path.join(d, "args")
        if not os.path.exists(path):
            return []
        with open(path) as f:
            return f.read().splitlines()

    def test_the_names_come_from_one_call_of_the_py_with_the_factory_dir(self):
        d = self.scripts_dir()
        self.gh(json=[check("vercel", "pass")])
        done = self.run_copy(d, 0)
        self.assertEqual(done.returncode, 124, done.stderr)
        self.assertIn("required checks absent or pending: ci", done.stderr)
        self.assertEqual(self.stub_calls(d), [repr([self.s.factory])])

    def test_exit_5_of_the_py_exits_5_before_any_gh_call(self):
        d = self.scripts_dir()
        self.gh(json=[check("ci", "pass")])
        done = self.run_copy(d, CONFIG)
        self.assertEqual(done.returncode, CONFIG, done.stderr)
        self.assertEqual(self.stub_calls(d), [repr([self.s.factory])])
        self.assertEqual(self.calls(), [])


class EmptyListTest(CiWaitCase):
    def test_empty_or_absent_list_is_the_single_watch(self):
        for value in (None, "[]"):
            for watch in (0, 8):
                with self.subTest(value=value, watch=watch):
                    self.required(value)
                    self.gh(watch=watch, json=[])
                    done = self.wait(REPO, "12", "--factory", self.s.factory)
                    self.assertEqual(done.returncode, watch, done.stderr)
                    self.assertEqual(self.calls(), ["pr checks 12 --repo %s --watch --fail-fast --interval 60" % REPO])


class UsageTest(CiWaitCase):
    def test_option_orders_are_accepted(self):
        self.required("[]")
        f = self.s.factory
        for args in ([REPO, "12", "--factory", f],
                     [REPO, "12", "7", "--factory", f],
                     [REPO, "12", "--factory", f, "--bound", "9"],
                     [REPO, "12", "--bound", "9", "--factory", f],
                     [REPO, "12", "7", "--factory", f, "--bound", "9"],
                     [REPO, "12", "7", "--bound", "9", "--factory", f]):
            with self.subTest(args=args):
                self.gh(watch=0)
                done = self.wait(*args)
                self.assertEqual(done.returncode, 0, done.stderr)
                interval = "7" if "7" in args else "60"
                self.assertEqual(self.calls(), [f"pr checks 12 --repo {REPO} --watch --fail-fast --interval {interval}"])

    def test_usage_errors_exit_2_without_calling_gh(self):
        self.required("[]")
        f = self.s.factory
        for name, args in [("no --factory", [REPO, "12"]),
                           ("no --factory with interval", [REPO, "12", "30"]),
                           ("only --bound", [REPO, "12", "--bound", "9"]),
                           ("--factory without a value", [REPO, "12", "--factory"]),
                           ("empty --factory", [REPO, "12", "--factory", ""]),
                           ("--factory twice", [REPO, "12", "--factory", f, "--factory", f]),
                           ("unknown option", [REPO, "12", "--factory", f, "--watch", "1"]),
                           ("positional after options", [REPO, "12", "--factory", f, "30"]),
                           ("too many positionals", [REPO, "12", "30", "4", "--factory", f]),
                           ("empty pr", [REPO, "", "--factory", f]),
                           ("zero interval", [REPO, "12", "0", "--factory", f]),
                           ("non-numeric bound", [REPO, "12", "--factory", f, "--bound", "1m"])]:
            with self.subTest(name):
                self.gh(watch=0)
                done = self.wait(*args)
                self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
                self.assertIn("usage: ci-wait.sh", done.stderr)
                self.assertEqual(self.calls(), [])


if __name__ == "__main__":
    unittest.main()

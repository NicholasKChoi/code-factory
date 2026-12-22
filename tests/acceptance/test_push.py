import json
import os
import shutil
import stat
import time
import unittest

from fixture import ScratchCase

SCRIPT = "scripts/push.py"
SSH_ORIGIN = "git@example.test:owner/repo.git"
GIT_SHIM = """#!/usr/bin/env python3
import json, os, re, sys
argv = sys.argv[1:]
root = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(os.path.dirname(root), "git.log"), "a") as f:
    f.write(json.dumps(argv) + "\\n")
retry = [i for i, a in enumerate(argv) if re.match(r"url\\..*\\.pushInsteadOf=", a)]
if "push" in argv and not retry and os.path.exists(os.path.join(root, "first-ignores-term")):
    import signal, time
    signal.signal(signal.SIGTERM, signal.SIG_IGN)
    time.sleep(60)
if retry:
    if os.path.exists(os.path.join(root, "retry-hangs")):
        os.execvp("sleep", ["sleep", "60"])
    target_file = os.path.join(root, "land-target")
    if os.path.exists(target_file):
        target = open(target_file).read()
        key, value = argv[retry[0]].split("=", 1)
        argv[retry[0]] = "url." + target + ".pushInsteadOf=" + value
os.execv(%r, ["git"] + argv)
"""
TIMEOUT_SHIM = """#!/usr/bin/env bash
printf '%%s\\n' "$*" >> "$(dirname "$0")/timeout.log"
exec %s "$@"
"""


class PushCase(ScratchCase):
    with_state = False

    def setUp(self):
        super().setUp()
        self.bin = os.path.join(self.s.root, "bin")
        self.log = os.path.join(self.s.root, "git.log")
        self.timeout_log = os.path.join(self.bin, "timeout.log")
        self.write_exec("git", GIT_SHIM % shutil.which("git"))
        self.write_exec("timeout", TIMEOUT_SHIM % shutil.which("timeout"))
        self.write_exec("ssh-unreachable", "#!/bin/sh\nexit 255\n")
        self.write_exec("ssh-hang", "#!/bin/sh\nexec sleep 60\n")
        self.s.env["GIT_TERMINAL_PROMPT"] = "0"
        self.s.stub_gh(code=1)

    def write_exec(self, name, text):
        path = os.path.join(self.bin, name)
        with open(path, "w") as f:
            f.write(text)
        os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR)

    def write_flag(self, name, text=""):
        with open(os.path.join(self.bin, name), "w") as f:
            f.write(text)

    def set_origin(self, url):
        self.s.git("remote", "set-url", "origin", url)

    def ssh(self, which):
        self.s.env["GIT_SSH_COMMAND"] = os.path.join(self.bin, which)

    def land_on_origin(self):
        self.write_flag("land-target", self.s.origin)

    def branch(self, name="topic", text="one\n"):
        self.s.git("checkout", "-q", "-b", name)
        return self.s.commit(self.s.code, name + ".txt", text, "work")

    def push(self, *args, **env):
        return self.s.run(SCRIPT, self.s.code, *args, env=env)

    def push_calls(self):
        if not os.path.exists(self.log):
            return []
        with open(self.log) as f:
            calls = [json.loads(line) for line in f]
        return [c for c in calls if "push" in c]

    def retries(self):
        return [c for c in self.push_calls() if any("pushInsteadOf" in a for a in c)]

    def origin_sha(self, ref):
        return self.s.git("rev-parse", ref, cwd=self.s.origin)


class PushTest(PushCase):
    def test_reachable_origin_pushes_once_with_no_retry(self):
        sha = self.branch()
        done = self.push("topic")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len(self.push_calls()), 1)
        self.assertEqual(self.retries(), [])
        self.assertEqual(self.origin_sha("topic"), sha)

    def test_default_timeout_is_30_seconds(self):
        self.branch()
        self.assertEqual(self.push("topic").returncode, 0)
        with open(self.timeout_log) as f:
            self.assertIn(" 30 git ", " " + f.read().splitlines()[0] + " ")

    def test_timeout_variable_overrides_default(self):
        self.branch()
        self.assertEqual(self.push("topic", CODE_FACTORY_PUSH_TIMEOUT="7").returncode, 0)
        with open(self.timeout_log) as f:
            self.assertIn(" 7 git ", " " + f.read().splitlines()[0] + " ")

    def test_unreachable_ssh_retries_over_https_and_lands(self):
        sha = self.branch()
        self.set_origin(SSH_ORIGIN)
        self.ssh("ssh-unreachable")
        self.land_on_origin()
        done = self.push("topic")
        self.assertEqual(done.returncode, 0, done.stderr)
        retries = self.retries()
        self.assertEqual(len(retries), 1)
        self.assertIn(f"url.https://example.test/owner/repo.git.pushInsteadOf={SSH_ORIGIN}",
                      retries[0])
        self.assertIn("credential.helper=!gh auth git-credential", retries[0])
        self.assertEqual(retries[0][-2:], ["origin", "topic"])
        self.assertEqual(self.origin_sha("topic"), sha)
        self.assertEqual(self.s.git("remote", "get-url", "origin"), SSH_ORIGIN)

    def test_https_conversion_forms(self):
        cases = [
            ("git@example.test:owner/repo.git", "https://example.test/owner/repo.git"),
            ("git@example.test:owner/repo", "https://example.test/owner/repo.git"),
            ("ssh://git@example.test/owner/repo.git", "https://example.test/owner/repo.git"),
            ("ssh://git@example.test/owner/repo", "https://example.test/owner/repo.git"),
            ("ssh://git@example.test:2222/owner/repo.git", "https://example.test/owner/repo.git"),
            ("ssh://git@example.test:2222/owner/repo", "https://example.test/owner/repo.git"),
        ]
        self.branch()
        self.ssh("ssh-unreachable")
        for origin, https in cases:
            with self.subTest(origin=origin):
                if os.path.exists(self.log):
                    os.remove(self.log)
                self.set_origin(origin)
                self.push("topic")
                retries = self.retries()
                self.assertEqual(len(retries), 1)
                self.assertIn(f"url.{https}.pushInsteadOf={origin}", retries[0])

    def test_urls_without_an_https_form_are_not_retried(self):
        cases = [
            "git@example.test:repo.git",
            "git@example.test:a/b/c.git",
            "git@example.test:/owner/repo.git",
            "git@example.test:owner/repo.git/extra",
            "ssh://git@example.test/repo",
            "ssh://git@example.test/a/b/c",
            "ssh://git@example.test:port/owner/repo",
            "ssh://example.test/owner/repo",
            "https://example.test/owner/repo.git",
            "svn@example.test:owner/repo.git",
        ]
        self.branch()
        self.ssh("ssh-unreachable")
        for origin in cases:
            with self.subTest(origin=origin):
                if os.path.exists(self.log):
                    os.remove(self.log)
                self.set_origin(origin)
                done = self.push("topic")
                self.assertEqual(done.returncode, 128, done.stderr)
                self.assertEqual(len(self.push_calls()), 1)

    def test_trailing_slash_is_stripped_before_the_retry(self):
        self.branch()
        self.ssh("ssh-unreachable")
        self.set_origin("ssh://git@example.test/owner/repo.git/")
        self.push("topic")
        retries = self.retries()
        self.assertEqual(len(retries), 1)
        self.assertIn("url.https://example.test/owner/repo.git.pushInsteadOf="
                      "ssh://git@example.test/owner/repo.git/", retries[0])

    def test_origin_without_https_form_is_pushed_once(self):
        self.branch()
        missing = os.path.join(self.s.root, "missing.git")
        for origin in ("https://127.0.0.1:1/owner/repo.git", f"file://{missing}", missing):
            with self.subTest(origin=origin):
                if os.path.exists(self.log):
                    os.remove(self.log)
                self.set_origin(origin)
                done = self.push("topic")
                self.assertEqual(done.returncode, 128, done.stderr)
                self.assertEqual(len(self.push_calls()), 1)

    def test_remote_rejection_exits_1_and_is_never_retried(self):
        self.branch()
        self.s.git("push", "-q", "origin", "topic")
        self.s.git("fetch", "-q", "origin")
        self.s.git("commit", "-q", "--amend", "-m", "rewritten")
        before = self.origin_sha("topic")
        self.s.git("config", "--global", f"url.{self.s.origin}.insteadOf", SSH_ORIGIN)
        self.set_origin(SSH_ORIGIN)
        self.ssh("ssh-unreachable")
        self.land_on_origin()
        rejected = {
            "non-fast-forward": ["topic"],
            "failed lease": ["--force-with-lease=topic:" + self.s.git("rev-parse", "main"),
                             "HEAD:refs/heads/topic"],
        }
        for name, args in rejected.items():
            with self.subTest(name):
                if os.path.exists(self.log):
                    os.remove(self.log)
                done = self.push(*args)
                self.assertEqual(done.returncode, 1, done.stderr)
                self.assertEqual(self.retries(), [])
                self.assertEqual(len(self.push_calls()), 1)
                self.assertEqual(self.origin_sha("topic"), before)

    def test_bare_lease_push_lands_on_https_retry(self):
        self.branch()
        self.s.git("push", "-q", "origin", "topic")
        self.s.git("fetch", "-q", "origin")
        old = self.origin_sha("topic")
        self.s.git("commit", "-q", "--amend", "-m", "rewritten")
        new = self.s.git("rev-parse", "HEAD")
        self.assertNotEqual(new, old)
        self.set_origin(SSH_ORIGIN)
        self.ssh("ssh-unreachable")
        self.land_on_origin()
        done = self.push("--force-with-lease=topic", "HEAD:refs/heads/topic")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len(self.retries()), 1)
        self.assertEqual(self.origin_sha("topic"), new)

    def test_timeout_that_is_not_a_whole_number_runs_no_git(self):
        self.branch()
        os.remove(self.log)
        for value in ("0", "-3", "soon", "5\n", "1.5"):
            with self.subTest(value=value):
                done = self.push("topic", CODE_FACTORY_PUSH_TIMEOUT=value)
                self.assertEqual(done.returncode, 2, done.stderr)
                self.assertIn(f"CODE_FACTORY_PUSH_TIMEOUT must be a whole number of seconds, got '{value}'",
                              done.stderr)
                self.assertFalse(os.path.exists(self.log))

    def test_missing_checkout_and_no_arguments_run_no_git(self):
        missing = os.path.join(self.s.root, "nowhere")
        done = self.s.run(SCRIPT, missing, "topic")
        self.assertEqual(done.returncode, 2)
        self.assertIn(f"no checkout at {missing}", done.stderr)
        done = self.s.run(SCRIPT)
        self.assertEqual(done.returncode, 1)
        self.assertIn("usage: push.py <checkout dir>", done.stderr)
        self.assertFalse(os.path.exists(self.log))

    def test_hard_kill_after_timeout_is_status_137_and_retried(self):
        self.branch()
        self.set_origin(SSH_ORIGIN)
        self.write_flag("first-ignores-term")
        self.land_on_origin()
        started = time.monotonic()
        done = self.push("topic", CODE_FACTORY_PUSH_TIMEOUT="1")
        self.assertGreaterEqual(time.monotonic() - started, 5)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len(self.retries()), 1)
        self.assertIn("(status 137); retrying over HTTPS", done.stderr)

    def test_hanging_transport_is_killed_and_retried(self):
        self.branch()
        self.set_origin(SSH_ORIGIN)
        self.ssh("ssh-hang")
        self.write_flag("retry-hangs")
        limit = 2
        started = time.monotonic()
        done = self.push("topic", CODE_FACTORY_PUSH_TIMEOUT=str(limit))
        elapsed = time.monotonic() - started
        self.assertNotEqual(done.returncode, 0)
        self.assertEqual(len(self.retries()), 1)
        self.assertGreaterEqual(elapsed, 2 * limit - 0.5)
        self.assertLess(elapsed, 2 * limit + 3)
        self.assertIn("SSH attempt failed", done.stderr)
        self.assertIn("HTTPS attempt failed", done.stderr)


if __name__ == "__main__":
    unittest.main()

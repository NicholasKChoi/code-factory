import json
import os
import subprocess
import sys
import time
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase

SCRIPT = os.path.join(PLUGIN_ROOT, "scripts", "global-lock.py")
A, B = "a" * 32, "b" * 32
REF = "refs/heads/code-factory-lock"


class GlobalLockTest(ScratchCase):
    """self.s.code is one machine; `other` is a second clone of the same origin."""

    def setUp(self):
        super().setUp()
        self.other = os.path.join(self.s.root, "other")
        self.s.git("clone", "-q", self.s.origin, self.other)

    def call(self, *args, repo=None, **env):
        done = subprocess.run([sys.executable, SCRIPT, args[0], repo or self.s.code, *args[1:]], capture_output=True,
                              text=True, timeout=TIMEOUT, env={**self.s.env, **env})
        return done.returncode, done.stdout.strip(), done.stderr.strip()

    def ok(self, *args, **kw):
        code, out, err = self.call(*args, **kw)
        self.assertEqual((code, err), (0, ""), out)
        return out

    def lost(self, *args, **kw):
        code, out, err = self.call(*args, **kw)
        self.assertEqual((code, err), (3, ""), out)
        return out

    def origin(self, *args):
        return subprocess.run(["git", "-C", self.s.origin, *args], check=True, capture_output=True, text=True).stdout.strip()

    def record(self, name="shop"):
        return json.loads(self.origin("show", "%s:%s.json" % (REF, name)))

    def put(self, name="shop", text=None, **over):
        """Pushes a record as another machine would, from the second clone."""
        record = text if text is not None else json.dumps(dict(self.record(name), **over))
        self.s.git("-C", self.other, "fetch", "-q", "origin", REF)
        self.s.git("-C", self.other, "checkout", "-q", "--detach", "FETCH_HEAD")
        self.s.commit(self.other, name + ".json", record, "put")
        self.s.git("-C", self.other, "push", "-q", "origin", "HEAD:" + REF)

    def test_one_machine_gets_it_and_the_other_is_told_who_has_it(self):
        self.assertRegex(self.ok("acquire", "shop", A, "run", CLAUDE_CODE_REMOTE="true"), r"^ACQUIRED until 20\S+Z$")
        out = self.lost("acquire", "shop", B, "drive", repo=self.other)
        self.assertRegex(out, r"^HELD cloud manager, mode run, until 20\S+Z$")
        self.assertRegex(self.ok("check", "shop", A), r"^HELD until ")
        self.assertTrue(self.lost("check", "shop", B, repo=self.other).startswith("LOST cloud manager"))
        self.assertTrue(self.lost("renew", "shop", B, repo=self.other).startswith("LOST cloud manager"))

    def test_release_frees_it_and_keeps_the_branch(self):
        self.ok("acquire", "shop", A, "run")
        self.assertEqual(self.ok("release", "shop", B, repo=self.other), "RELEASED")
        self.assertEqual(self.record()["owner"], A)
        self.assertEqual(self.ok("release", "shop", A), "RELEASED")
        self.assertEqual(self.record(), {"owner": "", "label": "", "mode": "", "expires": 0})
        self.assertEqual(self.lost("check", "shop", A), "LOST nobody has the lock")
        self.assertEqual(self.lost("renew", "shop", A), "LOST nobody has the lock")
        self.ok("acquire", "shop", B, "drive", repo=self.other)

    def test_release_with_no_branch_makes_none(self):
        self.ok("release", "shop", A)
        self.assertEqual(self.origin("for-each-ref", REF), "")

    def test_a_lapsed_lease_is_lost_at_once_but_taken_only_after_the_grace(self):
        self.ok("acquire", "shop", A, "run")
        self.put(expires=int(time.time()) - 100)
        self.assertEqual(self.lost("check", "shop", A), "LOST the lease ran out")
        self.assertTrue(self.lost("acquire", "shop", B, "drive", repo=self.other).startswith("HELD local manager"))
        self.assertRegex(self.ok("renew", "shop", A), r"^RENEWED until ")
        self.assertGreater(self.record()["expires"], time.time() + 800)
        self.put(expires=int(time.time()) - 200)
        self.ok("acquire", "shop", B, "drive", repo=self.other)
        self.assertEqual(self.record()["owner"], B)

    def test_check_wants_a_minute_left(self):
        self.ok("acquire", "shop", A, "run", CODE_FACTORY_GLOBAL_LEASE="50")
        self.assertEqual(self.lost("check", "shop", A), "LOST the lease ran out")

    def test_force_takes_a_live_lock_and_the_old_holder_finds_out(self):
        self.ok("acquire", "shop", A, "run")
        self.ok("acquire", "shop", B, "drive", "--force", repo=self.other)
        self.assertTrue(self.lost("check", "shop", A).startswith("LOST local manager, mode drive"))
        self.assertTrue(self.lost("renew", "shop", A).startswith("LOST local manager, mode drive"))

    def test_reacquire_updates_the_mode_and_renew_keeps_it(self):
        self.ok("acquire", "shop", A, "run")
        self.ok("acquire", "shop", A, "milestone M3")
        self.ok("renew", "shop", A)
        self.assertEqual(self.record()["mode"], "milestone M3")

    def test_projects_have_their_own_locks_and_status_lists_the_live_ones(self):
        self.ok("acquire", "shop", A, "run")
        self.ok("acquire", "blog", B, "drive", repo=self.other)
        self.ok("acquire", "old", B, "drive")
        self.ok("release", "old", B)
        found = [json.loads(line) for line in self.ok("status").splitlines()]
        self.assertEqual([(r["name"], r["owner"], r["label"], r["mode"]) for r in found],
                         [("blog", B, "local", "drive"), ("shop", A, "local", "run")])
        self.assertEqual(json.loads(self.ok("status", "shop"))["name"], "shop")
        self.assertEqual(self.ok("status", "none"), "")

    def test_managers_that_start_together_get_one_winner(self):
        """Six at once, on the first use of the branch and again on one that exists."""
        for name in ("shop", "blog"):
            running = [subprocess.Popen([sys.executable, SCRIPT, "acquire", self.other if i % 2 else self.s.code, name,
                                         "%032x" % (i + 1), "run"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                        env=self.s.env) for i in range(6)]
            ended = [(p.communicate(timeout=TIMEOUT), p.returncode) for p in running]
            self.assertEqual(sorted(code for _, code in ended), [0, 3, 3, 3, 3, 3], ended)
            winner = [code for _, code in ended].index(0)
            self.assertEqual(self.record(name)["owner"], "%032x" % (winner + 1))

    def test_projects_that_start_together_all_get_their_lock(self):
        running = [subprocess.Popen([sys.executable, SCRIPT, "acquire", self.s.code, "p%d" % i, A, "run"],
                                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=self.s.env) for i in range(3)]
        ended = [(p.communicate(timeout=TIMEOUT), p.returncode) for p in running]
        self.assertEqual([code for _, code in ended], [0, 0, 0], ended)
        self.assertEqual(len(self.ok("status").splitlines()), 3)

    def test_an_unreachable_origin_is_exit_1_for_every_command(self):
        self.ok("acquire", "shop", A, "run")
        os.rename(self.s.origin, self.s.origin + ".gone")
        for args in (("acquire", "shop", A, "run"), ("renew", "shop", A), ("check", "shop", A), ("release", "shop", A),
                     ("status",)):
            with self.subTest(args[0]):
                code, out, err = self.call(*args)
                self.assertEqual((code, out), (1, ""))
                self.assertTrue(err.startswith("global-lock.py: cannot read origin: "), err)

    def test_an_origin_that_refuses_the_push_is_exit_1(self):
        hook = os.path.join(self.s.origin, "hooks", "pre-receive")
        os.makedirs(os.path.dirname(hook), exist_ok=True)
        with open(hook, "w") as f:
            f.write("#!/bin/sh\nexit 1\n")
        os.chmod(hook, 0o755)
        code, out, err = self.call("acquire", "shop", A, "run")
        self.assertEqual((code, out), (1, ""))
        self.assertIn("origin refused the update 5 times", err)

    def test_an_unreadable_record_is_exit_1_and_is_not_overwritten(self):
        self.ok("acquire", "shop", A, "run")
        for text in ("not json", "[]", '{"owner": "x"}'):
            with self.subTest(text):
                self.put(text=text)
                code, out, err = self.call("acquire", "shop", B, "run")
                self.assertEqual((code, out), (1, ""))
                self.assertIn("the record shop.json", err)

    def test_the_checkout_is_left_alone_and_nothing_private_is_pushed(self):
        self.s.git("config", "user.name", "Real Name")
        self.s.git("config", "user.email", "real@example.com")
        hook = os.path.join(self.s.code, ".git", "hooks", "pre-push")
        os.makedirs(os.path.dirname(hook), exist_ok=True)
        with open(hook, "w") as f:
            f.write("#!/bin/sh\nexit 1\n")
        os.chmod(hook, 0o755)
        def state():
            return [self.s.git(*c) for c in (("status", "--porcelain"), ("branch",), ("rev-parse", "HEAD"))]

        before = state()
        self.ok("acquire", "shop", A, "run", CLAUDE_CODE_SESSION_ID="secret-session")
        self.assertEqual(state(), before)
        self.assertEqual(self.origin("log", "--format=%an %ae %cn %ce %s", REF),
                         "code-factory code-factory@users.noreply.github.com code-factory "
                         "code-factory@users.noreply.github.com shop: held [skip ci]")
        self.assertEqual(set(self.record()), {"owner", "label", "mode", "expires"})

    def test_usage_errors(self):
        for args in (("acquire", "shop", A), ("acquire", "../x", A, "run"), ("acquire", "shop", "me", "run"),
                     ("acquire", "shop", A, "a\nb"), ("renew", "shop"), ("frob", "shop", A), ("check", "shop", A, "--force")):
            with self.subTest(args):
                self.assertEqual(self.call(*args)[0], 2)
        self.assertEqual(self.call("status", repo=self.s.root + "/none")[0], 2)
        self.assertEqual(self.call("status", CODE_FACTORY_GLOBAL_LEASE="x")[0], 2)
        self.assertEqual(self.origin("for-each-ref", REF), "")


if __name__ == "__main__":
    unittest.main()

"""lock.py with REPO.md globalLock: true, against two machines (state dirs) that share one origin."""
import json
import os
import subprocess
import sys
import time
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase

LOCK = os.path.join(PLUGIN_ROOT, "scripts", "lock.py")
REF = "refs/heads/code-factory-lock"


class LockGlobalTest(ScratchCase):
    def setUp(self):
        super().setUp()
        self.setting("true")

    def setting(self, value):
        path = os.path.join(self.s.factory, "REPO.md")
        with open(path) as f:
            lines = [line for line in f if not line.startswith("globalLock:")]
        lines.insert(1, "globalLock: %s\n" % value)
        with open(path, "w") as f:
            f.writelines(lines)

    def call(self, *args, session="alice", machine="one", **env):
        env = {**self.s.env, "CLAUDE_CODE_SESSION_ID": session, "XDG_STATE_HOME": os.path.join(self.s.root, machine), **env}
        done = subprocess.run([sys.executable, LOCK, *args], capture_output=True, text=True, timeout=TIMEOUT, env=env)
        return done.returncode, done.stdout.strip(), done.stderr.strip()

    def acquire(self, *args, **kw):
        return self.call("acquire", self.s.project, "run", *args, **kw)

    def files(self, machine="one"):
        folder = os.path.join(self.s.root, machine, "code-factory")
        return [os.path.join(folder, n) for n in os.listdir(folder) if n.startswith("manager-") and n.endswith(".json")]

    def lock(self, **lease):
        """The lock file of machine one, first changed: `lease` over its global fields, `renewedEpoch` over its own."""
        [path] = self.files()
        with open(path) as f:
            lock = json.load(f)
        if lease:
            if "renewedEpoch" in lease:
                lock["renewedEpoch"] = lease.pop("renewedEpoch")
            lock["global"].update(lease)
            with open(path, "w") as f:
                json.dump(lock, f)
        return lock

    def record(self):
        done = subprocess.run(["git", "-C", self.s.origin, "show", REF + ":test.json"], capture_output=True, text=True)
        return json.loads(done.stdout) if done.returncode == 0 else None

    def commits(self):
        return int(subprocess.run(["git", "-C", self.s.origin, "rev-list", "--count", REF], capture_output=True, text=True,
                                  check=True).stdout)

    def wait_for(self, what):
        deadline = time.time() + TIMEOUT
        while not what():
            self.assertLess(time.time(), deadline)
            time.sleep(0.05)

    def test_off_or_absent_never_touches_origin(self):
        self.setting("false")
        self.assertEqual(self.acquire(), (0, "ACQUIRED", ""))
        self.assertEqual(self.acquire(machine="two", session="bob"), (0, "ACQUIRED", ""))
        self.assertNotIn("global", self.lock())
        self.assertIsNone(self.record())

    def test_a_bad_value_is_exit_2_and_takes_nothing(self):
        self.setting("yes")
        code, out, err = self.acquire()
        self.assertEqual((code, out, err), (2, "", "lock.py: REPO.md globalLock must be true or false, got 'yes'"))
        self.assertEqual(self.files(), [])

    def test_two_machines_exclude_each_other_until_release(self):
        self.assertEqual(self.acquire(CLAUDE_CODE_REMOTE="true"), (0, "ACQUIRED", ""))
        code, out, _ = self.acquire(machine="two", session="bob")
        self.assertEqual(code, 3)
        self.assertRegex(out, r"^HELD on another machine: cloud manager, mode run, until ")
        self.assertEqual(self.files("two"), [])
        self.assertEqual(self.record()["owner"], self.lock()["global"]["owner"])
        self.assertNotIn("alice", json.dumps(self.record()))
        self.assertEqual(self.call("release", self.s.project), (0, "RELEASED", ""))
        self.assertEqual(self.acquire(machine="two", session="bob"), (0, "ACQUIRED", ""))

    def test_a_local_holder_refuses_without_a_push(self):
        self.acquire()
        self.assertRegex(self.acquire(session="bob")[1], r"^HELD interactive manager \(owner alice\)")
        self.assertEqual(self.commits(), 1)

    def test_a_fresh_lease_is_kept_and_one_past_half_time_is_renewed(self):
        self.acquire()
        self.acquire()
        self.assertEqual(self.commits(), 1)
        self.lock(until=int(time.time()) + 400)
        self.assertEqual(self.acquire()[0], 0)
        self.assertEqual(self.commits(), 2)
        self.assertGreater(self.lock()["global"]["until"], time.time() + 800)

    def test_an_unreachable_origin_takes_nothing(self):
        os.rename(self.s.origin, self.s.origin + ".gone")
        code, out, err = self.acquire()
        self.assertEqual((code, out), (1, ""))
        self.assertIn("the lock across machines (REPO.md globalLock) could not be taken: global-lock.py: cannot read origin", err)
        self.assertEqual(self.files(), [])

    def test_a_manager_that_died_on_this_machine_does_not_block_the_next(self):
        self.acquire()
        lease = self.lock(renewedEpoch=int(time.time()) - 100)["global"]["owner"]
        self.assertEqual(self.acquire(session="bob"), (0, "ACQUIRED", ""))
        self.assertEqual(self.lock()["global"]["owner"], lease)
        self.assertEqual(self.lock()["owner"], "bob")

    def test_force_takes_the_lease_and_the_old_manager_stops_at_its_next_phase(self):
        self.acquire()
        self.assertEqual(self.acquire("--force", machine="two", session="bob"), (0, "ACQUIRED", ""))
        self.lock(renewed=0)
        self.assertEqual(self.call("renew", "alice")[0], 0)
        self.wait_for(lambda: self.lock()["global"].get("lost"))
        code, out, _ = self.call("phase", self.s.project, "merging")
        self.assertEqual(code, 3)
        self.assertRegex(out, r"^NOT HELD: local manager, mode run, until ")
        self.assertRegex(self.acquire()[1], r"^HELD on another machine: ")

    def test_renew_pushes_in_the_background_only_when_due(self):
        self.acquire()
        self.call("renew", "alice")
        self.lock(renewed=0, tried=int(time.time()))
        self.call("renew", "alice")
        time.sleep(1)
        self.assertEqual(self.commits(), 1)
        self.lock(tried=0, until=int(time.time()) + 100)
        self.call("renew", "alice")
        self.wait_for(lambda: self.lock()["global"]["until"] > time.time() + 800)
        self.assertEqual(self.commits(), 2)

    def test_a_failed_renewal_leaves_the_lease_to_run_out(self):
        self.acquire()
        self.lock(renewed=0)
        os.rename(self.s.origin, self.s.origin + ".gone")
        [path] = self.files()
        lock = self.lock()
        self.assertEqual(self.call("renew-global", self.s.project, lock["global"]["owner"])[0], 0)
        self.assertEqual(self.lock(), lock)
        self.assertEqual(self.call("phase", self.s.project, "x")[0], 0)
        self.lock(until=int(time.time()) - 1)
        self.assertEqual(self.call("phase", self.s.project, "x")[:2], (3, "NOT HELD"))

    def test_a_release_that_cannot_reach_origin_still_releases_here(self):
        self.acquire()
        os.rename(self.s.origin, self.s.origin + ".gone")
        code, out, err = self.call("release", self.s.project)
        self.assertEqual((code, out), (0, "RELEASED"))
        self.assertIn("was not freed and runs out by itself", err)
        self.assertEqual(self.files(), [])

    def test_end_frees_the_lease(self):
        self.acquire()
        self.assertEqual(self.call("end", "alice")[0], 0)
        self.wait_for(lambda: self.record()["owner"] == "")

    def test_a_drive_pass_keeps_the_loops_lock_when_the_lease_is_gone(self):
        loop = {"CODE_FACTORY_LOCK_OWNER": "loop-1"}
        self.assertEqual(self.acquire(**loop)[0], 0)
        self.assertEqual(self.acquire("--force", machine="two", session="bob")[0], 0)
        self.lock(lost="x")
        self.assertRegex(self.acquire(CODE_FACTORY_DRIVE_PASS="1", **loop)[1], r"^HELD on another machine: ")
        self.assertEqual(self.lock()["owner"], "loop-1")

    def test_a_drive_loop_that_cannot_reach_origin_does_not_claim_another_manager_runs(self):
        claude = os.path.join(self.s.root, "bin", "claude")
        os.makedirs(os.path.dirname(claude), exist_ok=True)
        with open(claude, "w") as f:
            f.write("#!/bin/sh\nexit 1\n")
        os.chmod(claude, 0o755)
        os.rename(self.s.origin, self.s.origin + ".gone")
        done = subprocess.run([sys.executable, os.path.join(PLUGIN_ROOT, "scripts", "drive-loop.py"), self.s.project],
                              capture_output=True, text=True, timeout=TIMEOUT, env=self.s.env, cwd=self.s.code)
        self.assertEqual(done.returncode, 1)
        self.assertIn("could not be taken: global-lock.py: cannot read origin", done.stderr)
        self.assertIn("drive-loop.py: cannot take the manager lock for test", done.stderr)
        self.assertNotIn("already running", done.stderr)

    def share_state(self):
        """Turns pushState on, pushes the state, and returns a second clone of it."""
        path = os.path.join(self.s.factory, "REPO.md")
        with open(path) as f:
            lines = [line for line in f if not line.startswith("pushState:")]
        lines.insert(1, "pushState: true\n")
        with open(path, "w") as f:
            f.writelines(lines)
        self.s.git("add", "REPO.md", "projects", cwd=self.s.factory)
        self.s.git("commit", "-q", "-m", "share", cwd=self.s.factory)
        self.s.git("push", "-q", "origin", "code-factory-state", cwd=self.s.factory)
        other = os.path.join(self.s.root, "other")
        self.s.git("clone", "-q", "-b", "code-factory-state", self.s.origin, other, cwd=self.s.root)
        return other

    def push_from(self, other):
        sha = self.s.commit(other, "projects/test/new.md", "x\n", "from the other machine")
        self.s.git("push", "-q", "origin", "code-factory-state", cwd=other)
        return sha

    def test_acquire_brings_the_state_another_machine_pushed(self):
        new = self.push_from(self.share_state())
        self.assertEqual(self.acquire(), (0, "ACQUIRED", ""))
        self.assertEqual(self.s.git("rev-parse", "HEAD", cwd=self.s.factory), new)

    def test_acquire_with_state_that_cannot_be_updated_takes_nothing(self):
        other = self.share_state()
        self.s.commit(self.s.factory, "note.md", "x\n", "mine")
        self.push_from(other)
        code, out, err = self.acquire()
        self.assertEqual((code, out), (1, ""))
        self.assertIn("the state could not be updated from origin: state-sync.py: the state here and on origin", err)
        self.assertEqual(self.files(), [])
        self.assertEqual(self.record()["owner"], "")
        loop = {"CODE_FACTORY_LOCK_OWNER": "loop-1"}
        self.setting("false")
        self.assertEqual(self.acquire(**loop)[0], 0)
        self.setting("true")
        self.assertEqual(self.acquire(CODE_FACTORY_DRIVE_PASS="1", **loop)[0], 1)
        self.assertEqual(self.record()["owner"], self.lock()["global"]["owner"])

    def recheck(self, **kw):
        return self.call("recheck", self.s.project, **kw)

    def test_recheck_with_the_setting_off_is_ok_without_a_lock(self):
        self.setting("false")
        os.rename(self.s.origin, self.s.origin + ".gone")
        self.assertEqual(self.recheck(), (0, "OK", ""))

    def test_recheck_asks_origin_and_keeps_a_fresh_lease_as_it_is(self):
        self.assertEqual(self.recheck(), (3, "NOT HELD", ""))
        self.acquire()
        before = self.lock()
        self.assertEqual(self.recheck(session="a-subagent"), (0, "OK", ""))
        self.assertEqual((self.lock(), self.commits()), (before, 1))

    def test_recheck_after_a_sleep_renews_unless_another_machine_took_over(self):
        self.acquire()
        self.lock(until=int(time.time()) - 3000)
        self.assertEqual(self.recheck(), (0, "OK", ""))
        self.assertGreater(self.lock()["global"]["until"], time.time() + 800)
        self.assertEqual(self.acquire("--force", machine="two", session="bob")[0], 0)
        for until in (3000, -3000):    # check, then renew
            with self.subTest(until):
                self.lock(until=int(time.time()) + until, lost="")
                code, out, _ = self.recheck()
                self.assertEqual(code, 3)
                self.assertRegex(out, r"^NOT HELD: local manager, mode run, until ")
                self.assertEqual(self.call("phase", self.s.project, "x")[:2], (3, out))
        self.assertEqual(self.record()["owner"], self.lock_of("two")["global"]["owner"])

    def lock_of(self, machine):
        [path] = self.files(machine)
        with open(path) as f:
            return json.load(f)

    def test_recheck_with_origin_out_of_reach_is_exit_1_and_loses_nothing(self):
        self.acquire()
        before = self.lock()
        os.rename(self.s.origin, self.s.origin + ".gone")
        code, out, err = self.recheck()
        self.assertEqual((code, out), (1, ""))
        self.assertIn("could not be checked: global-lock.py: cannot read origin", err)
        self.assertEqual(self.lock(), before)

    def script(self, name, *args, **env):
        env = {**self.s.env, "XDG_STATE_HOME": os.path.join(self.s.root, "one"), **env}
        return subprocess.run([sys.executable, os.path.join(PLUGIN_ROOT, "scripts", name), *args], capture_output=True,
                              text=True, timeout=TIMEOUT, env=env)

    def pushed(self, branch):
        return subprocess.run(["git", "-C", self.s.origin, "rev-parse", "-q", "--verify", "refs/heads/" + branch],
                              capture_output=True).returncode == 0

    def test_push_for_a_project_needs_the_lease(self):
        self.acquire()
        self.assertEqual(self.script("push.py", "--project", self.s.project, self.s.code, "HEAD:refs/heads/mine").returncode, 0)
        self.assertTrue(self.pushed("mine"))
        self.assertEqual(self.acquire("--force", machine="two", session="bob")[0], 0)
        done = self.script("push.py", "--project", self.s.project, self.s.code, "HEAD:refs/heads/late")
        self.assertEqual(done.returncode, 3, done.stderr)
        self.assertRegex(done.stderr, r"^push\.py: not pushed: the manager lock is lost: NOT HELD: local manager, .*\n$")
        self.assertFalse(self.pushed("late"))
        self.assertEqual(self.script("push.py", self.s.code, "HEAD:refs/heads/plain").returncode, 0)

    def test_the_design_lane_has_no_lease(self):
        self.assertEqual(self.call("acquire", "--lane", "design", self.s.project, "design-ahead")[0], 0)
        self.assertNotIn("global", self.lock())
        self.assertIsNone(self.record())


if __name__ == "__main__":
    unittest.main()

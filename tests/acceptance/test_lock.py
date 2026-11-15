import glob
import json
import os
import unittest

from fixture import ScratchCase

ALICE = {"CLAUDE_CODE_SESSION_ID": "alice"}
BOB = {"CLAUDE_CODE_SESSION_ID": "bob"}
NOBODY = {"CLAUDE_CODE_SESSION_ID": "", "CODE_FACTORY_LOCK_OWNER": ""}


class LockCase(ScratchCase):
    def lock(self, owner, *args, **extra_env):
        return self.s.run("scripts/lock.sh", *args, env={**owner, **extra_env})

    def acquire(self, owner, mode="build", *flags):
        done = self.lock(owner, "acquire", self.s.project, mode, *flags)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done

    def lock_files(self):
        pattern = os.path.join(self.s.env["XDG_STATE_HOME"], "code-factory", "manager-*.json")
        return glob.glob(pattern)

    def read_lock(self):
        files = self.lock_files()
        self.assertEqual(len(files), 1)
        with open(files[0]) as f:
            return json.load(f)

    def lapse(self):
        data = self.read_lock()
        data["renewedEpoch"] -= 3600
        with open(self.lock_files()[0], "w") as f:
            json.dump(data, f)

    def status(self, *args):
        done = self.lock(ALICE, "status", *args)
        self.assertEqual(done.returncode, 0, done.stderr)
        return [json.loads(line) for line in done.stdout.splitlines()]


class LockTest(LockCase):
    def test_acquire_prints_acquired_and_writes_lock_under_fixture_state(self):
        self.assertEqual(self.lock_files(), [])
        done = self.acquire(ALICE)
        self.assertEqual(done.stdout.strip(), "ACQUIRED")
        self.assertEqual(len(self.lock_files()), 1)
        self.assertEqual(self.read_lock()["owner"], "alice")

    def test_second_owner_is_held_while_lease_is_live(self):
        self.acquire(ALICE)
        done = self.lock(BOB, "acquire", self.s.project, "build")
        self.assertEqual(done.returncode, 3)
        self.assertTrue(done.stdout.startswith("HELD "), done.stdout)
        self.assertEqual(self.read_lock()["owner"], "alice")

    def test_second_owner_acquires_once_lease_lapsed(self):
        self.acquire(ALICE)
        self.lapse()
        done = self.acquire(BOB)
        self.assertEqual(done.stdout.strip(), "ACQUIRED")
        self.assertEqual(self.read_lock()["owner"], "bob")

    def test_force_takes_over_a_live_holder(self):
        self.acquire(ALICE)
        done = self.acquire(BOB, "build", "--force")
        self.assertEqual(done.stdout.strip(), "ACQUIRED")
        self.assertEqual(self.read_lock()["owner"], "bob")

    def test_reacquire_by_holder_updates_mode(self):
        self.acquire(ALICE, "build")
        self.assertEqual(self.read_lock()["mode"], "build")
        self.acquire(ALICE, "review")
        self.assertEqual(self.read_lock()["mode"], "review")

    def test_phase_by_holder_records_phase(self):
        self.acquire(ALICE)
        self.assertEqual(self.read_lock()["phase"], "starting")
        done = self.lock(ALICE, "phase", self.s.project, "reviewing", "tickets")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.read_lock()["phase"], "reviewing tickets")

    def test_phase_by_non_holder_exits_3_and_keeps_phase(self):
        self.acquire(ALICE)
        done = self.lock(BOB, "phase", self.s.project, "hijacked")
        self.assertEqual(done.returncode, 3)
        self.assertTrue(done.stdout.startswith("NOT HELD"), done.stdout)
        self.assertEqual(self.read_lock()["phase"], "starting")

    def test_release_removes_the_holders_lock(self):
        self.acquire(ALICE)
        self.assertEqual(len(self.lock_files()), 1)
        done = self.lock(ALICE, "release", self.s.project)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout.strip(), "RELEASED")
        self.assertEqual(self.lock_files(), [])

    def test_release_by_non_holder_keeps_a_live_lock(self):
        self.acquire(ALICE)
        self.lock(BOB, "release", self.s.project)
        self.assertEqual(self.read_lock()["owner"], "alice")

    def test_release_under_drive_pass_keeps_the_loops_lock(self):
        self.acquire(ALICE)
        done = self.lock(ALICE, "release", self.s.project, CODE_FACTORY_DRIVE_PASS="1")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout.strip(), "RELEASED (kept by the drive loop)")
        self.assertEqual(len(self.lock_files()), 1)

    def test_status_lists_only_live_locks(self):
        self.assertEqual(self.status(), [])
        self.acquire(ALICE)
        self.assertEqual([lock["owner"] for lock in self.status()], ["alice"])
        self.assertEqual([lock["owner"] for lock in self.status(self.s.project)], ["alice"])
        self.lapse()
        self.assertEqual(self.status(), [])
        self.assertEqual(self.status(self.s.project), [])

    def test_renew_by_owner_revives_a_lapsed_lock(self):
        self.acquire(ALICE)
        self.lapse()
        self.assertEqual(self.status(), [])
        done = self.lock(ALICE, "renew", "alice")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual([lock["owner"] for lock in self.status()], ["alice"])

    def test_renew_for_another_owner_leaves_the_lock_lapsed(self):
        self.acquire(ALICE)
        self.lapse()
        self.lock(ALICE, "renew", "bob")
        self.assertEqual(self.status(), [])

    def test_end_drops_only_the_named_owners_locks(self):
        self.acquire(ALICE)
        self.lock(ALICE, "end", "bob")
        self.assertEqual(len(self.lock_files()), 1)
        done = self.lock(ALICE, "end", "alice")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.lock_files(), [])


class LockExitCodeTest(LockCase):
    def test_exit_codes(self):
        project = self.s.project
        cases = [
            ("release of a missing lock", ALICE, ("release", project), 0),
            ("acquire without owner", NOBODY, ("acquire", project, "build"), 2),
            ("phase without owner", NOBODY, ("phase", project, "x"), 2),
            ("release without owner", NOBODY, ("release", project), 2),
            ("acquire without mode", ALICE, ("acquire", project), 2),
            ("phase without text", ALICE, ("phase", project), 2),
            ("renew without owner argument", ALICE, ("renew",), 2),
            ("unknown command", ALICE, ("bogus",), 2),
            ("acquire with an owner", ALICE, ("acquire", project, "build"), 0),
        ]
        for name, owner, args, code in cases:
            with self.subTest(name):
                self.assertEqual(self.lock(owner, *args).returncode, code)
        self.assertEqual(self.read_lock()["owner"], "alice")


if __name__ == "__main__":
    unittest.main()

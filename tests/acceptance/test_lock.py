import glob
import json
import os
import queue
import shlex
import shutil
import signal
import subprocess
import threading
import time
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase

ALICE = {"CLAUDE_CODE_SESSION_ID": "alice"}
BOB = {"CLAUDE_CODE_SESSION_ID": "bob"}
NOBODY = {"CLAUDE_CODE_SESSION_ID": "", "CODE_FACTORY_LOCK_OWNER": ""}
WAITING = "lock.sh: waiting up to "


class Waiter:
    """A background `lock.sh wait` whose stderr is readable line by line while it runs."""

    def __init__(self, proc):
        self.proc = proc
        self.lines = queue.Queue()
        self.reader = threading.Thread(target=self._read, daemon=True)
        self.reader.start()

    def _read(self):
        for line in self.proc.stderr:
            self.lines.put(line)
        self.lines.put(None)

    def stderr_line(self):
        line = self.lines.get(timeout=TIMEOUT)
        if line is None:
            raise AssertionError("lock.sh wait closed stderr, exit %s" % self.proc.wait(TIMEOUT))
        return line

    def finish(self):
        code = self.proc.wait(TIMEOUT)
        stdout = self.proc.stdout.read()
        self.reader.join(TIMEOUT)
        rest = []
        while (line := self.lines.get_nowait()) is not None:
            rest.append(line)
        return code, stdout, "".join(rest)

    def stop(self):
        if self.proc.poll() is None:
            os.killpg(self.proc.pid, signal.SIGKILL)
        self.proc.wait(TIMEOUT)
        self.proc.stdout.close()
        self.proc.stderr.close()


class LockCase(ScratchCase):
    def lock(self, owner, *args, **extra_env):
        return self.s.run("scripts/lock.sh", *args, env={**owner, **extra_env})

    def start_wait(self, owner, *args, **extra_env):
        proc = subprocess.Popen(
            ["bash", os.path.join(PLUGIN_ROOT, "scripts/lock.sh"), "wait", *args],
            cwd=self.s.code, env={**self.s.env, **owner, **extra_env},
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True,
        )
        waiter = Waiter(proc)
        self.addCleanup(waiter.stop)
        return waiter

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
            ("wait without owner", NOBODY, ("wait", project, "build", "0"), 2),
            ("wait without mode", ALICE, ("wait", project), 2),
            ("wait with a non-numeric timeout", ALICE, ("wait", project, "build", "soon"), 2),
            ("wait with a decimal timeout", ALICE, ("wait", project, "build", "1.5"), 2),
            ("wait with a negative timeout", ALICE, ("wait", project, "build", "-1"), 2),
            ("acquire with an owner", ALICE, ("acquire", project, "build"), 0),
        ]
        for name, owner, args, code in cases:
            with self.subTest(name):
                self.assertEqual(self.lock(owner, *args).returncode, code)
        self.assertEqual(self.read_lock()["owner"], "alice")


class LockWaitTest(LockCase):
    def wait_blocked(self, owner=BOB, mode="review", timeout="30", poll="1", **extra_env):
        """Starts a wait against ALICE's live lock and returns once its first attempt was refused."""
        waiter = self.start_wait(owner, self.s.project, mode, timeout,
                                 CODE_FACTORY_LOCK_POLL=poll, **extra_env)
        line = waiter.stderr_line()
        self.assertTrue(line.startswith(WAITING), line)
        self.assertIn("owner alice", line)
        self.assertEqual(self.read_lock()["owner"], "alice")
        return waiter

    def count_attempts(self):
        """Puts a logging `bash` first on PATH; returns a function counting `lock.sh acquire` runs."""
        log = os.path.join(self.s.root, "bash.log")
        spy = os.path.join(self.s.root, "bin", "bash")
        with open(spy, "w") as f:
            f.write('#!/bin/sh\nprintf "%%s\\n" "$*" >> %s\nexec %s "$@"\n'
                    % (shlex.quote(log), shlex.quote(shutil.which("bash"))))
        os.chmod(spy, 0o755)

        def attempts():
            with open(log) as f:
                return sum(1 for line in f if line.split()[1:2] == ["acquire"])
        return attempts

    def test_times_out_on_a_live_holder_without_taking_it(self):
        self.acquire(ALICE)
        before = self.read_lock()
        attempts = self.count_attempts()
        done = self.lock(BOB, "wait", self.s.project, "review", "1", CODE_FACTORY_LOCK_POLL="1")
        self.assertEqual(done.returncode, 3, done.stderr)
        self.assertTrue(done.stdout.startswith("HELD "), done.stdout)
        self.assertIn("owner alice", done.stdout)
        self.assertEqual(self.read_lock(), before)
        self.assertEqual(attempts(), 2)
        self.assertEqual(len(done.stderr.splitlines()), 1, done.stderr)

    def test_acquires_once_the_holder_releases_mid_wait(self):
        self.acquire(ALICE)
        waiter = self.wait_blocked()
        self.assertEqual(self.lock(ALICE, "release", self.s.project).returncode, 0)
        code, stdout, stderr = waiter.finish()
        self.assertEqual((code, stdout), (0, "ACQUIRED\n"), stderr)
        lock = self.read_lock()
        self.assertEqual((lock["owner"], lock["mode"]), ("bob", "review"))

    def test_acquires_once_the_lease_lapses_mid_wait(self):
        self.acquire(ALICE)
        waiter = self.wait_blocked(CODE_FACTORY_LOCK_LEASE="3")
        # Renewed now, so it lapses only by the clock: a waiter whose attempts share the lease clock
        # of its first attempt sees it live for good.
        data = self.read_lock()
        data["renewedEpoch"] = int(time.time())
        with open(self.lock_files()[0], "w") as f:
            json.dump(data, f)
        code, stdout, stderr = waiter.finish()
        self.assertEqual((code, stdout), (0, "ACQUIRED\n"), stderr)
        self.assertEqual(self.read_lock()["owner"], "bob")

    def test_acquires_a_free_lock_on_the_first_attempt(self):
        self.assertEqual(self.lock_files(), [])
        attempts = self.count_attempts()
        done = self.lock(BOB, "wait", self.s.project, "review")
        self.assertEqual((done.returncode, done.stdout, done.stderr), (0, "ACQUIRED\n", ""))
        self.assertEqual(attempts(), 1)
        self.assertEqual(self.read_lock()["owner"], "bob")

    def test_timeout_zero_makes_one_attempt(self):
        self.acquire(ALICE)
        attempts = self.count_attempts()
        done = self.lock(BOB, "wait", self.s.project, "review", "0", CODE_FACTORY_LOCK_POLL="30")
        self.assertEqual(done.returncode, 3, done.stderr)
        self.assertTrue(done.stdout.startswith("HELD "), done.stdout)
        self.assertEqual(attempts(), 1)

    def test_final_attempt_at_the_deadline_acquires(self):
        self.acquire(ALICE)
        waiter = self.wait_blocked(timeout="3", poll="100")
        self.assertEqual(self.lock(ALICE, "release", self.s.project).returncode, 0)
        code, stdout, stderr = waiter.finish()
        self.assertEqual((code, stdout), (0, "ACQUIRED\n"), stderr)

    def test_other_calls_run_while_waiting(self):
        self.acquire(ALICE)
        waiter = self.wait_blocked(timeout="120", poll="60")
        for args in (("status", self.s.project), ("phase", self.s.project, "still here")):
            with self.subTest(args[0]):
                done = subprocess.run(
                    ["bash", os.path.join(PLUGIN_ROOT, "scripts/lock.sh"), *args],
                    cwd=self.s.code, env={**self.s.env, **ALICE}, capture_output=True, text=True,
                    timeout=10,
                )
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertIsNone(waiter.proc.poll())

    def test_other_acquire_exit_stops_the_wait(self):
        os.makedirs(os.path.join(self.s.env["XDG_STATE_HOME"], "code-factory", "manager.mutex"))
        attempts = self.count_attempts()
        done = self.lock(BOB, "wait", self.s.project, "review", "30", CODE_FACTORY_LOCK_POLL="1")
        self.assertEqual(attempts(), 1)
        self.assertNotIn(done.returncode, (0, 3), done.stderr)
        self.assertNotIn("ACQUIRED", done.stdout)
        self.assertIn("manager.mutex", done.stderr)

    def test_holder_reacquires_at_once_with_the_new_mode(self):
        self.acquire(ALICE, "build")
        done = self.lock(ALICE, "wait", self.s.project, "review", "0")
        self.assertEqual((done.returncode, done.stdout), (0, "ACQUIRED\n"), done.stderr)
        self.assertEqual(self.read_lock()["mode"], "review")

    def test_acquire_stderr_reaches_the_caller_on_success(self):
        self.acquire(ALICE)
        self.lapse()
        done = self.lock(ALICE, "wait", self.s.project, "review", "0")
        self.assertEqual((done.returncode, done.stdout), (0, "ACQUIRED\n"), done.stderr)
        self.assertIn("lease lapsed", done.stderr)

    def test_argument_errors_print_the_wait_usage(self):
        project = self.s.project
        for name, args in [
            ("no mode", (project,)),
            ("non-numeric timeout", (project, "build", "soon")),
            ("decimal timeout", (project, "build", "1.5")),
            ("negative timeout", (project, "build", "-1")),
            ("an argument after the timeout", (project, "build", "5", "--force")),
        ]:
            with self.subTest(name):
                done = self.lock(ALICE, "wait", *args)
                self.assertEqual(done.returncode, 2)
                self.assertTrue(done.stderr.startswith("usage: lock.sh wait "), done.stderr)
        self.assertEqual(self.lock_files(), [])

    def test_poll_interval_must_be_a_positive_integer(self):
        for poll in ("0", "0.5", "soon"):
            with self.subTest(poll):
                done = self.lock(ALICE, "wait", self.s.project, "build", "0",
                                 CODE_FACTORY_LOCK_POLL=poll)
                self.assertEqual(done.returncode, 2)
                self.assertIn("CODE_FACTORY_LOCK_POLL", done.stderr)
        self.assertEqual(self.lock_files(), [])

    def test_no_owner_passes_acquires_message_through(self):
        acquire = self.lock(NOBODY, "acquire", self.s.project, "build")
        self.assertTrue(acquire.stderr.startswith("lock.sh: no owner:"), acquire.stderr)
        done = self.lock(NOBODY, "wait", self.s.project, "build", "30")
        self.assertEqual((done.returncode, done.stderr), (2, acquire.stderr))

    def test_drive_owner_writes_a_drive_lock(self):
        done = self.lock(BOB, "wait", self.s.project, "drive", "0",
                         CODE_FACTORY_LOCK_OWNER="loop-1", CODE_FACTORY_DRIVE_PASS="1")
        self.assertEqual((done.returncode, done.stdout), (0, "ACQUIRED\n"), done.stderr)
        lock = self.read_lock()
        self.assertEqual((lock["owner"], lock["kind"]), ("loop-1", "drive"))


if __name__ == "__main__":
    unittest.main()

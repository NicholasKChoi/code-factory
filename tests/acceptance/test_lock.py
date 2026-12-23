import fcntl
import glob
import hashlib
import json
import os
import queue
import shlex
import shutil
import signal
import subprocess
import sys
import threading
import time
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT, Scratch, ScratchCase
from modelcheck import require_history

ALICE = {"CLAUDE_CODE_SESSION_ID": "alice"}
BOB = {"CLAUDE_CODE_SESSION_ID": "bob"}
NOBODY = {"CLAUDE_CODE_SESSION_ID": "", "CODE_FACTORY_LOCK_OWNER": ""}
DRIVE = {"CODE_FACTORY_LOCK_OWNER": "loop-1"}
WAITING = "lock.py: waiting up to "
WAIT_USAGE = "usage: lock.py acquire <PROJECT_DIR> <mode> --wait "


class Waiter:
    """A background `lock.py acquire --wait` whose stderr is readable line by line while it runs."""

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
            raise AssertionError("lock.py closed stderr, exit %s" % self.proc.wait(TIMEOUT))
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
        return self.s.run("scripts/lock.py", *args, env={**owner, **extra_env})

    def start_wait(self, owner, *args, **extra_env):
        proc = subprocess.Popen(
            [sys.executable, os.path.join(PLUGIN_ROOT, "scripts/lock.py"), "acquire", *args],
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

    def yield_path(self):
        key = hashlib.sha1(self.s.project.encode()).hexdigest()[:16]
        return os.path.join(self.s.env["XDG_STATE_HOME"], "code-factory", "drive-%s.yield" % key)

    def yield_requested(self, **extra_env):
        return self.lock(ALICE, "yield-requested", self.s.project, **extra_env).returncode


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


class DesignLaneTest(LockCase):
    def lane(self, owner, cmd, *args, **extra_env):
        return self.lock(owner, cmd, "--lane", "design", self.s.project, *args, **extra_env)

    def lane_file(self):
        key = hashlib.sha1(self.s.project.encode()).hexdigest()[:16]
        return os.path.join(self.s.env["XDG_STATE_HOME"], "code-factory", "manager-%s-design.json" % key)

    def test_lane_and_manager_lock_never_refuse_each_other(self):
        self.acquire(ALICE, "run")
        done = self.lane(BOB, "acquire", "design-ahead M2")
        self.assertEqual((done.returncode, done.stdout), (0, "ACQUIRED\n"), done.stderr)
        with open(self.lane_file()) as f:
            self.assertEqual(json.load(f)["lane"], "design")
        done = self.lock(ALICE, "acquire", self.s.project, "drive")
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_a_second_lane_holder_is_held(self):
        self.lane(BOB, "acquire", "design-ahead M2")
        done = self.lane(ALICE, "acquire", "design-ahead M2")
        self.assertEqual(done.returncode, 3)
        self.assertTrue(done.stdout.startswith("HELD interactive manager (owner bob)"), done.stdout)

    def test_drive_owner_and_drive_pass_cannot_take_the_lane(self):
        for env in (DRIVE, {**BOB, "CODE_FACTORY_DRIVE_PASS": "1"}):
            done = self.lane(env, "acquire", "design-ahead M2")
            self.assertEqual(done.returncode, 2, env)
            self.assertIn("interactive-only", done.stderr)
        self.assertFalse(os.path.exists(self.lane_file()))

    def test_bad_lane_wait_and_subcommand_are_usage_errors(self):
        cases = [
            ("acquire", "--lane", "other", self.s.project, "x"),
            ("renew", "--lane", "design", "bob"),
            ("acquire", "--lane", "design", self.s.project, "x", "--wait"),
        ]
        for args in cases:
            done = self.lock(BOB, *args)
            self.assertEqual(done.returncode, 2, args)
            self.assertTrue(done.stderr.startswith("usage: lock.py"), (args, done.stderr))

    def test_status_phase_release_renew_and_end_on_the_lane(self):
        self.acquire(ALICE, "run")
        self.lane(BOB, "acquire", "design-ahead M2")
        self.assertEqual([lk["owner"] for lk in self.status(self.s.project)], ["alice"])
        self.assertEqual([lk["owner"] for lk in self.status("--lane", "design", self.s.project)], ["bob"])
        self.assertEqual(sorted(lk["owner"] for lk in self.status()), ["alice", "bob"])
        self.assertEqual(self.lane(ALICE, "phase", "x").returncode, 3)
        self.assertEqual(self.lane(BOB, "phase", "1 design").returncode, 0)
        self.assertEqual(self.status("--lane", "design", self.s.project)[0]["phase"], "1 design")
        self.assertEqual(self.status(self.s.project)[0]["phase"], "starting")
        with open(self.lane_file()) as f:
            data = json.load(f)
        data["renewedEpoch"] -= 3600
        with open(self.lane_file(), "w") as f:
            json.dump(data, f)
        self.assertEqual(self.status("--lane", "design", self.s.project), [])
        self.lock(BOB, "renew", "bob")
        self.assertEqual(len(self.status("--lane", "design", self.s.project)), 1)
        self.assertEqual(self.lane(BOB, "release").returncode, 0)
        self.assertFalse(os.path.exists(self.lane_file()))
        self.assertEqual([lk["owner"] for lk in self.status()], ["alice"])
        self.lane(BOB, "acquire", "design-ahead M2")
        self.lock(BOB, "end", "bob")
        self.assertFalse(os.path.exists(self.lane_file()))
        self.assertEqual([lk["owner"] for lk in self.status()], ["alice"])


class LockExitCodeTest(LockCase):
    def test_exit_codes(self):
        project = self.s.project
        # name, owner, arguments, exit code, start of stderr (None: not checked)
        cases = [
            ("release of a missing lock", ALICE, ("release", project), 0, None),
            ("acquire without owner", NOBODY, ("acquire", project, "build"), 2, None),
            ("phase without owner", NOBODY, ("phase", project, "x"), 2, None),
            ("release without owner", NOBODY, ("release", project), 2, None),
            ("acquire without mode", ALICE, ("acquire", project), 2, None),
            ("phase without text", ALICE, ("phase", project), 2, None),
            ("renew without owner argument", ALICE, ("renew",), 2, None),
            ("unknown command", ALICE, ("bogus",), 2, None),
            ("wait is not a subcommand", ALICE, ("wait", project, "build"), 2, None),
            ("--wait without owner", NOBODY, ("acquire", project, "build", "--wait", "0"), 2,
             "lock.py: no owner:"),
            ("--wait alone", ALICE, ("acquire", "--wait"), 2, WAIT_USAGE),
            ("--wait without mode", ALICE, ("acquire", project, "--wait"), 2, WAIT_USAGE),
            ("--force in the mode's place", ALICE, ("acquire", project, "--force", "--wait"), 2,
             WAIT_USAGE),
            ("--wait with an argument after the timeout", ALICE,
             ("acquire", project, "build", "--wait", "5", "x"), 2, WAIT_USAGE),
            ("--wait with a non-numeric timeout", ALICE,
             ("acquire", project, "build", "--wait", "soon"), 2, WAIT_USAGE),
            ("--wait with a decimal timeout", ALICE,
             ("acquire", project, "build", "--wait", "1.5"), 2, WAIT_USAGE),
            ("--wait with a negative timeout", ALICE,
             ("acquire", project, "build", "--wait", "-1"), 2, WAIT_USAGE),
            ("--wait then --force", ALICE,
             ("acquire", project, "build", "--wait", "--force"), 2, WAIT_USAGE),
            ("--force then --wait", ALICE,
             ("acquire", project, "build", "--force", "--wait"), 2, WAIT_USAGE),
            ("acquire with an owner", ALICE, ("acquire", project, "build"), 0, None),
        ]
        for name, owner, args, code, stderr in cases:
            with self.subTest(name):
                done = self.lock(owner, *args)
                self.assertEqual(done.returncode, code)
                if stderr is not None:
                    self.assertTrue(done.stderr.startswith(stderr), done.stderr)
        self.assertEqual(self.read_lock()["owner"], "alice")


class LockWaitTest(LockCase):
    def wait(self, owner, timeout, **extra_env):
        return self.lock(owner, "acquire", self.s.project, "review", "--wait", timeout, **extra_env)

    def wait_blocked(self, owner=BOB, mode="review", timeout="30", poll="1", **extra_env):
        """Starts a wait against DRIVE's live lock and returns once its first attempt was refused."""
        waiter = self.start_wait(owner, self.s.project, mode, "--wait", timeout,
                                 CODE_FACTORY_LOCK_POLL=poll, **extra_env)
        line = waiter.stderr_line()
        self.assertTrue(line.startswith(WAITING), line)
        self.assertIn("owner loop-1", line)
        self.assertEqual(self.read_lock()["owner"], "loop-1")
        return waiter

    def count_attempts(self):
        """Puts a `sitecustomize` on PYTHONPATH that logs every Python process's argv; returns a function
        counting the `lock.py acquire` runs other than the waiter itself."""
        log = os.path.join(self.s.root, "argv.log")
        spy = os.path.join(self.s.root, "spy")
        os.makedirs(spy, exist_ok=True)
        with open(os.path.join(spy, "sitecustomize.py"), "w") as f:
            f.write("import json, sys\nwith open(%r, 'a') as f:\n    f.write(json.dumps(sys.argv) + '\\n')\n"
                    % log)
        open(log, "w").close()
        self.s.env["PYTHONPATH"] = spy

        def attempts():
            with open(log) as f:
                runs = [json.loads(line) for line in f]
            return sum(1 for argv in runs if os.path.basename(argv[0]) == "lock.py"
                       and argv[1:2] == ["acquire"] and "--wait" not in argv)
        return attempts

    def test_times_out_on_a_live_drive_holder_without_taking_it(self):
        self.acquire(DRIVE)
        before = self.read_lock()
        attempts = self.count_attempts()
        done = self.wait(BOB, "1", CODE_FACTORY_LOCK_POLL="1")
        self.assertEqual(done.returncode, 3, done.stderr)
        self.assertTrue(done.stdout.startswith("HELD drive "), done.stdout)
        self.assertIn("owner loop-1", done.stdout)
        self.assertEqual(self.read_lock(), before)
        self.assertEqual(attempts(), 2)
        self.assertEqual(len(done.stderr.splitlines()), 1, done.stderr)

    def test_acquires_once_the_holder_releases_mid_wait(self):
        self.acquire(DRIVE)
        waiter = self.wait_blocked()
        self.assertEqual(self.lock(DRIVE, "release", self.s.project).returncode, 0)
        code, stdout, stderr = waiter.finish()
        self.assertEqual((code, stdout), (0, "ACQUIRED\n"), stderr)
        lock = self.read_lock()
        self.assertEqual((lock["owner"], lock["mode"]), ("bob", "review"))

    def test_acquires_once_the_lease_lapses_mid_wait(self):
        self.acquire(DRIVE)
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
        done = self.lock(BOB, "acquire", self.s.project, "review", "--wait")
        self.assertEqual((done.returncode, done.stdout, done.stderr), (0, "ACQUIRED\n", ""))
        self.assertEqual(attempts(), 1)
        self.assertEqual(self.read_lock()["owner"], "bob")
        self.assertFalse(os.path.exists(self.yield_path()))

    def test_timeout_zero_makes_one_attempt(self):
        self.acquire(DRIVE)
        attempts = self.count_attempts()
        done = self.wait(BOB, "0", CODE_FACTORY_LOCK_POLL="30")
        self.assertEqual(done.returncode, 3, done.stderr)
        self.assertTrue(done.stdout.startswith("HELD "), done.stdout)
        self.assertEqual(attempts(), 1)

    def test_final_attempt_at_the_deadline_acquires(self):
        self.acquire(DRIVE)
        waiter = self.wait_blocked(timeout="2", poll="100")
        self.assertEqual(self.lock(DRIVE, "release", self.s.project).returncode, 0)
        code, stdout, stderr = waiter.finish()
        self.assertEqual((code, stdout), (0, "ACQUIRED\n"), stderr)

    def test_held_at_once_unless_an_interactive_caller_waits_on_a_drive(self):
        for name, holder, waiter_env in [
            ("drive pass waiting on a drive holder", DRIVE, {**BOB, "CODE_FACTORY_DRIVE_PASS": "1"}),
            ("interactive caller waiting on an interactive holder", ALICE, BOB),
        ]:
            with self.subTest(name):
                self.acquire(holder)
                attempts = self.count_attempts()
                waiter = self.start_wait(waiter_env, self.s.project, "review", "--wait", "600",
                                         CODE_FACTORY_LOCK_POLL="1")
                try:
                    try:
                        waiter.proc.wait(5)
                    except subprocess.TimeoutExpired:
                        self.fail("acquire --wait waited on a holder it must not wait for")
                    code, stdout, stderr = waiter.finish()
                    self.assertEqual(code, 3, stderr)
                    self.assertTrue(stdout.startswith("HELD "), stdout)
                    self.assertEqual((attempts(), stderr), (1, ""))
                    self.assertFalse(os.path.exists(self.yield_path()))
                finally:
                    # So a failed row leaves the next one a free lock and no yield request.
                    waiter.stop()
                    self.lock(holder, "release", self.s.project)
                    if os.path.exists(self.yield_path()):
                        os.remove(self.yield_path())

    def assert_yield_cleared(self, waiter, end, expect):
        self.assertEqual(self.yield_requested(), 0)
        end(waiter)
        code, stdout, stderr = waiter.finish()
        self.assertTrue(expect(code), (code, stdout, stderr))
        self.assertFalse(os.path.exists(self.yield_path()))

    def test_yield_request_cleared_after_acquiring(self):
        self.acquire(DRIVE)
        self.assert_yield_cleared(
            self.wait_blocked(), lambda w: self.lock(DRIVE, "release", self.s.project),
            lambda code: code == 0)

    def test_yield_request_cleared_after_timing_out(self):
        self.acquire(DRIVE)
        self.assert_yield_cleared(
            self.wait_blocked(timeout="1", poll="100"), lambda w: None, lambda code: code == 3)

    def test_yield_request_cleared_after_another_acquire_exit(self):
        self.acquire(DRIVE)
        mutex = os.path.join(self.s.env["XDG_STATE_HOME"], "code-factory", "manager.mutex")

        def break_mutex(_):
            os.remove(mutex)
            os.mkdir(mutex)
        self.assert_yield_cleared(self.wait_blocked(), break_mutex, lambda code: code not in (0, 3))

    def test_yield_request_cleared_after_a_signal(self):
        self.acquire(DRIVE)
        for signum, code in ((signal.SIGTERM, 143), (signal.SIGINT, 130), (signal.SIGHUP, 129)):
            with self.subTest(signum.name):
                self.assert_yield_cleared(
                    self.wait_blocked(poll="100"), lambda w: os.kill(w.proc.pid, signum),
                    lambda got: got == code)

    def test_yield_request_lives_for_one_lease_after_its_last_write(self):
        path = self.yield_path()
        for name, age, code in [("missing", None, 3), ("fresh", 0, 0), ("one lease old", 60, 3)]:
            with self.subTest(name):
                if age is not None:
                    with open(path, "w"):
                        pass
                    now = time.time()
                    os.utime(path, (now - age, now - age))
                self.assertEqual(self.yield_requested(), code)

    def test_yield_check_rejects_bad_arguments_and_lease(self):
        os.makedirs(os.path.dirname(self.yield_path()), exist_ok=True)
        with open(self.yield_path(), "w"):
            pass
        # name, arguments, environment, stderr fragment
        cases = [
            ("no project", ("yield-requested",), {}, "usage: lock.py yield-requested"),
            ("extra argument", ("yield-requested", self.s.project, "x"), {},
             "usage: lock.py yield-requested"),
            ("lease zero", ("yield-requested", self.s.project), {"CODE_FACTORY_LOCK_LEASE": "0"},
             "CODE_FACTORY_LOCK_LEASE"),
            ("lease not a number", ("yield-requested", self.s.project),
             {"CODE_FACTORY_LOCK_LEASE": "soon"}, "CODE_FACTORY_LOCK_LEASE"),
        ]
        for name, args, env, fragment in cases:
            with self.subTest(name):
                done = self.lock(ALICE, *args, **env)
                self.assertEqual((done.returncode, done.stdout), (2, ""))
                self.assertIn(fragment, done.stderr)

    def test_sleep_is_capped_at_half_the_lease(self):
        self.acquire(DRIVE)
        lease = {"CODE_FACTORY_LOCK_LEASE": "2"}
        waiter = self.wait_blocked(poll="100", **lease)
        until = time.time() + 3
        while time.time() < until:
            self.assertEqual(self.lock(DRIVE, "renew", "loop-1").returncode, 0)
            time.sleep(0.3)
        self.assertIsNone(waiter.proc.poll())
        self.assertEqual(self.read_lock()["owner"], "loop-1")
        self.assertEqual(self.yield_requested(**lease), 0)

    def test_other_calls_run_while_waiting(self):
        self.acquire(DRIVE)
        waiter = self.wait_blocked(timeout="120", poll="60")
        for args in (("status", self.s.project), ("phase", self.s.project, "still here")):
            with self.subTest(args[0]):
                try:
                    done = subprocess.run(
                        [sys.executable, os.path.join(PLUGIN_ROOT, "scripts/lock.py"), *args],
                        cwd=self.s.code, env={**self.s.env, **DRIVE},
                        capture_output=True, text=True, timeout=10)
                except subprocess.TimeoutExpired:
                    self.fail("lock.py %s blocked behind the waiter" % args[0])
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertIsNone(waiter.proc.poll())

    def test_other_acquire_exit_stops_the_wait(self):
        os.makedirs(os.path.join(self.s.env["XDG_STATE_HOME"], "code-factory", "manager.mutex"))
        attempts = self.count_attempts()
        done = self.wait(BOB, "30", CODE_FACTORY_LOCK_POLL="1")
        self.assertEqual(attempts(), 1)
        self.assertNotIn(done.returncode, (0, 3), done.stderr)
        self.assertNotIn("ACQUIRED", done.stdout)
        self.assertIn("manager.mutex", done.stderr)

    def test_holder_reacquires_at_once_with_the_new_mode(self):
        self.acquire(ALICE, "build")
        done = self.wait(ALICE, "0")
        self.assertEqual((done.returncode, done.stdout), (0, "ACQUIRED\n"), done.stderr)
        self.assertEqual(self.read_lock()["mode"], "review")

    def test_acquire_stderr_reaches_the_caller_on_success(self):
        self.acquire(ALICE)
        self.lapse()
        done = self.wait(ALICE, "0")
        self.assertEqual((done.returncode, done.stdout), (0, "ACQUIRED\n"), done.stderr)
        self.assertIn("lease lapsed", done.stderr)

    def test_poll_interval_must_be_a_positive_integer(self):
        for poll in ("0", "0.5", "soon"):
            with self.subTest(poll):
                done = self.wait(ALICE, "0", CODE_FACTORY_LOCK_POLL=poll)
                self.assertEqual(done.returncode, 2)
                self.assertIn("CODE_FACTORY_LOCK_POLL", done.stderr)
        self.assertEqual(self.lock_files(), [])

    def test_no_owner_passes_acquires_message_through(self):
        acquire = self.lock(NOBODY, "acquire", self.s.project, "build")
        self.assertTrue(acquire.stderr.startswith("lock.py: no owner:"), acquire.stderr)
        done = self.lock(NOBODY, "acquire", self.s.project, "build", "--wait", "30")
        self.assertEqual((done.returncode, done.stderr), (2, acquire.stderr))

    def test_drive_owner_writes_a_drive_lock(self):
        done = self.lock(BOB, "acquire", self.s.project, "drive", "--wait", "0",
                         CODE_FACTORY_LOCK_OWNER="loop-1", CODE_FACTORY_DRIVE_PASS="1")
        self.assertEqual((done.returncode, done.stdout), (0, "ACQUIRED\n"), done.stderr)
        lock = self.read_lock()
        self.assertEqual((lock["owner"], lock["kind"]), ("loop-1", "drive"))


class OldScriptCase(LockCase):
    """Runs the archived lock.sh, from the commit the lock model names, beside the live lock.py."""

    def old_lock(self):
        with open(os.path.join(PLUGIN_ROOT, "tests", "acceptance", "models", "lock.json")) as f:
            commit = json.load(f)["origin"]["commit"]
        require_history(self, PLUGIN_ROOT, commit)
        return os.path.join(Scratch.old_scripts(commit), "scripts", "lock.sh")

    def run_old(self, owner, *args):
        return subprocess.run(["bash", self.old_lock(), *args], cwd=self.s.code, env={**self.s.env, **owner},
                              capture_output=True, text=True, timeout=TIMEOUT)

    def state(self):
        return os.path.join(self.s.env["XDG_STATE_HOME"], "code-factory")


class MixedMutexTest(OldScriptCase):
    def assert_waits_for(self, release):
        """Starts a lock.py acquire while the mutex is held; it must still run two seconds later, and
        end with ACQUIRED once release() has let the mutex go."""
        proc = subprocess.Popen([sys.executable, os.path.join(PLUGIN_ROOT, "scripts", "lock.py"), "acquire",
                                 self.s.project, "build"], cwd=self.s.code, env={**self.s.env, **ALICE},
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)
        self.addCleanup(self.kill_group, proc)
        with self.assertRaises(subprocess.TimeoutExpired, msg="lock.py did not wait for the mutex"):
            proc.wait(2)
        release()
        stdout, stderr = proc.communicate(timeout=TIMEOUT)
        self.assertEqual((proc.returncode, stdout), (0, "ACQUIRED\n"), stderr)

    @staticmethod
    def kill_group(proc):
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        proc.wait(TIMEOUT)
        for stream in (proc.stdout, proc.stderr):
            if stream:
                stream.close()

    def test_lock_py_waits_while_the_old_lock_sh_is_inside_its_critical_section(self):
        old = self.old_lock()
        shims = os.path.join(self.s.root, "shims")
        os.mkdir(shims)
        ready, go = os.path.join(self.s.root, "ready"), os.path.join(self.s.root, "go")
        with open(os.path.join(shims, "python3"), "w") as f:
            f.write('#!/bin/bash\nif [[ $1 == - ]]; then\n  : > %s\n  until [[ -e %s ]]; do sleep 0.05; done\nfi\n'
                    'exec %s "$@"\n' % (shlex.quote(ready), shlex.quote(go), shlex.quote(shutil.which("python3"))))
        os.chmod(os.path.join(shims, "python3"), 0o755)
        holder = subprocess.Popen(["bash", old, "status"], cwd=self.s.code,
                                  env={**self.s.env, **ALICE, "PATH": shims + os.pathsep + self.s.env["PATH"]},
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)
        self.addCleanup(self.kill_group, holder)
        # A holder that never reaches its critical section leaves lock.py free to finish, which fails below.
        deadline = time.time() + TIMEOUT
        while not os.path.exists(ready) and holder.poll() is None and time.time() < deadline:
            time.sleep(0.05)

        def release():
            open(go, "w").close()
            holder.wait(TIMEOUT)
        self.assert_waits_for(release)

    def test_lock_py_waits_while_a_direct_flock_holds_the_mutex(self):
        os.makedirs(self.state(), exist_ok=True)
        fd = os.open(os.path.join(self.state(), "manager.mutex"), os.O_WRONLY | os.O_CREAT, 0o644)
        fcntl.flock(fd, fcntl.LOCK_EX)
        self.assert_waits_for(lambda: os.close(fd))


class OldStateFileTest(OldScriptCase):
    def link(self):
        link = os.path.join(self.s.root, "project-link")
        os.symlink(self.s.project, link)
        return link

    def run_new(self, owner, *args):
        return self.lock(owner, *args)

    def test_a_lock_one_script_writes_is_read_renewed_phased_and_released_by_the_other(self):
        link = self.link()
        for name, write, other in (("sh writes", self.run_old, self.run_new),
                                   ("py writes", self.run_new, self.run_old)):
            with self.subTest(name):
                self.assertEqual(write(ALICE, "acquire", link, "build").stdout, "ACQUIRED\n")
                self.assertEqual(json.loads(other(ALICE, "status", link).stdout)["owner"], "alice")
                self.assertEqual(other(ALICE, "phase", link, "two", "words").returncode, 0)
                self.assertEqual(json.loads(write(ALICE, "status", link).stdout)["phase"], "two words")
                self.lapse()
                self.assertEqual(write(ALICE, "status", link).stdout, "")
                self.assertEqual(other(ALICE, "renew", "alice").returncode, 0)
                self.assertEqual(json.loads(write(ALICE, "status", link).stdout)["owner"], "alice")
                self.assertEqual(other(ALICE, "release", link).stdout, "RELEASED\n")
                self.assertEqual(self.lock_files(), [])

    def test_lock_lane_and_yield_file_names_match_the_old_scripts_for_a_symlinked_project(self):
        link = self.link()
        names = {}
        for name, run in (("sh", self.run_old), ("py", self.run_new)):
            self.assertEqual(run(ALICE, "acquire", link, "build").returncode, 0)
            self.assertEqual(run(ALICE, "acquire", "--lane", "design", link, "design-ahead M2").returncode, 0)
            names[name] = sorted(n for n in os.listdir(self.state()) if n.startswith("manager-"))
            self.assertEqual(run(ALICE, "end", "alice").returncode, 0)
        self.assertEqual(names["py"], names["sh"])
        # The old script keys its yield file as it keys its lock files.
        key = names["sh"][0].removeprefix("manager-").removesuffix("-design.json")
        open(os.path.join(self.state(), "drive-%s.yield" % key), "w").close()
        self.assertEqual(self.run_new(ALICE, "yield-requested", link).returncode, 0)


class BadLeaseTest(OldScriptCase):
    def test_a_non_integer_lease_gives_each_subcommand_the_old_exit_code_and_stdout(self):
        calls = (("acquire", self.s.project, "build"), ("phase", self.s.project, "x"), ("release", self.s.project),
                 ("status", self.s.project), ("renew", "alice"), ("end", "alice"))
        for args in calls:
            with self.subTest(args[0]):
                old = self.run_old({**ALICE, "CODE_FACTORY_LOCK_LEASE": "soon"}, *args)
                new = self.lock(ALICE, *args, CODE_FACTORY_LOCK_LEASE="soon")
                self.assertNotEqual(old.returncode, 0, "the old script no longer rejects the lease")
                self.assertEqual((new.returncode, new.stdout), (old.returncode, old.stdout))
                self.assertIn("CODE_FACTORY_LOCK_LEASE", new.stderr)


CODE_REPO_STUB = """import json, os, sys
with open(os.environ["CODE_REPO_ARGV"], "a") as f:
    f.write(json.dumps(sys.argv[1:]) + "\\n")
if os.environ.get("CODE_REPO_FAIL"):
    print("code-repo stub: boom", file=sys.stderr)
    sys.exit(7)
print("/stub/repo")
"""


class CodeRepoCallTest(LockCase):
    def test_acquire_records_what_code_repo_py_prints_and_stops_with_its_failure(self):
        scripts = os.path.join(self.s.root, "plugin", "scripts")
        os.makedirs(scripts)
        for name in ("lock.py", "plugin.py"):
            shutil.copy(os.path.join(PLUGIN_ROOT, "scripts", name), scripts)
        with open(os.path.join(scripts, "code-repo.py"), "w") as f:
            f.write(CODE_REPO_STUB)
        argv_log = os.path.join(self.s.root, "code-repo-argv")
        env = {**ALICE, "CODE_REPO_ARGV": argv_log}

        def acquire(**extra):
            return self.s.run(os.path.join(scripts, "lock.py"), "acquire", self.s.project, "build",
                              env={**env, **extra})
        failed = acquire(CODE_REPO_FAIL="1")
        self.assertEqual((failed.returncode, failed.stdout), (7, ""))
        self.assertIn("code-repo stub: boom", failed.stderr)
        self.assertEqual(self.lock_files(), [])
        done = acquire()
        self.assertEqual((done.returncode, done.stdout), (0, "ACQUIRED\n"), done.stderr)
        self.assertEqual(self.read_lock()["repo"], "/stub/repo")
        with open(argv_log) as f:
            self.assertEqual([json.loads(line) for line in f], [[self.s.project]] * 2)


if __name__ == "__main__":
    unittest.main()

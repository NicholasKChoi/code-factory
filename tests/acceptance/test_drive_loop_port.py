"""drive-loop.py beside the archived drive-loop.sh it replaced: the two exclude each other through the
project flock and agree on reset-time waits, signals, and session settings; and the loop's own seams
(renewer, restart, the commands it no longer runs)."""
import fcntl
import glob
import importlib.util
import json
import os
import signal
import subprocess
import sys
import time
import unittest

from drive_loop_stubs import (DRIVER_STUB, OPEN_PR, RELEASE_LOCK, archived_plugin, discovery_off, launcher, plugin_copy,
                              start, state_file, stub_env)
from fixture import PLUGIN_ROOT, TIMEOUT, Scratch
from modelcheck import load_model, require_history
from test_drive_loop import (CHANGED, FAILED, UNCHANGED, PassDriverTest, calls, classified, driver_out, flag_value,
                             limit_step, loop_pids, set_pass_driver)

LIVE_LOOP = os.path.join(PLUGIN_ROOT, "scripts", "drive-loop.py")
ORIGIN = load_model(os.path.join(PLUGIN_ROOT, "tests", "acceptance", "models", "drive-loop.json")).origin_commit
LIVE_LOCK = os.path.join(PLUGIN_ROOT, "scripts", "lock.py")

# Stands in for sleep on the archived shell loop's PATH: records every wait but the lock renewer's
# 20 s and returns at once (the launcher's SLEEPS does the same for the Python loop).
SH_SLEEP = """#!/usr/bin/env bash
[[ $1 == 20 ]] && exec /bin/sleep "$@"
echo "$1" >> "$SLEEPS"
"""


def scratch(case):
    s = Scratch()
    case.addCleanup(s.cleanup)
    return s


def archived(case, s):
    """The archived drive-loop.sh at the model's origin commit, in a plugin root of its own."""
    require_history(case, PLUGIN_ROOT, ORIGIN)
    return archived_plugin(s, ORIGIN)


def put(path, text):
    with open(path, "w") as f:
        f.write(text)
    os.chmod(path, 0o755)


def interpreter(loop):
    return ["bash" if loop.endswith(".sh") else sys.executable, loop]


def flock_free(s):
    with open(state_file(s, "lock"), "a") as f:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            return False
    return True


def manager(s):
    done = subprocess.run([sys.executable, LIVE_LOCK, "status", s.project], env=s.env, capture_output=True,
                          text=True, timeout=TIMEOUT)
    return done.stdout.strip()


def background(case, s, loop, steps, flags=(), **env):
    """Starts `loop` on a stubbed claude in its own process group; the cleanup kills the group and checks
    it is gone."""
    proc = subprocess.Popen([*interpreter(loop), *flags, s.project], cwd=s.code, env=stub_env(s, steps, **env),
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)

    def stop():
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        proc.communicate(timeout=TIMEOUT)
        if proc.poll() is None:
            raise AssertionError("the loop is still running")
    case.addCleanup(stop)
    return proc


def await_session(case, s, count=1):
    """Waits until `count` stub sessions have started."""
    deadline = time.monotonic() + TIMEOUT
    while time.monotonic() < deadline:
        if len(calls(s)) >= count:
            return
        time.sleep(0.05)
    case.fail("no stub session started")


def run_to_end(s, loop, steps, flags=(), **env):
    return subprocess.run([*interpreter(loop), *flags, s.project], cwd=s.code, env=stub_env(s, steps, **env),
                          capture_output=True, text=True, timeout=TIMEOUT)


class ResolveTest(unittest.TestCase):
    def test_drive_loop_resolves_to_its_py_and_no_shell_script_is_left(self):
        sys.path.insert(0, os.path.join(PLUGIN_ROOT, "scripts"))
        self.addCleanup(sys.path.remove, os.path.join(PLUGIN_ROOT, "scripts"))
        import plugin
        self.assertEqual(plugin.script_cmd("drive-loop", "p"), [sys.executable, LIVE_LOOP, "p"])
        self.assertEqual(glob.glob(os.path.join(PLUGIN_ROOT, "scripts", "*.sh")), [])


class MixedRunTest(unittest.TestCase):
    """A running loop of either form holds the project flock against the other form."""

    def test_each_form_refuses_while_the_other_holds_the_flock(self):
        # name, the loop holding the flock, the loop started beside it
        for name, holder, second in [("sh holds, py starts", "sh", "py"), ("py holds, sh starts", "py", "sh")]:
            for flags, code, out, err in [
                ((), 1, "", "loop already running for test\n"),
                (("--from-answer",), 0, "loop already running for test; queued one more pass\n", ""),
            ]:
                with self.subTest(name, flags=flags):
                    s = scratch(self)
                    loops = {"sh": archived(self, s), "py": LIVE_LOOP}
                    steps = [{**CHANGED, "pause": 3}, UNCHANGED]
                    first = background(self, s, loops[holder], steps)
                    await_session(self, s)
                    self.assertFalse(flock_free(s), "the first loop holds its flock")
                    done = subprocess.run([*interpreter(loops[second]), *flags, s.project], cwd=s.code,
                                          env=stub_env(s, steps), capture_output=True, text=True, timeout=TIMEOUT)
                    self.assertEqual((done.returncode, done.stdout, done.stderr), (code, out, err))
                    self.assertEqual(os.path.exists(state_file(s, "rerun")), bool(flags))
                    self.assertEqual(len(calls(s)), 1, "the second loop started no session")
                    first.communicate(timeout=TIMEOUT)
                    self.assertTrue(flock_free(s))


class SignalTest(unittest.TestCase):
    """A signal to the loop during a session leaves both locks free, as it did for the shell loop."""

    def outcome(self, impl, signum):
        s = scratch(self)
        loop = archived(self, s) if impl == "sh" else LIVE_LOOP
        proc = background(self, s, loop, [{**CHANGED, "pause": 2}, UNCHANGED])
        await_session(self, s)
        self.assertFalse(flock_free(s))
        self.assertTrue(manager(s), "the loop holds the manager lock during the session")
        os.kill(proc.pid, signum)
        proc.communicate(timeout=TIMEOUT)
        return proc.returncode, flock_free(s), manager(s)

    def test_each_signal_during_a_session(self):
        for signum in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
            with self.subTest(signal=signum.name):
                shell = self.outcome("sh", signum)
                port = self.outcome("py", signum)
                self.assertEqual(port[1:], (True, ""), "both locks are free")
                self.assertEqual(port, shell)


def utc(t):
    return time.gmtime(t)


MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def twelve(t, minutes=False):
    hour = t.tm_hour % 12 or 12
    return "%d%s%s" % (hour, ":30" if minutes else "", "am" if t.tm_hour < 12 else "pm")


WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def reset_rows(now):
    """name, the text after `resets `, whether the loop parses it (else it waits the hour fallback), and for
    a text the loop deliberately reads differently from the shell loop, True."""
    ahead, later, today = utc(now + 3 * 3600), utc(now + 5 * 3600), utc(now)
    day = "%s %d" % (MONTHS[today.tm_mon - 1], today.tm_mday)
    earlier = utc(now - 2 * 3600)
    past = twelve(earlier) if earlier.tm_mday == today.tm_mday else "12am"
    at, hhmm = twelve(ahead), "%02d00" % ahead.tm_hour
    weekday = WEEKDAYS[today.tm_wday][:3]
    # A date with no time means midnight, so it is two days out to stay clear of the hour fallback.
    soon = utc(now + 2 * 86400)
    month_day = "%d/%d" % (today.tm_mon, today.tm_mday)
    iso = time.strftime("%Y-%m-%d", today)

    def zoned(offset):
        return twelve(utc(now + (3 + offset) * 3600))

    return [
        ("12-hour time", twelve(ahead), True),
        ("time with minutes", twelve(later, minutes=True), True),
        ("month-day time without a comma", "%s %s" % (day, twelve(ahead)), True),
        ("month-day time with a comma", "%s, %s" % (day, twelve(ahead)), False),
        ("month-day year with no space after the comma", "%s,%d %s" % (day, today.tm_year, twelve(ahead)), False),
        ("time with a parenthesized zone", "%s (America/Los_Angeles)" % twelve(ahead), True),
        ("unparseable text", "soon", False),
        ("time already past today", past, True),
        ("weekday", "%s %s" % (weekday, at), True),
        ("full weekday after the time", "%s %s" % (at, WEEKDAYS[(today.tm_wday + 3) % 7]), True),
        ("weekday with a comma", "%s, %s" % (weekday, at), True),
        ("weekday already past today", "%s %s" % (weekday, past), True),
        ("weekday with HHMM", "%s %s" % (weekday, hhmm), True),
        ("today", "today %s" % at, True),
        ("today already past", "today %s" % past, True),
        ("tomorrow", "tomorrow %s" % at, True),
        ("relative word after the time", "%s tomorrow" % at, True),
        ("yesterday", "yesterday %s" % at, True),
        ("HHMM", hhmm, True),
        ("HHMM before a relative word", "%s tomorrow" % hhmm, True),
        ("month/day before the time", "%s %s" % (month_day, at), True),
        ("month/day after the time", "%s %s" % (at, month_day), True),
        ("month/day alone", "%d/%d" % (soon.tm_mon, soon.tm_mday), True),
        ("year-month-day before the time", "%s %s" % (iso, at), True),
        ("year-month-day after the time", "%s %s" % (at, iso), True),
        ("year-month-day alone", time.strftime("%Y-%m-%d", soon), True),
        ("year-month-day before HHMM", "%s %s" % (iso, hhmm), True),
        ("year-month-day after HHMM", "%s %s" % (hhmm, iso), True),
        ("month/day after HHMM", "%s %s" % (hhmm, month_day), True),
        ("UTC", "%s UTC" % at, True),
        ("EST", "%s EST" % zoned(-5), True),
        ("lowercase zone", "%s pst" % zoned(-8), True),
        ("month-day time with a zone", "%s %s PDT" % (day, zoned(-7)), True),
        ("weekday with a zone", "%s %s CDT" % (weekday, zoned(-5)), True),
        ("relative word with a zone", "tomorrow %s MST" % zoned(-7), True),
        ("HHMM with a zone", "%s GMT" % hhmm, True),
        ("24-hour time", "%02d:30" % later.tm_hour, True),
        ("month-day after the time", "%s %s" % (at, day), True),
        ("month-day alone", "%s %d" % (MONTHS[soon.tm_mon - 1], soon.tm_mday), True),
        ("full month name", "%s %d %s" % (time.strftime("%B", today), today.tm_mday, at), True),
        ("dotted meridian", "%s.%s." % (at[:-1], at[-1]), True),
        # Next year, so a dropped year gives another instant.
        ("month-day with a year", "Jan 5 %d %s" % (today.tm_year + 1, at), True),
        ("month-day with a year after a comma", "Jan 5, %d %s" % (today.tm_year + 1, at), True),
        ("hour 25", "25:00", False),
        ("month 13", "13/1 3pm", False),
        ("month 0", "0/1 3pm", False),
        ("day 32", "12/32 3pm", False),
        ("HHMM of 2575", "2575", False),
        ("HHMM with minutes past 59", "2275", False),
        ("a word that names no month", "foo 3 3pm", False),
        ("a word date -d does not read as a zone", "%s XYZ" % at, False),
        ("a zone outside the set", "%s CET" % twelve(utc(now + 5 * 3600)), False, True),
        ("a zone with no time", "%s %d UTC" % (MONTHS[soon.tm_mon - 1], soon.tm_mday), False, True),
        ("bare digits before a weekday", "15 Mon", False, True),
        ("year zero", "0000-01-01 3pm UTC", False, True),
    ]


class LimitResetTest(unittest.TestCase):
    """A usage-limit pass waits for the reset its stream's text gives; both forms wait the same."""

    FALLBACK = 3600 + 120

    def wait(self, impl, text, tz="UTC"):
        s = scratch(self)
        sleeps = os.path.join(s.root, "sleeps")
        if impl == "sh":
            loop = archived(self, s)
            put(os.path.join(s.root, "bin", "sleep"), SH_SLEEP)
        else:
            loop = launcher(LIVE_LOOP, s.root)
        step = {**FAILED, "result_text": "You've hit your limit · resets " + text}
        done = run_to_end(s, loop, [step, UNCHANGED], TZ=tz, SLEEPS=sleeps, CODE_FACTORY_DRIVE_MAX="1",
                          CODE_FACTORY_DRIVE_LIMIT_WAIT="1000000")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len(calls(s)), 2, "the limit pass was redone once")
        with open(done.stdout.splitlines()[-1]) as f:
            log = f.read()
        self.assertIn(" pass 1 hit the usage limit; paused until ", log)
        with open(sleeps) as f:
            [wait] = [int(v) for v in f.read().split()]
        return wait

    def test_reset_text_waits(self):
        for name, text, parsed, *diverges in reset_rows(time.time()):
            with self.subTest(name, text=text):
                began = time.time()
                shell = self.wait("sh", text)
                port = self.wait("py", text)
                between = time.time() - began
                if parsed:
                    self.assertGreater(abs(port - self.FALLBACK), 60, "a parsed reset is not the hour fallback")
                else:
                    self.assertLessEqual(abs(port - self.FALLBACK), between + 2, "the hour fallback")
                if name in ("time already past today", "weekday already past today", "today already past"):
                    self.assertGreater(port, 12 * 3600, "a past time rolls over a day")
                    self.assertLessEqual(port, 1000000, "the configured cap")
                if diverges:
                    self.assertGreater(abs(shell - self.FALLBACK), between + 2, "date -d reads this text")
                else:
                    # The shell loop hands sleep a negative wait for a reset long past; the loop sleeps 0.
                    self.assertLessEqual(abs(port - max(shell, 0)), between + 2)

    def test_the_zone_table_is_the_ten_names_at_fixed_offsets(self):
        spec = importlib.util.spec_from_file_location("drive_loop_zones", LIVE_LOOP)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.assertEqual(module.ZONE_HOURS, {"utc": 0, "gmt": 0, "est": -5, "edt": -4, "cst": -6, "cdt": -5,
                                             "mst": -7, "mdt": -6, "pst": -8, "pdt": -7})

    def test_a_zone_word_moves_the_wait_by_its_offset_in_either_case(self):
        began = time.time()
        at = twelve(utc(began + 3 * 3600))
        base, upper, lower = [self.wait("py", "%s %s" % (at, zone)) for zone in ("UTC", "PST", "pst")]
        between = time.time() - began
        self.assertLessEqual(abs((upper - base) % 86400 - 8 * 3600), between + 2, "PST is 8 hours behind UTC")
        self.assertLessEqual(abs(lower - upper), between + 2, "the zone word's case is ignored")

    def test_a_reset_without_a_zone_is_local_time_and_a_named_zone_is_not(self):
        began = time.time()
        local = utc(began - 12 * 3600 + 3 * 3600)
        for name, text in [("local time", twelve(local)),
                           ("local weekday", "%s %s" % (WEEKDAYS[local.tm_wday], twelve(local))),
                           ("named zone", "%s UTC" % twelve(utc(began + 3 * 3600)))]:
            with self.subTest(name, text=text):
                start = time.time()
                shell, port = [self.wait(impl, text, tz="Etc/GMT+12") for impl in ("sh", "py")]
                between = time.time() - start
                self.assertGreater(abs(port - self.FALLBACK), 60, "a parsed reset is not the hour fallback")
                self.assertLessEqual(abs(port - shell), between + 2)

    def test_a_reset_more_than_a_day_past_sleeps_zero(self):
        self.assertEqual(self.wait("py", "2020-01-01 3pm"), 0)


class SettingsParityTest(unittest.TestCase):
    """A session's flags and --settings value match the shell loop's for the same plugin list."""

    def session(self, impl, plugins):
        s = scratch(self)
        loop = archived(self, s) if impl == "sh" else LIVE_LOOP
        root = os.path.dirname(os.path.dirname(loop))
        done = run_to_end(s, loop, [UNCHANGED], STUB_PLUGINS=plugins)
        self.assertEqual(done.returncode, 0, done.stderr)
        [call] = calls(s)
        settings = json.loads(flag_value(call["argv"], "--settings"))
        argv = [a.replace(root, "<plugin>") for a in call["argv"]]
        argv[argv.index("--settings") + 1] = "<settings>"
        hooks = json.dumps(settings["hooks"]).replace(root, "<plugin>")
        return argv, settings.get("enabledPlugins"), json.loads(hooks)

    def test_both_forms_pass_the_same_session_flags(self):
        ours = {"id": "code-factory@x", "enabled": True}
        for name, plugins in [
            ("installed with a foreign plugin", [ours, {"id": "foreign@m", "enabled": True}]),
            ("plugin dir, no other plugin", []),
        ]:
            with self.subTest(name):
                shell = self.session("sh", json.dumps(plugins))
                port = self.session("py", json.dumps(plugins))
                self.assertEqual([h["command"].split("/")[-1] for h in port[2]["PreToolUse"][0]["hooks"]],
                                 ["agent-cap-guard.py", "agent-foreground-guard.py", "agent-phase.py"])
                self.assertEqual(port, shell)


# Stands in for lock.py: records its argv in LOCK_CALLS, then runs the real lock.py at REAL_LOCK_PY.
LOCK_RECORDER = """#!/usr/bin/env python3
import json, os, sys
with open(os.environ["LOCK_CALLS"], "a") as f:
    f.write(json.dumps(sys.argv[1:]) + "\\n")
os.execv(sys.executable, [sys.executable, os.environ["REAL_LOCK_PY"], *sys.argv[1:]])
"""


def hidden_lock(s):
    """A copy of the real lock.py and the scripts it needs, outside any plugin copy."""
    hidden = os.path.join(s.root, "hidden")
    os.makedirs(hidden)
    for name in ("lock.py", "plugin.py", "code-repo.py"):
        with open(os.path.join(PLUGIN_ROOT, "scripts", name)) as src:
            put(os.path.join(hidden, name), src.read())
    return os.path.join(hidden, "lock.py")


class RenewerTest(unittest.TestCase):
    """The renewer renews the loop's lock through whichever lock.py is there, and ends with the loop."""

    def test_renews_reach_a_lock_replaced_mid_run(self):
        s = scratch(self)
        root = plugin_copy(s)
        self.addCleanup(lambda: [os.kill(pid, signal.SIGKILL) for pid in loop_pids(root)])
        calls_file, renew_sleeps = os.path.join(s.root, "lock-calls.jsonl"), os.path.join(s.root, "renew-sleeps")
        step = {**CHANGED, "write": {os.path.join(root, "scripts", "lock.py"): LOCK_RECORDER}, "pause": 2}
        done = start(s, [step, UNCHANGED], plugin=root, FAST_RENEW="1", RENEW_SLEEPS=renew_sleeps,
                     LOCK_CALLS=calls_file, REAL_LOCK_PY=hidden_lock(s))
        self.assertEqual(done.returncode, 0, done.stderr)
        owner = calls(s)[0]["lock_owner"]
        self.assertRegex(owner, r"^drive-")
        with open(calls_file) as f:
            recorded = [json.loads(line) for line in f]
        renews = [c for c in recorded if c[0] == "renew"]
        self.assertGreaterEqual(len(renews), 2, recorded)
        self.assertEqual({tuple(c) for c in renews}, {("renew", owner)})
        with open(renew_sleeps) as f:
            self.assertEqual(set(f.read().split()), {"20"})
        self.assertEqual(loop_pids(root), [], "no process of the loop is left")
        self.assertTrue(flock_free(s))
        self.assertEqual(manager(s), "")


class SessionDescriptorTest(unittest.TestCase):
    """No session holds a descriptor on the loop's lock file or the discovery lock file."""

    def test_sessions_hold_no_lock_descriptor(self):
        s = scratch(self)
        done = start(s, [CHANGED, UNCHANGED], due=("standalone",))
        self.assertEqual(done.returncode, 0, done.stderr)
        sessions = calls(s)
        self.assertEqual(len(sessions), 2, "a discover session and a pass")
        self.assertEqual([(c["lock_fds"], c["dlock_fds"]) for c in sessions], [(0, 0), (0, 0)])
        self.assertEqual(manager(s), "", "the loop's own release released")


# Stands in for drive-loop.py at a restart: records its argv, its own path, and whether the project's
# flock and manager lock are free as it starts.
RESTART_PROBE = """#!/usr/bin/env python3
import fcntl, json, os, subprocess, sys
with open(os.environ["STUB_LOCK"], "a") as f:
    try:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        flock = "free"
    except OSError:
        flock = "held"
status = subprocess.run([sys.executable, os.environ["REAL_LOCK_PY"], "status", os.environ["STUB_PROJECT"]],
                        capture_output=True, text=True).stdout
with open(os.environ["RESTART_CALLS"], "a") as f:
    f.write(json.dumps({"argv": sys.argv[1:], "file": os.path.abspath(__file__), "flock": flock,
                        "manager": status}) + "\\n")
"""


class RestartTest(unittest.TestCase):
    """An answer queued as the loop ends starts the same loop file again with both locks free."""

    def test_restart(self):
        # loop flags, whether an answer is queued at the end
        for flags, queued in [((), True), (("--lean",), True), ((), False)]:
            with self.subTest(flags=flags, queued=queued):
                s = scratch(self)
                with open(os.path.join(s.project, "checkpoint.json"), "w") as f:
                    f.write(OPEN_PR)
                root = plugin_copy(s)
                own = os.path.join(root, "scripts", "drive-loop.py")
                real = hidden_lock(s)
                if queued:
                    put(os.path.join(root, "scripts", "lock.py"), RELEASE_LOCK)
                restarts = os.path.join(s.root, "restart-calls.jsonl")
                step = {**UNCHANGED, "write": {own: RESTART_PROBE}}
                done = run_to_end(s, own, [step], flags, REAL_LOCK_PY=real, RESTART_CALLS=restarts)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(len(calls(s)), 1)
                if not queued:
                    self.assertFalse(os.path.exists(restarts), "the loop ran once")
                    continue
                self.assertTrue(os.path.exists(restarts), "the loop started again")
                with open(restarts) as f:
                    self.assertEqual([json.loads(line) for line in f],
                                     [{"argv": [*flags, s.project], "file": own, "flock": "free", "manager": ""}])


class LogNameTest(unittest.TestCase):
    def test_no_free_log_name_names_the_loop(self):
        s = scratch(self)
        stamp = "20261118-090000"
        reports = os.path.join(s.project, "reports")
        os.makedirs(reports)
        for name in ["drive-%s.md" % stamp] + ["drive-%s_%02d.md" % (stamp, n) for n in range(1, 100)]:
            open(os.path.join(reports, name), "w").close()
        done = start(s, [UNCHANGED], FROZEN_STAMP=stamp)
        self.assertEqual(calls(s), [])
        self.assertEqual(done.returncode, 1)
        self.assertEqual(done.stderr.splitlines(),
                         ["drive-loop.py: no free log name for %s under %s/reports" % (stamp, s.project)])
        self.assertEqual(manager(s), "", "the exit released the manager lock")


# A command the loop once ran: called at all, it records its name and fails.
FORBIDDEN = """#!/usr/bin/env bash
echo "$(basename "$0") $*" >> "$FORBIDDEN_CALLS"
exit 1
"""
REPLACED = ("date", "sleep", "flock", "sha1sum", "hostname", "awk", "sed", "mktemp", "mv", "ln", "gh")


class NoShellCommandsTest(unittest.TestCase):
    """The loop runs none of the commands its shell form needed."""

    def test_a_full_run_without_them(self):
        s = scratch(self)
        for name in REPLACED:
            put(os.path.join(s.root, "bin", name), FORBIDDEN)
        put(os.path.join(s.root, "bin", "systemctl"), "#!/usr/bin/env bash\nexit 0\n")
        root = plugin_copy(s)
        with open(os.path.join(root, "scripts", "run-pass.py"), "w") as f:
            f.write(DRIVER_STUB)
        set_pass_driver(s, "script")
        s.add_row(id="ENG-001", title="t", milestone="none", risk="low", status="ready")
        discovery_off(s)
        driver = [
            {"stdout": driver_out("error", "0.4", "", "usage-limit", "unknown"), "exit": 1},
            {"exit": 2},
            {"stdout": driver_out("needs-manager", reason="r"), "exit": 10},
            {"stdout": driver_out()},
        ]
        steps_file = os.path.join(s.root, "driver-steps.json")
        with open(steps_file, "w") as f:
            json.dump(driver, f)
        forbidden = os.path.join(s.root, "forbidden")
        done = run_to_end(s, os.path.join(root, "scripts", "drive-loop.py"), [CHANGED],
                          FORBIDDEN_CALLS=forbidden, CODE_FACTORY_DRIVE_LIMIT_WAIT="1",
                          DRIVER_STEPS=steps_file, DRIVER_COUNTER=os.path.join(s.root, "driver-counter"),
                          DRIVER_CALLS=os.path.join(s.root, "driver-calls.jsonl"), DRIVER_LOCK=state_file(s, "lock"))
        self.assertFalse(os.path.exists(forbidden), open(forbidden).read() if os.path.exists(forbidden) else "")
        self.assertEqual(done.returncode, 0, done.stderr)
        with open(done.stdout.splitlines()[-1]) as f:
            lines = [line[6:] for line in f.read().splitlines() if line[:2].isdigit()]
        self.assertIn("pass 1 hit the usage limit; paused until", " ".join(lines))
        passes = [line.split(" total=")[0] for line in lines if line.startswith("pass ") and ": " in line]
        self.assertEqual(passes, ["pass 1: error changed=no", "pass 1: error changed=no", "pass 2: ok changed=yes",
                                  "pass 3: ok changed=no"])
        self.assertEqual(lines[-1], "ended")
        self.assertEqual(classified(done.stdout.splitlines()[-1])["class"], "nochange")


class LauncherSeamTest(unittest.TestCase):
    def test_the_launcher_patches_are_what_skip_the_usage_limit_wait(self):
        def run(**env):
            s = scratch(self)
            s.add_row(id="ENG-001", title="t", milestone="none", risk="low", status="ready")
            set_pass_driver(s, "script")
            steps = [limit_step("unknown"), {"stdout": driver_out(cost="0.1")}]
            return s, PassDriverTest.drive(self, s, steps, CODE_FACTORY_DRIVE_MAX="1",
                                           SLEEPS=os.path.join(s.root, "sleeps"), **env)

        s, (code, lines, _) = run()
        self.assertEqual(code, 0, lines)
        self.assertTrue(os.path.exists(os.path.join(s.root, "sleeps")))
        with open(os.path.join(s.root, "sleeps")) as f:
            self.assertGreaterEqual(int(f.read().split()[0]), 3700)
        with self.assertRaises(subprocess.TimeoutExpired):
            run(DRIVE_LOOP_LAUNCHER="off")


if __name__ == "__main__":
    unittest.main()

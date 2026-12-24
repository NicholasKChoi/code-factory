import hashlib
import importlib.util
import os
import shutil
import subprocess
import sys
import time
import unittest
from unittest import mock

from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase

SCRIPT = os.path.join(PLUGIN_ROOT, "scripts", "drive-end.py")
KEYS = ["end", "class", "reason", "passes", "cost", "new", "notify", "pauses"]
BOARD = """# Board

next: Q20

## Q10: below the mark
### Answer

## Q12: open at the mark
kind: decision

### Answer

## Q11: answered above the mark
kind: decision

### Answer
yes

## Q13: queued and unanswered
queued: yes

### Answer

## Q14: queued but answered
queued: yes

### Answer
done
"""
MARK = "10:00 board: Q11 {board}"
PASS_NO = "10:01 pass 1: ok changed=no total=0.1 s"
PASS_YES = "10:01 pass 1: ok changed=yes total=0.1 s"
STOPPED = "10:09 stopped: pass failed (error); answers are still waiting"
CAP = "10:09 stopped at the 20-pass cap"
YIELD = "10:09 stopped before pass 3: an interactive session is waiting for the manager lock"
# The line drive-loop.py writes when a script it calls is gone (test_drive_loop.py PluginUpdateTest).
UPDATED = ("10:09 plugin-updated: next.sh is missing from /plugin/scripts; the loop ends and starts again "
           "from its drive request")
WAIT = "10:09 pass 2 not run: next.sh pick wait (every ticket waits on an answer)"
DRAINED = "10:09 pass 2 not run: next.sh pick drained (nothing low risk left)"
PAUSE = "10:05 pass 1 hit the usage limit; paused until 12:30"
CAP_PAUSE = "10:05 usage cap before pass 2: five_hour at 93% of 90%; paused until 12:30"
ENDED = ["10:10 total cost: 1.92", "10:10 ended"]


def load_module():
    spec = importlib.util.spec_from_file_location("drive_end", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class DriveEndCase(ScratchCase):
    def setUp(self):
        super().setUp()
        self.reports = os.path.join(self.s.project, "reports")
        os.makedirs(self.reports)
        self.board = os.path.join(self.s.project, "QUESTIONS.md")
        self.write(self.board, BOARD)
        self.count = 0

    @staticmethod
    def write(path, text):
        with open(path, "w") as f:
            f.write(text)

    def log(self, lines, mark=True, age=0, board=None):
        self.count += 1
        path = os.path.join(self.reports, "drive-20261101-1000%02d.md" % self.count)
        head = [MARK.format(board=board or self.board)] if mark is True else []
        self.write(path, "\n".join(head + ["# drive loop: test", ""] + lines) + "\n")
        old = time.time() - age
        os.utime(path, (old, old))
        return path

    def classify(self, path, *extra, env=None):
        return subprocess.run([sys.executable, SCRIPT, "classify", path, *extra], capture_output=True,
                              text=True, timeout=TIMEOUT, env={**self.s.env, **(env or {})})

    def fields(self, path, *extra, env=None):
        done = self.classify(path, *extra, env=env)
        self.assertEqual(done.returncode, 0, done.stderr)
        return dict(line.split(": ", 1) for line in done.stdout.splitlines())

    def digest(self):
        with open(self.board, "rb") as f:
            return hashlib.sha1(f.read()).hexdigest()

    def hold_lock(self, owner):
        done = self.s.run("scripts/lock.py", "acquire", self.s.project, "drive",
                          env={"CODE_FACTORY_LOCK_OWNER": owner})
        self.assertEqual(done.stdout.strip(), "ACQUIRED", done.stderr)

    def broken_mutex(self):
        """Makes every lock call that takes the mutex fail: manager.mutex becomes a directory."""
        path = os.path.join(self.s.env["XDG_STATE_HOME"], "code-factory", "manager.mutex")
        if os.path.isfile(path):
            os.remove(path)
        os.makedirs(path)

    def plugin_copy(self, lock_sh, timeout=None):
        """A copy of the script and bot/ with a stub lock.py that appends a line to self.lock_calls
        on each call, then runs the shell text lock_sh; returns the copied script's path."""
        plugin = os.path.join(self.s.root, "plugin")
        os.makedirs(os.path.join(plugin, "scripts"))
        shutil.copytree(os.path.join(PLUGIN_ROOT, "bot"), os.path.join(plugin, "bot"),
                        ignore=shutil.ignore_patterns("tests", "__pycache__"))
        for name in ("mdtable.py", "plugin.py"):
            shutil.copy(os.path.join(PLUGIN_ROOT, "scripts", name), os.path.join(plugin, "scripts"))
        with open(SCRIPT) as f:
            text = f.read()
        if timeout is not None:
            self.assertIn("LOCK_TIMEOUT = 30", text)
            text = text.replace("LOCK_TIMEOUT = 30", "LOCK_TIMEOUT = %s" % timeout)
        copy = os.path.join(plugin, "scripts", "drive-end.py")
        self.write(copy, text)
        self.lock_calls = os.path.join(self.s.root, "lock-calls")
        self.write(os.path.join(plugin, "scripts", "lock.py"),
                   "import os, sys\nwith open(%r, 'a') as f:\n    f.write(' '.join(sys.argv[1:]) + '\\n')\n"
                   "os.execvp('bash', ['bash', '-c', %r])\n" % (self.lock_calls, lock_sh))
        return copy

    def calls_of_lock(self):
        if not os.path.exists(self.lock_calls):
            return []
        with open(self.lock_calls) as f:
            return f.read().splitlines()


def load_module_at(case, path):
    modules, search_path = dict(sys.modules), list(sys.path)
    case.addCleanup(restore_imports, modules, search_path)
    sys.modules.pop("plugin", None)  # else the copy reuses another dir's resolver
    spec = importlib.util.spec_from_file_location("drive_end_copy", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def restore_imports(modules, search_path):
    sys.modules.clear()
    sys.modules.update(modules)
    sys.path[:] = search_path


class ClassifyTest(DriveEndCase):
    def test_prints_the_eight_keys_in_order_one_line_each(self):
        for lines in ([PASS_YES, STOPPED, *ENDED], [PAUSE], [], [PASS_NO, "10:02 pass 2: ok changed=no"]):
            with self.subTest(lines):
                done = self.classify(self.log(lines))
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual([line.split(": ", 1)[0] for line in done.stdout.splitlines()], KEYS)

    def test_class_and_reason_come_from_the_matching_line(self):
        rows = [
            ("stop", [PASS_YES, STOPPED, *ENDED], "stop", STOPPED[6:]),
            ("cap is not stop", [PASS_YES, CAP, *ENDED], "cap", CAP[6:]),
            ("yield is not stop", [YIELD, *ENDED], "yield", YIELD[6:]),
            ("yield beats cap", [CAP, YIELD, *ENDED], "yield", YIELD[6:]),
            ("plugin update is a yield", [PASS_YES, UPDATED, *ENDED], "yield", UPDATED[6:]),
            ("wait", [WAIT, *ENDED], "wait", "every ticket waits on an answer"),
            ("drained", [DRAINED, *ENDED], "drained", "nothing low risk left"),
            ("nochange", [PASS_NO, *ENDED], "nochange", "-"),
            ("none", [PASS_YES, *ENDED], "none", "-"),
            ("empty log body", [*ENDED], "none", "-"),
            ("wait with no reason", ["10:09 pass 2 not run: next.sh pick wait ()", *ENDED], "wait", "-"),
            ("wait from next.py", [WAIT.replace("next.sh", "next.py"), *ENDED], "wait",
             "every ticket waits on an answer"),
            ("drained from next.py", [DRAINED.replace("next.sh", "next.py"), *ENDED], "drained",
             "nothing low risk left"),
            ("pause in the loop's own shape", [PASS_NO, PAUSE], "pause", PAUSE[6:]),
            ("usage cap pause", [PASS_NO, CAP_PAUSE], "pause", CAP_PAUSE[6:]),
            ("pause then passes", [PASS_YES, PAUSE, "10:30 pass 1: ok changed=yes total=0.2 s"], "pause",
             PAUSE[6:]),
        ]
        for name, lines, cls, reason in rows:
            with self.subTest(name):
                got = self.fields(self.log(lines))
                self.assertEqual((got["class"], got["reason"]), (cls, reason))

    def test_a_log_names_callees_in_either_spelling_with_one_outcome(self):
        # name, log lines with {ext} for the callee's extension, class
        for name, lines, cls in [
            ("plugin update", [PASS_YES, "10:09 plugin-updated: next.{ext} is missing from /p/scripts; the loop "
                                         "ends and starts again from its drive request"], "yield"),
            ("wait pick", ["10:09 pass 2 not run: next.{ext} pick wait (every ticket waits)"], "wait"),
            ("drained pick", ["10:09 pass 2 not run: next.{ext} pick drained (nothing low risk left)"], "drained"),
            ("proxy stop", [PASS_YES, "10:09 stopped: pass failed (error): the sandbox proxy refused the model API "
                                      "connection; from a normal shell, run python3 /p/scripts/allow.{ext} "
                                      "--with-network /r; answers are still waiting"], "stop"),
            ("forced-pick stop", [PASS_NO, "10:09 stopped: two passes in a row changed nothing despite next.{ext} "
                                           "pick run"], "stop"),
            ("discovery issue", ["10:00 issue: discovery.{ext} due exited 2; discovery skipped", PASS_NO], "nochange"),
        ]:
            with self.subTest(name):
                got = {ext: self.fields(self.log([line.format(ext=ext) for line in lines] + ENDED))
                       for ext in ("sh", "py")}
                self.assertEqual(got["sh"]["class"], cls)
                self.assertEqual(got["py"], {k: v.replace(".sh", ".py") for k, v in got["sh"].items()})

    def test_the_last_line_of_a_kind_decides(self):
        first, last = "10:05 stopped: first reason", "10:09 stopped: last reason"
        got = self.fields(self.log([first, last, *ENDED]))
        self.assertEqual((got["class"], got["reason"]), ("stop", last[6:]))
        got = self.fields(self.log([PASS_NO, "10:02 pass 2: ok changed=yes total=0.2 s", *ENDED]))
        self.assertEqual(got["class"], "none")
        got = self.fields(self.log([PASS_YES, "10:02 pass 2: ok changed=no total=0.2 s", *ENDED]))
        self.assertEqual(got["class"], "nochange")

    def test_pause_needs_a_running_log_whose_last_non_pass_line_is_a_pause(self):
        lines = [PASS_YES, PAUSE, "10:30 pass 1: ok changed=yes total=0.2 s"]
        running = self.fields(self.log(lines))
        self.assertEqual((running["end"], running["class"]), ("running", "pause"))
        ended = self.fields(self.log([*lines, *ENDED]))
        self.assertEqual((ended["end"], ended["class"]), ("ended", "none"))
        later = self.fields(self.log([*lines, "10:31 issue: something"]))
        self.assertEqual(later["class"], "none")
        stale = self.fields(self.log(lines, age=500))
        self.assertEqual((stale["end"], stale["class"]), ("interrupted", "none"))

    def test_a_limited_pass_that_changed_nothing_is_a_pause_while_running(self):
        lines = [PASS_NO, "10:02 cap: something", PAUSE]
        running = self.fields(self.log(lines))
        self.assertEqual((running["end"], running["class"], running["notify"]), ("running", "pause", "yes"))
        self.assertEqual(running["reason"], PAUSE[6:])
        after = self.fields(self.log([*lines, "10:30 pass 2: ok changed=no total=0.2 s"]))
        self.assertEqual(after["class"], "pause")
        ended = self.fields(self.log([*lines, *ENDED]))
        self.assertEqual((ended["end"], ended["class"]), ("ended", "nochange"))

    def test_counts_and_cost(self):
        lines = [PASS_YES, "10:02 pass 2 hit the usage limit; paused until 11:00", WAIT,
                 "10:03 pass 3: ok changed=yes total=0.2 s", "10:04 pass 3 hit the usage limit; paused until 11:30",
                 CAP_PAUSE, "10:05 total cost: 0.5", "10:06 total cost: 0.75"]
        got = self.fields(self.log(lines))
        self.assertEqual((got["passes"], got["pauses"], got["cost"]), ("2", "3", "0.75"))
        self.assertEqual(self.fields(self.log([PASS_YES]))["cost"], "-")


class EndTest(DriveEndCase):
    def end_of(self, **kwargs):
        return self.fields(self.log([PASS_YES], **kwargs))["end"]

    def test_end_states(self):
        ended = self.fields(self.log([PASS_YES, *ENDED], age=500))["end"]
        self.assertEqual(ended, "ended")
        self.assertEqual(self.end_of(), "running")
        self.assertEqual(self.end_of(age=500), "interrupted")

    def test_a_live_drive_lock_keeps_an_old_log_running(self):
        self.hold_lock("drive-host-1-2")
        self.assertEqual(self.end_of(age=500), "running")

    def test_an_interactive_lock_does_not_keep_an_old_log_running(self):
        self.hold_lock("session-abc")
        self.assertEqual(self.end_of(age=500), "interrupted")

    def test_lock_failure_is_an_error_never_interrupted(self):
        self.broken_mutex()
        done = self.classify(self.log([PASS_YES], age=500))
        self.assertEqual(done.returncode, 1)
        self.assertNotIn("interrupted", done.stdout)
        self.assertTrue(done.stderr.startswith("drive-end.py: lock.py status "), done.stderr)

    def test_a_lock_call_that_does_not_return_in_time_is_an_error_never_interrupted(self):
        script = self.plugin_copy("sleep 30", timeout=1)
        started = time.time()
        done = subprocess.run([sys.executable, script, "classify", self.log([PASS_YES], age=500)],
                              capture_output=True, text=True, timeout=TIMEOUT, env=self.s.env)
        self.assertLess(time.time() - started, 20)
        self.assertEqual((done.returncode, done.stdout), (1, ""))
        self.assertTrue(done.stderr.startswith("drive-end.py: lock.py status "), done.stderr)
        self.assertIn("did not return within 1 seconds", done.stderr)

    def test_lock_is_not_called_for_an_ended_or_fresh_log(self):
        self.broken_mutex()
        self.assertEqual(self.classify(self.log([*ENDED], age=500)).stdout.splitlines()[:1], ["end: ended"])
        self.assertEqual(self.classify(self.log([PASS_YES])).stdout.splitlines()[:1], ["end: running"])


class LockReaderTest(DriveEndCase):
    def test_summarizing_several_logs_with_one_reader_reads_the_lock_once(self):
        copy = load_module_at(self, self.plugin_copy(""))
        reader = copy.LockReader()
        logs = [self.log([PASS_YES], age=500) for _ in range(3)]
        for log in logs:
            self.assertEqual(copy.summarize(log, locks=reader).end, "interrupted")
        self.assertEqual(len(self.calls_of_lock()), 1)
        for _ in range(2):
            self.assertEqual(copy.summarize(self.log([PASS_YES], age=500)).end, "interrupted")
        self.assertEqual(len(self.calls_of_lock()), 3)

    def test_a_failed_read_is_raised_again_for_every_log_and_never_read_as_no_locks(self):
        copy = load_module_at(self, self.plugin_copy("exit 1"))
        reader = copy.LockReader()
        for log in [self.log([PASS_YES], age=500) for _ in range(2)]:
            with self.assertRaises(copy.DriveEndError):
                copy.summarize(log, locks=reader)
        self.assertEqual(len(self.calls_of_lock()), 1)


class NewItemsTest(DriveEndCase):
    def test_lists_open_and_answered_items_at_or_above_the_mark_ascending(self):
        got = self.fields(self.log([*ENDED]))
        self.assertEqual(got["new"], "Q11 Q12 Q14")

    def test_ids_sort_by_number_not_by_text(self):
        self.write(self.board, "next: Q101\n\n## Q100: c\n### Answer\n\n## Q10: b\n### Answer\n\n"
                               "## Q9: a\n### Answer\n\n## Q8: below\n### Answer\n")
        log = self.log([*ENDED], mark=False)
        self.write(log, "10:00 board: Q9 %s\n" % self.board + "\n".join(ENDED) + "\n")
        self.assertEqual(self.fields(log)["new"], "Q9 Q10 Q100")

    def test_no_new_items(self):
        directory = os.path.join(self.s.root, "a-directory")
        os.mkdir(directory)
        for name, board, mark in (
            ("mark above every item", self.board, "Q50"),
            ("board file gone", os.path.join(self.s.root, "gone.md"), "Q11"),
            ("mark path is a directory", directory, "Q11"),
        ):
            with self.subTest(name):
                log = self.log([*ENDED], mark=False)
                self.write(log, "10:00 board: %s %s\n" % (mark, board) + "\n".join(ENDED) + "\n")
                self.assertEqual(self.fields(log)["new"], "-")

    def test_log_without_a_usable_mark_has_no_new_items(self):
        self.assertEqual(self.fields(self.log([*ENDED], mark=False))["new"], "-")
        none_mark = self.log(["10:00 board: none", *ENDED], mark=False)
        self.assertEqual(self.fields(none_mark)["new"], "-")

    def test_board_argument_replaces_the_marks_path(self):
        other = os.path.join(self.s.root, "other.md")
        self.write(other, "next: Q40\n\n## Q5: elsewhere\n### Answer\n")
        self.assertEqual(self.fields(self.log([*ENDED]), other)["new"], "-")
        self.write(other, "next: Q40\n\n## Q12: elsewhere\n### Answer\n")
        self.assertEqual(self.fields(self.log([*ENDED]), other)["new"], "Q12")

    def test_unreadable_board_argument_exits_1(self):
        done = self.classify(self.log([*ENDED]), os.path.join(self.s.root, "missing.md"))
        self.assertEqual(done.returncode, 1)
        self.assertTrue(done.stderr.startswith("drive-end.py: cannot read board "), done.stderr)
        self.assertIn("missing.md", done.stderr)

    def test_readable_board_argument_gives_no_new_items_without_a_usable_mark(self):
        for log in (self.log([*ENDED], mark=False), self.log(["10:00 board: none", *ENDED], mark=False)):
            self.assertEqual(self.fields(log, self.board)["new"], "-")

    def test_unreadable_board_argument_exits_1_without_a_usable_mark(self):
        missing = os.path.join(self.s.root, "missing.md")
        for name, log in (("no mark", self.log([*ENDED], mark=False)),
                          ("board: none", self.log(["10:00 board: none", *ENDED], mark=False))):
            with self.subTest(name):
                done = self.classify(log, missing)
                self.assertEqual(done.returncode, 1, done.stdout)
                self.assertTrue(done.stderr.startswith("drive-end.py: cannot read board "), done.stderr)

    def test_the_board_is_never_written(self):
        before = self.digest()
        mtime = os.stat(self.board).st_mtime_ns
        self.fields(self.log([STOPPED, *ENDED]))
        self.assertEqual(self.digest(), before)
        self.assertEqual(os.stat(self.board).st_mtime_ns, mtime)


class NotifyTest(DriveEndCase):
    def test_notify_table(self):
        rows = [
            ("stop", [STOPPED], "ended"), ("cap", [CAP], "ended"), ("yield", [YIELD], "ended"),
            ("yield", [UPDATED], "ended"),
            ("wait", [WAIT], "ended"), ("drained", [DRAINED], "ended"), ("nochange", [PASS_NO], "ended"),
            ("none", [PASS_YES], "ended"),
        ]
        expect = {"stop": (True, True), "cap": (True, True), "yield": (False, False),
                  "wait": (False, True), "drained": (False, True), "nochange": (False, True),
                  "none": (False, True)}
        for cls, lines, _ in rows:
            for has_new in (False, True):
                with self.subTest(cls=cls, new=has_new):
                    empty = os.path.join(self.s.root, "empty.md")
                    self.write(empty, "next: Q2\n")
                    got = self.fields(self.log([*lines, *ENDED]), *(() if has_new else (empty,)))
                    self.assertEqual(got["class"], cls)
                    self.assertEqual(got["new"] == "-", not has_new)
                    self.assertEqual(got["notify"], "yes" if expect[cls][has_new] else "no")

    def test_interrupted_notifies_whatever_the_log_holds(self):
        empty = os.path.join(self.s.root, "empty.md")
        self.write(empty, "next: Q2\n")
        for lines in ([PASS_YES], [PASS_NO], [YIELD]):
            with self.subTest(lines):
                got = self.fields(self.log(lines, age=500), empty)
                self.assertEqual((got["end"], got["new"], got["notify"]), ("interrupted", "-", "yes"))

    def test_running_notifies_only_for_a_pause(self):
        paused = self.fields(self.log([PASS_YES, PAUSE]))
        self.assertEqual((paused["end"], paused["notify"]), ("running", "yes"))
        for lines in ([PASS_YES], [PASS_NO], [STOPPED], [WAIT]):
            with self.subTest(lines):
                got = self.fields(self.log(lines))
                self.assertEqual((got["end"], got["notify"]), ("running", "no"))


class UsageAndApiTest(DriveEndCase):
    def test_usage_errors_exit_2(self):
        log = self.log([*ENDED])
        for args in ([], ["bogus", log], ["footer"], ["classify"], ["classify", log, self.board, "x"]):
            with self.subTest(args):
                done = subprocess.run([sys.executable, SCRIPT, *args], capture_output=True, text=True,
                                      timeout=TIMEOUT, env=self.s.env)
                self.assertEqual(done.returncode, 2, done.stderr)
                self.assertEqual(done.stdout, "")

    def test_unreadable_log_exits_1(self):
        done = self.classify(os.path.join(self.reports, "drive-missing.md"))
        self.assertEqual((done.returncode, done.stdout), (1, ""))
        self.assertTrue(done.stderr.startswith("drive-end.py: cannot read log "), done.stderr)
        self.assertIn("drive-missing.md", done.stderr)

    def test_summarize_equals_what_classify_prints(self):
        module = load_module()
        for lines in ([PASS_YES, STOPPED, *ENDED], [PASS_YES, PAUSE], [WAIT, *ENDED]):
            with self.subTest(lines):
                path = self.log(lines)
                with mock.patch.dict(os.environ, {"XDG_STATE_HOME": self.s.env["XDG_STATE_HOME"]}):
                    got = module.summarize(path, self.board)
                printed = self.fields(path)
                self.assertIsInstance(got, module.End)
                self.assertIsInstance(got.passes, int)
                self.assertIsInstance(got.pauses, int)
                self.assertIsInstance(got.notify, bool)
                self.assertIsInstance(got.new, list)
                self.assertEqual(
                    (got.end, got.cls, got.reason, str(got.passes), got.cost, " ".join(got.new) or "-",
                     "yes" if got.notify else "no", str(got.pauses)),
                    tuple(printed[k] for k in KEYS))

    def test_summarize_raises_for_an_unreadable_log_and_board(self):
        module = load_module()
        with self.assertRaises(module.DriveEndError):
            module.summarize(os.path.join(self.reports, "nope.md"))
        with self.assertRaises(module.DriveEndError):
            module.summarize(self.log([*ENDED]), os.path.join(self.s.root, "nope.md"))


def board_text(opened=0, queued=0, answered=0):
    items = ["## Q%d: open\nkind: decision\n\n### Answer\n" % n for n in range(1, opened + 1)]
    items += ["## Q%d: queued\nqueued: yes\n\n### Answer\n" % (20 + n) for n in range(queued)]
    items += ["## Q%d: answered\nkind: decision\n\n### Answer\nyes\n" % (40 + n) for n in range(answered)]
    return "# Board\n\nnext: Q99\n\n" + "\n".join(items)


class FooterTest(DriveEndCase):
    def setUp(self):
        super().setUp()
        self.fac = os.path.join(self.s.root, "fac")
        os.makedirs(os.path.join(self.fac, "projects"))
        self.s.git("init", "-q", self.fac)
        self.logs = 0

    def project(self, name, board=None, log=None, age=0):
        path = os.path.join(self.fac, "projects", name)
        os.makedirs(os.path.join(path, "reports"))
        if board is not None:
            self.write(os.path.join(path, "QUESTIONS.md"), board)
        if log is not None:
            self.add_log(path, log, age)
        return path

    def add_log(self, project, lines, age=0):
        self.logs += 1
        path = os.path.join(project, "reports", "drive-20261101-1000%02d.md" % self.logs)
        self.write(path, "\n".join(["# drive loop: test", "", *lines]) + "\n")
        old = time.time() - age
        os.utime(path, (old, old))
        return path

    def footer(self, *extra, directory=None):
        return subprocess.run([sys.executable, SCRIPT, "footer", directory or self.fac, *extra],
                              capture_output=True, text=True, timeout=TIMEOUT, env=self.s.env)

    def line(self, *extra):
        done = self.footer(*extra)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout

    @staticmethod
    def read_bytes(path):
        with open(path, "rb") as f:
            return f.read()

    def lock(self, project, owner, mode="build"):
        done = self.s.run("scripts/lock.py", "acquire", project, mode, env={"CODE_FACTORY_LOCK_OWNER": owner})
        self.assertEqual(done.stdout.strip(), "ACQUIRED", done.stderr)

    def test_prints_nothing_when_nothing_waits(self):
        self.assertEqual(self.line(), "")
        self.project("a", board_text(answered=1, queued=1), [DRAINED, *ENDED])
        self.project("b", None, [WAIT, *ENDED])
        for extra in ((), ("--disconnected",)):
            with self.subTest(extra):
                self.assertEqual(self.line(*extra), "")

    def test_a_stop_cap_or_interrupted_newest_log_is_a_stopped_drive(self):
        rows = [("stop", [PASS_YES, STOPPED, *ENDED], 0), ("cap", [CAP, *ENDED], 0),
                ("interrupted", [PASS_YES], 500)]
        for name, lines, age in rows:
            with self.subTest(name):
                fac = os.path.join(self.fac, "projects", name)
                self.project(name, None, lines, age)
                self.assertEqual(self.line(), "◇ factory: %s drive stopped\n" % name)
                shutil.rmtree(fac)

    def test_other_classes_and_a_running_log_are_not_stopped(self):
        rows = [("yield", [YIELD, *ENDED], 0), ("plugin-updated", [PASS_YES, UPDATED, *ENDED], 0),
                ("wait", [WAIT, *ENDED], 0), ("drained", [DRAINED, *ENDED], 0),
                ("nochange", [PASS_NO, *ENDED], 0), ("none", [PASS_YES, *ENDED], 0),
                ("pause", [PASS_YES, PAUSE], 0), ("running", [PASS_YES], 0), ("running stop", [STOPPED], 0)]
        for name, lines, age in rows:
            self.project(name.replace(" ", "-"), None, lines, age)
        self.assertEqual(self.line(), "")

    def test_only_the_newest_log_decides(self):
        old_stop = self.project("old-stop", None, [STOPPED, *ENDED])
        self.add_log(old_stop, [DRAINED, *ENDED])
        old_drained = self.project("old-drained", None, [DRAINED, *ENDED])
        self.add_log(old_drained, [STOPPED, *ENDED])
        self.assertEqual(self.line(), "◇ factory: old-drained drive stopped\n")

    def test_a_live_lock_of_any_owner_hides_the_stopped_part(self):
        held = {"interactive": ("session-1", "build"), "drive": ("drive-1", "drive")}
        for name, (owner, mode) in held.items():
            self.project(name, None, [PASS_YES, STOPPED, *ENDED])
        self.project("free", None, [PASS_YES, STOPPED, *ENDED])
        for name, (owner, mode) in held.items():
            self.lock(os.path.join(self.fac, "projects", name), owner, mode)
        self.assertEqual(self.line(), "◇ factory: free drive stopped\n")

    def test_a_stopped_newest_log_reads_the_projects_lock_once(self):
        script = self.plugin_copy("")
        link = os.path.join(self.s.root, "fac-link")
        os.symlink(self.fac, link)
        self.project("down", None, [PASS_YES], age=500)
        self.project("quiet", None, [PASS_YES, STOPPED, *ENDED])
        done = subprocess.run([sys.executable, script, "footer", link], capture_output=True, text=True,
                              timeout=TIMEOUT, env=self.s.env)
        self.assertEqual((done.returncode, done.stdout), (0, "◇ factory: down drive stopped · quiet drive stopped\n"))
        calls = self.calls_of_lock()
        self.assertEqual(sorted(c.split()[1] for c in calls), [
            os.path.join(self.fac, "projects", "down"), os.path.join(self.fac, "projects", "quiet")])

    def test_a_failing_lock_call_leaves_that_project_out_only(self):
        self.project("bad", board_text(opened=4), [STOPPED, *ENDED])
        self.project("hung", None, [PASS_YES], age=500)
        self.project("good", board_text(opened=2), [DRAINED, *ENDED])
        self.broken_mutex()
        done = self.footer()
        self.assertEqual((done.returncode, done.stdout), (0, "◇ factory: 2 open\n"))
        self.assertIn("bad: ", done.stderr)
        self.assertIn("hung: ", done.stderr)

    def test_open_counts_are_summed_across_projects_without_queued_or_answered_items(self):
        self.project("a", board_text(opened=2, queued=3, answered=2))
        self.project("b", board_text(opened=1, queued=1, answered=4))
        self.project("c", board_text(answered=1))
        self.assertEqual(self.line(), "◇ factory: 3 open\n")

    def test_parts_are_in_project_name_order_then_open_joined_by_middle_dots(self):
        self.project("b", board_text(opened=1), [STOPPED, *ENDED])
        self.project("a", board_text(opened=2), [CAP, *ENDED])
        self.assertEqual(self.line(), "◇ factory: a drive stopped · b drive stopped · 3 open\n")
        self.assertEqual(self.line("--disconnected"),
                         "◇ factory: disconnected · a drive stopped · b drive stopped · 3 open\n")

    def test_label_for_one_project(self):
        rows = [("stopped, no open items", board_text(answered=2), [STOPPED, *ENDED], (),
                 "◇ factory: a drive stopped\n"),
                ("open items alone", board_text(opened=1), [DRAINED, *ENDED], ("--disconnected",),
                 "◇ factory: disconnected · 1 open\n"),
                ("no log", board_text(opened=1), None, (), "◇ factory: 1 open\n")]
        for name, board, log, flags, expected in rows:
            with self.subTest(name):
                shutil.rmtree(os.path.join(self.fac, "projects", "a"), ignore_errors=True)
                self.project("a", board, log)
                self.assertEqual(self.line(*flags), expected)

    def test_unreadable_board_or_log_leaves_that_project_out_and_exits_0(self):
        bad_board = self.project("bad-board", None, [STOPPED, *ENDED])
        os.mkdir(os.path.join(bad_board, "QUESTIONS.md"))
        bad_log = self.project("bad-log", board_text(opened=7))
        os.mkdir(os.path.join(bad_log, "reports", "drive-20261101-100000.md"))
        good = self.project("good", board_text(opened=2), [STOPPED, *ENDED])
        before = self.read_bytes(os.path.join(good, "QUESTIONS.md"))
        done = self.footer()
        self.assertEqual((done.returncode, done.stdout), (0, "◇ factory: good drive stopped · 2 open\n"))
        self.assertIn("bad-board: cannot read board", done.stderr)
        self.assertIn("bad-log: cannot read log", done.stderr)
        self.assertEqual(self.read_bytes(os.path.join(good, "QUESTIONS.md")), before)

    def test_a_project_without_a_board_has_no_items_and_no_error(self):
        self.project("a", None, [STOPPED, *ENDED])
        done = self.footer()
        self.assertEqual((done.returncode, done.stdout, done.stderr), (0, "◇ factory: a drive stopped\n", ""))

    def test_missing_projects_dir_exits_1(self):
        done = self.footer(directory=os.path.join(self.s.root, "nowhere"))
        self.assertEqual((done.returncode, done.stdout), (1, ""))
        self.assertTrue(done.stderr.startswith("drive-end.py: cannot list "), done.stderr)

    def test_usage_errors_exit_2_with_a_usage_message(self):
        for args in (["footer"], ["footer", self.fac, "extra"], ["footer", self.fac, "--bogus"],
                     ["footer", "--disconnected"], ["footer", self.fac, "--disconnected", "--disconnected"]):
            with self.subTest(args):
                done = subprocess.run([sys.executable, SCRIPT, *args], capture_output=True, text=True,
                                      timeout=TIMEOUT, env=self.s.env)
                self.assertEqual((done.returncode, done.stdout), (2, ""))
                self.assertIn("usage: drive-end.py", done.stderr)


class MarkLineIgnoredTest(DriveEndCase):
    def test_status_and_cost_ignore_the_mark_line(self):
        body = ["# drive loop: test", "", "10:01 pass 1: ok session=s1 cost=0.5 changed=yes total=0.5 s",
                "10:02 total cost: 0.5", "10:02 ended"]
        name = os.path.join(self.reports, "drive-20261101-100000.md")
        outputs = []
        for head in ([], [MARK.format(board=self.board)]):
            self.write(name, "\n".join(head + body) + "\n")
            runs = (("scripts/control.py", self.s.project, "status"), ("scripts/drive-cost.py", self.s.project))
            outputs.append([subprocess.run([sys.executable, os.path.join(PLUGIN_ROOT, a[0]), *a[1:]],
                                           capture_output=True, text=True, timeout=TIMEOUT,
                                           env=self.s.env) for a in runs])
        for before, after in zip(*outputs):
            self.assertEqual(before.returncode, 0, before.stderr)
            self.assertEqual((before.returncode, before.stdout), (after.returncode, after.stdout))
        self.assertIn("pass", outputs[0][1].stdout.lower())


if __name__ == "__main__":
    unittest.main()

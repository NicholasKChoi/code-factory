import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import unittest
from unittest import mock

from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase

sys.path.insert(0, os.path.join(PLUGIN_ROOT, "bot"))
sys.path.insert(0, os.path.join(PLUGIN_ROOT, "scripts"))
import board  # noqa: E402
import control  # noqa: E402
import intake  # noqa: E402

CONTROL = os.path.join(PLUGIN_ROOT, "scripts", "control.py")
ALICE = {"CLAUDE_CODE_SESSION_ID": "alice"}
LOOP = {"CODE_FACTORY_LOCK_OWNER": "drive-x"}
REQUEST = re.compile(r"at=\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d[+-]\d{4}\nsource=(Discord|session)\n")


class ControlCase(ScratchCase):
    def setUp(self):
        super().setUp()
        self.state = os.path.join(self.s.env["XDG_STATE_HOME"], "code-factory")
        self.backlog = os.path.join(self.s.factory, "BACKLOG.md")

    def argv(self, *args):
        return ["python3", CONTROL, *args]

    def control(self, *args, project=None, env=None):
        return subprocess.run(self.argv(project or self.s.project, *args), env={**self.s.env, **(env or {})},
                              capture_output=True, text=True, timeout=TIMEOUT)

    def request_path(self):
        with mock.patch.dict(os.environ, {"XDG_STATE_HOME": self.s.env["XDG_STATE_HOME"]}):
            return intake.drive_request_path(self.s.project)

    def request(self):
        path = self.request_path()
        if not os.path.lexists(path):
            return None
        with open(path) as f:
            return f.read()

    def clear_state(self):
        shutil.rmtree(self.state, ignore_errors=True)

    def reset(self):
        self.clear_state()
        if os.path.exists(self.backlog):
            os.remove(self.backlog)

    def alive(self, *lines, age=0):
        os.makedirs(self.state, exist_ok=True)
        path = os.path.join(self.state, "bot.alive")
        with open(path, "w") as f:
            f.write("".join(line + "\n" for line in lines))
        then = time.time() - age
        os.utime(path, (then, then))

    def serve(self):
        self.alive("/elsewhere/projects/other", self.s.project)

    def opt_in(self):
        with open(os.path.join(self.s.project, "PROJECT.md"), "w") as f:
            f.write("---\nslug: test\ndriveOnAnswer: true\n---\n")

    def add_board(self):
        shutil.copy(os.path.join(PLUGIN_ROOT, "templates", "QUESTIONS.md"),
                    os.path.join(self.s.project, "QUESTIONS.md"))

    def lock(self, owner, *args):
        return self.s.run("scripts/lock.sh", *args, env=owner)

    def acquire(self, owner):
        done = self.lock(owner, "acquire", self.s.project, "build")
        self.assertEqual(done.returncode, 0, done.stderr)

    def edit_lock(self, fn):
        (path,) = glob.glob(os.path.join(self.state, "manager-*.json"))
        with open(path) as f:
            data = json.load(f)
        fn(data)
        with open(path, "w") as f:
            json.dump(data, f)

    def held_summary(self):
        done = self.lock({"CLAUDE_CODE_SESSION_ID": "bob"}, "acquire", self.s.project, "build")
        self.assertEqual(done.returncode, 3, done.stdout)
        return done.stdout.strip().removeprefix("HELD ")

    def read_backlog(self):
        with open(self.backlog, "rb") as f:
            return f.read()

    def temp_files(self):
        return glob.glob(os.path.join(self.state, ".drive-request-*"))


class DriveTest(ControlCase):
    def test_interactive_holder_refuses_with_its_summary_and_writes_nothing(self):
        self.acquire(ALICE)
        done = self.lock(ALICE, "phase", self.s.project, "alice's", "review")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.serve()
        done = self.control("drive")
        self.assertEqual(done.returncode, 3, done.stderr)
        summary = self.held_summary()
        self.assertIn('phase "alice\'s review"', summary)
        self.assertEqual(done.stdout.strip(), summary)
        self.assertIsNone(self.request())

    def test_non_refusing_locks_write_the_request(self):
        def lapse(data):
            data["renewedEpoch"] -= 3600

        def drop_kind(data):
            del data["kind"]

        cases = [
            ("no lock", None, None, "starts in about a minute"),
            ("lapsed interactive lease", ALICE, lapse, "starts in about a minute"),
            ("live drive holder", LOOP, None, "one more pass"),
            ("live lock without kind", ALICE, drop_kind, "starts in about a minute"),
        ]
        for name, owner, edit, said in cases:
            with self.subTest(name):
                self.clear_state()
                if owner:
                    self.acquire(owner)
                if edit:
                    self.edit_lock(edit)
                self.serve()
                done = self.control("drive", "--source", "Discord")
                self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                self.assertIn(said, done.stdout)
                self.assertRegex(self.request(), "^" + REQUEST.pattern + "$")
                self.assertTrue(self.request().endswith("source=Discord\n"))
                if owner is LOOP:
                    self.assertIn(self.held_summary(), done.stdout)

    def test_bot_serves_rule_picks_exit_0_or_4(self):
        cases = [
            ("fresh and listing the project", lambda: self.serve(), 0),
            ("missing", lambda: None, 4),
            ("stale", lambda: self.alive(self.s.project, age=intake.ALIVE_STALE + 5), 4),
            ("fresh, other projects only", lambda: self.alive(self.s.project + "-other", "/x"), 4),
        ]
        self.opt_in()
        for action, args in (("drive", ("drive",)), ("file", ("file", "bug", "item"))):
            for name, setup, code in cases:
                with self.subTest(action=action, case=name):
                    self.reset()
                    setup()
                    done = self.control(*args)
                    self.assertEqual(done.returncode, code, done.stdout + done.stderr)
                    self.assertRegex(self.request(), "^" + REQUEST.pattern + "$")

    def test_symlinked_project_with_trailing_slash_uses_the_resolved_path(self):
        link = os.path.join(self.s.root, "link")
        os.symlink(self.s.project, link)
        self.serve()
        done = self.control("drive", project=link + "/")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(glob.glob(os.path.join(self.state, "drive-*.request")), [self.request_path()])

    def test_repeat_replaces_the_request_and_a_symlink_is_not_followed(self):
        self.serve()
        self.assertEqual(self.control("drive", "--source", "Discord").returncode, 0)
        self.assertTrue(self.request().endswith("source=Discord\n"))
        self.assertEqual(self.control("drive").returncode, 0)
        self.assertTrue(self.request().endswith("source=session\n"))
        target = os.path.join(self.s.root, "target")
        with open(target, "w") as f:
            f.write("keep\n")
        os.remove(self.request_path())
        os.symlink(target, self.request_path())
        self.assertEqual(self.control("drive").returncode, 0)
        self.assertFalse(os.path.islink(self.request_path()))
        with open(target) as f:
            self.assertEqual(f.read(), "keep\n")

    def test_request_path_that_is_a_directory_exits_1_without_a_temp_file(self):
        os.makedirs(self.request_path())
        done = self.control("drive")
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn(self.request_path(), done.stderr)
        self.assertEqual(self.temp_files(), [])

    def test_lock_status_failure_exits_1_naming_the_step(self):
        blocker = os.path.join(self.s.root, "blocker")
        with open(blocker, "w") as f:
            f.write("")
        done = self.control("drive", env={"XDG_STATE_HOME": os.path.join(blocker, "state")})
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn("lock.sh status", done.stderr)
        self.assertEqual(done.stdout, "")

    def test_waiting_reply_names_the_bot_start_only_with_a_board(self):
        loop = f"drive-loop.sh {self.s.project}"
        for has_board in (False, True):
            with self.subTest(board=has_board):
                self.clear_state()
                if has_board:
                    self.add_board()
                done = self.control("drive")
                self.assertEqual(done.returncode, 4, done.stderr)
                self.assertIsNotNone(self.request())
                self.assertIn(loop, done.stdout)
                start = f"question-bot.sh start {self.s.project}/QUESTIONS.md"
                self.assertEqual(start in done.stdout, has_board)

    def test_long_phase_is_cut_within_the_cap(self):
        self.acquire(ALICE)
        self.assertEqual(self.lock(ALICE, "phase", self.s.project, "p" * 3000).returncode, 0)
        done = self.control("drive")
        self.assertEqual(done.returncode, 3)
        self.assertLessEqual(len(done.stdout), 1900)
        self.assertTrue(done.stdout.startswith("interactive manager (owner alice), mode build, phase 'ppp"))
        self.assertTrue(done.stdout.rstrip("\n").endswith("p…"), done.stdout[-20:])


class LongPathTest(ControlCase):
    FALLBACK = "The project path is too long to print."

    def long_project(self, extra, board_file):
        """A project whose resolved path is `extra` characters longer than a bare one, in nested dirs."""
        self.made = getattr(self, "made", 0) + 1
        chain = [f"{self.made:04d}"] + ["d" * 200] * (extra // 200) + (["e" * (extra % 200)] if extra % 200 else [])
        project = os.path.join(self.s.root, "long", *chain, "factory", "projects", "test")
        os.makedirs(project)
        shutil.copy(os.path.join(self.s.project, "TASK-GRAPH.md"), project)
        with open(os.path.join(project, "PROJECT.md"), "w") as f:
            f.write("---\nslug: test\ndriveOnAnswer: true\n---\n")
        if board_file:
            shutil.copy(os.path.join(PLUGIN_ROOT, "templates", "QUESTIONS.md"), project)
        return project

    def probe(self, action, board_file, extra):
        self.clear_state()
        project = self.long_project(extra, board_file)
        args = ("file", "chore", "long path") if action == "file" else ("drive",)
        done = self.control(*args, project=project)
        self.assertEqual(done.returncode, 4, done.stdout + done.stderr)
        self.assertLessEqual(len(done.stdout), 1900, extra)
        with mock.patch.dict(os.environ, {"XDG_STATE_HOME": self.s.env["XDG_STATE_HOME"]}):
            with open(intake.drive_request_path(project)) as f:
                self.assertRegex(f.read(), "^" + REQUEST.pattern + "$")
        if action == "file":
            backlog = os.path.join(project, "..", "..", "BACKLOG.md")
            with open(backlog) as f:
                self.assertIn("- (standalone chore) long path (owner via session, ", f.read())
        return project, done.stdout

    def test_exit_4_reply_fits_the_cap_and_switches_form_at_the_boundary(self):
        for action in ("drive", "file"):
            for board_file in (False, True):
                with self.subTest(action=action, board=board_file):
                    low, high = 0, 2000
                    self.assertNotIn(self.FALLBACK, self.probe(action, board_file, low)[1])
                    self.assertIn(self.FALLBACK, self.probe(action, board_file, high)[1])
                    while high - low > 1:
                        mid = (low + high) // 2
                        if self.FALLBACK in self.probe(action, board_file, mid)[1]:
                            high = mid
                        else:
                            low = mid
                    before_project, _ = self.probe(action, board_file, low - 1)
                    short_project, short = self.probe(action, board_file, low)
                    _, past = self.probe(action, board_file, high)
                    growth = short.count(short_project)
                    self.assertIn(f"drive-loop.sh {short_project}", short)
                    self.assertEqual(f"question-bot.sh start {short_project}/QUESTIONS.md" in short, board_file)
                    self.assertGreater(len(short) + growth, 1900, "the full commands would fit one char further")
                    self.assertGreater(growth, 0)
                    self.assertNotIn(before_project, past)
                    self.assertIn("The drive request waits", past)
                    self.assertIn("drive-loop.sh", past)
                    self.assertEqual("question-bot.sh start" in past, board_file)

    def test_fit_adds_no_ellipsis_to_an_empty_text(self):
        self.assertEqual(control.fit("h" * 1000, "", "t" * 1000), "h" * 1000 + "t" * 1000)
        self.assertEqual(control.fit("h", "x" * 3000, "t"), "h" + "x" * 1896 + "…" + "t")


class InputTest(ControlCase):
    def test_not_a_project_dir_exits_2_and_writes_nothing(self):
        projects = os.path.dirname(self.s.project)
        afile = os.path.join(projects, "afile")
        with open(afile, "w") as f:
            f.write("x")
        empty = os.path.join(projects, "empty")
        os.mkdir(empty)
        for name, path in (("missing", os.path.join(projects, "nope")), ("a file", afile),
                           ("no TASK-GRAPH.md", empty)):
            for args in (("drive",), ("file", "bug", "x")):
                with self.subTest(name, action=args[0]):
                    self.reset()
                    done = self.control(*args, project=path)
                    self.assertEqual(done.returncode, 2)
                    self.assertIn(f"not a project dir: {path}", done.stderr)
                    self.assertEqual(os.listdir(self.s.env["XDG_STATE_HOME"]), [])
                    self.assertFalse(os.path.exists(self.backlog))

    def test_usage_errors_exit_2_before_reading_state(self):
        self.opt_in()
        cases = [
            ("unknown kind", ("file", "feature", "x")),
            ("missing summary", ("file", "bug")),
            ("whitespace summary", ("file", "bug", "  ", "\t")),
            ("bad source", ("file", "bug", "x", "--source", "email")),
            ("bad drive source", ("drive", "--source", "email")),
            ("status with an argument", ("status", "now")),
        ]
        for name, args in cases:
            with self.subTest(name):
                self.reset()
                done = self.control(*args)
                self.assertEqual(done.returncode, 2, done.stdout)
                self.assertEqual(os.listdir(self.s.env["XDG_STATE_HOME"]), [])
                self.assertFalse(os.path.exists(self.backlog))


class FileTest(ControlCase):
    def test_file_without_drive_on_answer_files_and_requests_nothing(self):
        done = self.control("file", "bug", "Totals", "wrong")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("next manager run", done.stdout)
        text = self.read_backlog().decode()
        self.assertRegex(text, r"\n- \(standalone bug\) Totals wrong \(owner via session, \d{4}-\d\d-\d\d\)\n$")
        self.assertIn(text.splitlines()[-1], done.stdout)
        self.assertIsNone(self.request())

    def test_file_with_drive_on_answer_requests_a_drive(self):
        self.opt_in()
        self.add_board()
        for name, served, code, said in (("served", True, 0, "drive starts"),
                                         ("not served", False, 4, "question-bot.sh start")):
            with self.subTest(name):
                self.clear_state()
                if served:
                    self.serve()
                done = self.control("file", "chore", name, "--source", "Discord")
                self.assertEqual(done.returncode, code, done.stderr)
                self.assertIn(said, done.stdout)
                self.assertIn(f"- (standalone chore) {name} (owner via Discord, ", self.read_backlog().decode())
                self.assertTrue(self.request().endswith("source=Discord\n"))

    def test_unusable_state_dir_fails_filing_without_filing(self):
        self.opt_in()
        blocker = os.path.join(self.s.root, "blocker")
        with open(blocker, "w") as f:
            f.write("")
        with open(self.backlog, "w") as f:
            f.write("# Backlog\n\n- (standalone docs) keep me (owner via Discord, 2026-11-01)\n")
        before = self.read_backlog()
        done = self.control("file", "bug", "Totals", "wrong", env={"XDG_STATE_HOME": os.path.join(blocker, "state")})
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn("append to BACKLOG.md", done.stderr)
        self.assertNotIn("Traceback", done.stderr)
        self.assertEqual(done.stdout, "")
        self.assertEqual(self.read_backlog(), before)

    def test_same_tag_and_text_from_either_source_is_a_duplicate(self):
        self.opt_in()
        for first, second in (("Discord", "session"), ("session", "Discord")):
            with self.subTest(first=first):
                self.clear_state()
                with open(self.backlog, "w") as f:
                    f.write("# Backlog\n")
                self.assertEqual(self.control("file", "bug", "fix x", "--source", first).returncode, 4)
                os.remove(self.request_path())
                before = self.read_backlog()
                done = self.control("file", "bug", "fix", " x", "--source", second)
                self.assertEqual(done.returncode, 5, done.stderr)
                self.assertEqual(self.read_backlog(), before)
                self.assertIsNone(self.request())
                self.assertIn("- (standalone bug) fix x", done.stdout)
                self.assertNotIn("owner via", done.stdout)

    def test_other_tag_or_an_extending_bullet_is_not_a_duplicate(self):
        with open(self.backlog, "w") as f:
            f.write("# Backlog\n\n- (standalone bug) fix x y (owner via Discord, 2026-11-01)\n")
        for kind in ("bug", "docs"):
            with self.subTest(kind):
                done = self.control("file", kind, "fix x")
                self.assertEqual(done.returncode, 0, done.stdout)
        lines = self.read_backlog().decode().splitlines()
        self.assertEqual(len(lines), 5)
        self.assertTrue(lines[3].startswith("- (standalone bug) fix x (owner via session, "))
        self.assertTrue(lines[4].startswith("- (docs) fix x (owner via session, "))

    def file_together(self, summaries):
        """Starts one filing per summary while the test holds the BACKLOG.md lock, so all of them
        contend for it at the release; returns the sorted exit codes."""
        with open(self.backlog, "w") as f:
            f.write("# Backlog\n")
        with mock.patch.dict(os.environ, {"XDG_STATE_HOME": self.s.env["XDG_STATE_HOME"]}), board.locked(self.backlog):
            procs = [subprocess.Popen(self.argv(self.s.project, "file", "bug", s), env=self.s.env,
                                      stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                     for s in summaries]
            with self.assertRaises(subprocess.TimeoutExpired):
                procs[-1].wait(timeout=2)
            self.assertEqual([p.poll() for p in procs], [None] * len(procs))
            self.assertEqual(self.read_backlog(), b"# Backlog\n")
        for p in procs:
            p.communicate(timeout=TIMEOUT)
        return sorted(p.returncode for p in procs), self.read_backlog().decode()

    def test_concurrent_filings_each_land_once(self):
        codes, text = self.file_together([f"item {i}" for i in range(6)])
        self.assertEqual(codes, [0] * 6)
        for i in range(6):
            self.assertEqual(text.count(f") item {i} (owner via"), 1)

    def test_concurrent_same_item_lands_once(self):
        codes, text = self.file_together(["same item", "same item"])
        self.assertEqual(codes, [0, 5])
        self.assertEqual(text.count(") same item (owner via"), 1)

    def test_long_summary_is_cut_in_the_reply_only(self):
        self.opt_in()
        self.add_board()
        summary = "w" * 3000
        for name, served, code in (("filed", True, 0), ("waiting", False, 4)):
            with self.subTest(name):
                self.reset()
                if served:
                    self.serve()
                done = self.control("file", "bug", summary)
                self.assertEqual(done.returncode, code, done.stderr)
                self.assertLessEqual(len(done.stdout), 1900)
                self.assertIn(f") {summary} (owner via session, ", self.read_backlog().decode())
                echoed = next(line for line in done.stdout.splitlines() if "(standalone bug)" in line)
                self.assertTrue(echoed.endswith("w…"), echoed[-20:])
                if code == 0:
                    self.assertTrue(done.stdout.endswith("\nA drive starts in about a minute.\n"))
                if code == 4:
                    self.assertIn(f"drive-loop.sh {self.s.project}\n", done.stdout)
                    self.assertIn(f"question-bot.sh start {self.s.project}/QUESTIONS.md\n", done.stdout)

    def test_backlog_that_is_a_directory_exits_1_and_writes_nothing(self):
        self.opt_in()
        os.mkdir(self.backlog)
        done = self.control("file", "bug", "x")
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn("BACKLOG.md", done.stderr)
        self.assertIsNone(self.request())


class StatusTest(ControlCase):
    def status(self, **kw):
        done = self.control("status", **kw)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertLessEqual(len(done.stdout), 1900)
        return done.stdout.splitlines()

    def line(self, prefix, **kw):
        (found,) = [x for x in self.status(**kw) if x.startswith(prefix)]
        return found

    def rows(self, *statuses):
        for n, status in enumerate(statuses, 1):
            self.s.add_row(id=f"T-{n:03d}", status=status)

    def write_board(self, *items):
        self.add_board()
        with open(os.path.join(self.s.project, "QUESTIONS.md"), "a") as f:
            for n, (kind, question, fields, answer) in enumerate(items, 1):
                head = f"\n## Q{n}: {question}\nkind: {kind}\n"
                f.write(head + "".join(f"{k}: {v}\n" for k, v in fields.items()) + f"\nWhy.\n\n### Answer\n{answer}\n")

    def write_log(self, stamp, *lines):
        os.makedirs(os.path.join(self.s.project, "reports"), exist_ok=True)
        with open(os.path.join(self.s.project, "reports", f"drive-{stamp}.md"), "w") as f:
            f.write("".join(line + "\n" for line in lines))

    def hashes(self):
        out = {}
        for root in (self.s.factory, self.s.env["XDG_STATE_HOME"]):
            for dirpath, _, names in os.walk(root):
                for name in names:
                    path = os.path.join(dirpath, name)
                    with open(path, "rb") as f:
                        out[path] = hashlib.sha1(f.read()).hexdigest()
        return out

    def test_tasks_follow_the_fixed_order_and_ready_follows_the_graph(self):
        self.assertEqual(self.line("Tasks:"), "Tasks: none")
        self.assertEqual(self.line("Ready:"), "Ready: none")
        self.rows("integrated", "ready", "zeta", "blocked", "alpha", "draft", "ready", "integrated", "in_progress")
        self.assertEqual(self.line("Tasks:"),
                         "Tasks: draft 1, ready 2, in_progress 1, integrated 2, blocked 1, alpha 1, zeta 1")
        self.assertEqual(self.line("Ready:"), "Ready: T-002, T-007")

    def test_manager_line_is_none_or_the_holder_summary(self):
        self.assertEqual(self.line("Manager:"), "Manager: none running")
        for name, owner in (("interactive", ALICE), ("drive", LOOP)):
            with self.subTest(name):
                self.clear_state()
                self.acquire(owner)
                self.assertEqual(self.line("Manager:"), f"Manager: {self.held_summary()}")
        self.assertIn("drive manager (owner drive-x)", self.line("Manager:"))

    def test_board_counts_and_open_items(self):
        self.assertEqual(self.line("Board:"), "Board: none")
        self.write_board(
            ("decision", "First?", {"blocks": "T-001"}, ""),
            ("confirmation", "Second?", {}, ""),
            ("decision", "Parked?", {"queued": "yes"}, ""),
            ("decision", "Done?", {}, "yes"),
            ("decision", "Both?", {"queued": "yes"}, "no"),
            ("decision", "q" * 150, {}, ""))
        lines = self.status()
        at = lines.index("Board: 3 open, 1 queued, 2 answered")
        self.assertEqual(lines[at + 1:at + 4], ["Q1 (decision; blocks T-001): First?", "Q2 (confirmation): Second?",
                                                "Q6 (decision): " + "q" * 99 + "…"])

    def test_board_shows_ten_open_items_then_the_rest_counted(self):
        self.write_board(*[("decision", f"Open {n}?", {}, "") for n in range(12)])
        lines = self.status()
        at = lines.index("Board: 12 open, 0 queued, 0 answered")
        self.assertEqual(len([x for x in lines if x.startswith("Q")]), 10)
        self.assertEqual(lines[at + 11], "… and 2 more")

    def test_last_drive_uses_the_newest_log_by_name(self):
        self.assertEqual(self.line("Last drive:"), "Last drive: none")
        os.mkdir(os.path.join(self.s.project, "reports"))
        self.assertEqual(self.line("Last drive:"), "Last drive: none")
        self.write_log("20261118-0900", "09:00 pass 1: ok", "09:01 ended")
        self.write_log("20261117-2300", "23:00 pass 1: ok", "23:01 ended")
        self.write_log("20261118-1000", "10:00 pass 1: ok", "10:05 pass 2: ok", "10:06 pass 3 skipped next.sh pick x",
                       "10:07 pass 3 hit the usage limit; paused")
        logs = os.path.join(self.s.project, "reports")
        os.utime(os.path.join(logs, "drive-20261118-1000.md"), (1000, 1000))
        by_mtime = max(os.listdir(logs), key=lambda n: os.path.getmtime(os.path.join(logs, n)))
        self.assertNotEqual(by_mtime, "drive-20261118-1000.md")
        self.assertEqual(self.line("Last drive:"), "Last drive: 2026-11-18 10:00, running or interrupted (2 passes so far)")

    def test_last_drive_reads_seconds_and_suffixed_names_newest_by_name(self):
        orders = [
            ("minute then seconds in one minute", ["20261118-0900", "20261118-090030"], 1, "09:00"),
            ("seconds then minute in one minute", ["20261118-090030", "20261118-0900"], 0, "09:00"),
            ("suffix follows its plain name", ["20261118-090030_01", "20261118-090030"], 0, "09:00"),
            ("two-digit counter order", ["20261118-090030_10", "20261118-090030_02", "20261118-090030"], 0, "09:00"),
            ("next minute wins over a suffix", ["20261118-090059_01", "20261118-0901"], 1, "09:01"),
        ]
        for name, stamps, newest, when in orders:
            with self.subTest(name):
                for i, stamp in enumerate(stamps):
                    if i == newest:
                        self.write_log(stamp, "09:00 pass 1: ok", "09:00 pass 2: ok", "09:09 ended")
                    else:
                        self.write_log(stamp, "09:00 pass 1: ok")
                self.assertEqual(self.line("Last drive:"), f"Last drive: 2026-11-18 {when}, 2 passes, drained, cost $-")
                shutil.rmtree(os.path.join(self.s.project, "reports"))

    def test_last_drive_finished_outcome_and_cost(self):
        cases = [
            ("stopped reason", ["09:01 stopped: pass failed (x); answers wait", "09:02 total cost: 1.42"],
             "2 passes, pass failed (x); answers wait, cost $1.42"),
            ("cap", ["09:01 stopped at the 20-pass cap", "09:02 total cost: 0.5"], "2 passes, at the 20-pass cap, cost $0.5"),
            ("last stopped line wins", ["09:01 stopped: first", "09:02 stopped: second"], "2 passes, second, cost $-"),
            ("drained and no cost", [], "2 passes, drained, cost $-"),
        ]
        for name, tail, want in cases:
            with self.subTest(name):
                self.write_log("20261118-0900", "09:00 pass 1: ok", "09:00 pass 2: ok", *tail, "09:09 ended")
                self.assertEqual(self.line("Last drive:"), f"Last drive: 2026-11-18 09:00, {want}")

    def test_over_cap_drops_open_items_then_ready_ids_and_counts_them(self):
        self.write_board(*[("decision", f"{n:02d} " + "x" * 95, {"blocks": "T-001"}, "") for n in range(12)])
        full = self.status()
        self.assertEqual(len([x for x in full if x.startswith("Q")]), 10)
        for n in range(400):
            self.s.add_row(id=f"R-{n:03d}", status="ready")
        lines = self.status()
        self.assertFalse([x for x in lines if x.startswith("Q")])
        self.assertIn("… and 12 more", lines)
        (ready,) = [x for x in lines if x.startswith("Ready:")]
        kept = len(ready.split("…")[0].split(",")) - 1
        self.assertLess(kept, 400)
        self.assertEqual(ready.split("…, and ")[1], f"{400 - kept} more")
        self.assertTrue(ready.startswith("Ready: R-000, R-001, "))

    def test_open_items_drop_one_by_one_before_ready_ids(self):
        self.write_board(*[("decision", f"{n:02d} " + "x" * 95, {"blocks": "T-001"}, "") for n in range(10)])
        total = 0
        for add in (10, 90, 20, 20, 20):
            for n in range(total, total + add):
                self.s.add_row(id=f"R-{n:03d}", status="ready")
            total += add
            with self.subTest(ready=total):
                done = self.control("status")
                lines = done.stdout.splitlines()
                shown = len([x for x in lines if x.startswith("Q")])
                if total == 10:
                    self.assertEqual(shown, 10)
                    self.assertLessEqual(len(done.stdout), 1900)
                    continue
                self.assertLess(shown, 10)
                item = next(x for x in lines if x.startswith("Q1 "))
                self.assertLess(1900 - len(done.stdout), len(item) + 1)
                self.assertIn(f"… and {10 - shown} more", lines)
                self.assertTrue(next(x for x in lines if x.startswith("Ready:")).endswith(f"R-{total - 1:03d}"))

    def test_manager_phase_that_fills_the_cap_is_cut(self):
        self.acquire(ALICE)
        self.assertEqual(self.lock(ALICE, "phase", self.s.project, "p" * 3000).returncode, 0)
        done = self.control("status")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len(done.stdout), 1900)
        self.assertTrue(done.stdout.startswith(f"{os.path.basename(self.s.project)}\nManager: interactive manager (owner alice)"))
        self.assertTrue(done.stdout.endswith("p…\n"), done.stdout[-20:])

    @unittest.skipIf(os.getuid() == 0, "root reads any file")
    def test_unreadable_sources_say_unavailable_and_the_rest_prints(self):
        self.write_board(("decision", "Open?", {}, ""))
        self.write_log("20261118-0900", "09:00 ended")
        graph = os.path.join(self.s.project, "TASK-GRAPH.md")
        board_path = os.path.join(self.s.project, "QUESTIONS.md")
        os.chmod(graph, 0)
        os.chmod(board_path, 0)
        self.addCleanup(os.chmod, graph, 0o644)
        self.addCleanup(os.chmod, board_path, 0o644)
        lines = self.status()
        for section in ("Tasks", "Ready", "Board"):
            (found,) = [x for x in lines if x.startswith(f"{section}:")]
            self.assertRegex(found, rf"^{section}: unavailable \(.+\)$")
        self.assertFalse([x for x in lines if x.startswith("Q")])
        self.assertEqual(self.line("Manager:"), "Manager: none running")
        self.assertEqual(self.line("Last drive:"), "Last drive: 2026-11-18 09:00, 0 passes, drained, cost $-")

    def test_lock_status_failure_is_unavailable_for_status_and_exit_1_for_drive(self):
        blocker = os.path.join(self.s.root, "blocker")
        with open(blocker, "w") as f:
            f.write("")
        env = {"XDG_STATE_HOME": os.path.join(blocker, "state")}
        self.assertRegex(self.line("Manager:", env=env), r"^Manager: unavailable \(lock\.sh status: .+\)$")
        self.assertEqual(self.line("Tasks:", env=env), "Tasks: none")
        self.assertEqual(self.control("drive", env=env).returncode, 1)

    def test_status_reads_only_and_leaves_a_held_lock_alone(self):
        self.write_board(("decision", "Open?", {}, ""))
        self.write_log("20261118-0900", "09:00 ended")
        self.rows("ready")
        for name, held in (("no lock", False), ("held lock", True)):
            with self.subTest(name):
                self.clear_state()
                if held:
                    self.acquire(ALICE)
                before_lock = self.lock(ALICE, "status", self.s.project)
                before = self.hashes()
                self.assertEqual(held, bool(before_lock.stdout.strip()))
                self.status()
                self.assertEqual(self.hashes(), before)
                self.assertEqual(self.lock(ALICE, "status", self.s.project).stdout, before_lock.stdout)

    def test_project_dir_resolves_through_a_symlink_and_repeats_identically(self):
        link = os.path.join(self.s.root, "linked")
        os.symlink(self.s.project, link)
        self.rows("ready", "draft")
        first = self.control("status", project=link)
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(first.stdout.splitlines()[0], os.path.basename(self.s.project))
        self.assertNotEqual(os.path.basename(self.s.project), "linked")
        self.assertEqual(self.control("status").stdout, first.stdout)

    def test_not_a_project_dir_exits_2(self):
        missing = os.path.join(self.s.root, "nope")
        done = self.control("status", project=missing)
        self.assertEqual(done.returncode, 2)
        self.assertIn(f"not a project dir: {missing}", done.stderr)
        self.assertEqual(done.stdout, "")

    def test_status_rejects_a_file_and_a_dir_without_a_task_graph(self):
        projects = os.path.dirname(self.s.project)
        afile = os.path.join(projects, "afile")
        with open(afile, "w") as f:
            f.write("x")
        empty = os.path.join(projects, "empty")
        os.mkdir(empty)
        for name, path in (("a file", afile), ("no TASK-GRAPH.md", empty)):
            with self.subTest(name):
                done = self.control("status", project=path)
                self.assertEqual(done.returncode, 2)
                self.assertIn(f"not a project dir: {path}", done.stderr)
                self.assertEqual(done.stdout, "")


if __name__ == "__main__":
    unittest.main()

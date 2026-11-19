import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase

sys.path.insert(0, os.path.join(PLUGIN_ROOT, "bot"))
import board  # noqa: E402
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
            ("status", ("status",)),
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
        with mock.patch.object(tempfile, "tempdir", self.s.env["TMPDIR"]), board.locked(self.backlog):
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


if __name__ == "__main__":
    unittest.main()

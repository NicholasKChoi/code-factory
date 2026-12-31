"""Acceptance cases for scripts/runlog.py on a scratch state dir."""
import contextlib
import datetime
import io
import os
import subprocess
import sys
from unittest import mock

from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase

SCRIPT = os.path.join(PLUGIN_ROOT, "scripts", "runlog.py")
sys.path.insert(0, os.path.join(PLUGIN_ROOT, "scripts"))
import runlog  # noqa: E402

STAMP = "20261128-101530"
FIXED = datetime.datetime(2026, 11, 28, 10, 15, 30)


class RunlogCase(ScratchCase):
    def setUp(self):
        super().setUp()
        self.reports = os.path.join(self.s.project, "reports")
        os.makedirs(self.reports)
        graph = os.path.join(self.s.project, "TASK-GRAPH.md")
        self.s.run("scripts/graph.py", graph, "add", "id=ENG-1", "status=ready", check=True)
        self.s.run("scripts/graph.py", graph, "add", "id=ENG-2", "status=integrated", check=True)

    def open(self, mode="drive"):
        p = subprocess.run([sys.executable, SCRIPT, "open", self.s.project, mode], env=self.s.env,
                           capture_output=True, text=True, timeout=TIMEOUT)
        return p

    def opened(self, mode="drive"):
        p = self.open(mode)
        self.assertEqual(p.returncode, 0, p.stderr)
        path, how = p.stdout.rstrip("\n").split(" ", 1)[1].rsplit(" ", 1)
        return path, how

    def open_fixed(self, mode="run"):
        out, err = io.StringIO(), io.StringIO()
        fake = mock.Mock(wraps=datetime.datetime)
        fake.now.return_value = FIXED
        with mock.patch.object(runlog.datetime, "datetime", fake), contextlib.redirect_stdout(out), \
                contextlib.redirect_stderr(err):
            code = runlog.main(["open", self.s.project, mode])
        return code, out.getvalue()

    def write_log(self, name, text, mtime=None):
        path = os.path.join(self.reports, name)
        with open(path, "w") as f:
            f.write(text)
        if mtime is not None:
            os.utime(path, (mtime, mtime))
        return path

    def read(self, path):
        with open(path) as f:
            return f.read()


class CreateTest(RunlogCase):
    def test_creates_with_the_header_lines(self):
        path, how = self.opened("drive")
        self.assertEqual(how, "created")
        self.assertEqual(os.path.dirname(path), self.reports)
        self.assertRegex(os.path.basename(path), r"^run-\d{8}-\d{6}\.md$")
        self.assertEqual(self.read(path), "mode: drive\nquestionBoard: false\nENG-1\tready\nENG-2\tintegrated\n")

    def test_question_board_comes_from_project_md(self):
        with open(os.path.join(self.s.project, "PROJECT.md"), "w") as f:
            f.write("---\nslug: test\nquestionBoard: true   # board\n---\n")
        path, _ = self.opened()
        self.assertEqual(self.read(path).splitlines()[1], "questionBoard: true")

    def test_questions_says_where_this_session_asks_and_the_log_records_it(self):
        path = os.path.join(self.s.project, "PROJECT.md")
        chat = "false (CODE_FACTORY_QUESTIONS=chat)"
        for value, env, want in (
                (None, {}, "false"), ("true", {}, "true"), ("true", {"CODE_FACTORY_QUESTIONS": ""}, "true"),
                ("true", {"CODE_FACTORY_QUESTIONS": "board"}, "true"), ("false", {"CODE_FACTORY_QUESTIONS": "board"}, "false"),
                ("true", {"CODE_FACTORY_QUESTIONS": "chat"}, chat),
                ("true", {"CODE_FACTORY_QUESTIONS": "chat", "CODE_FACTORY_DRIVE_PASS": "1"}, "true")):
            with self.subTest(value=value, env=env):
                text = f"---\nslug: test\nquestionBoard: {value}\n---\n" if value else "---\nslug: test\n---\n"
                with open(path, "w") as f:
                    f.write(text)
                done = self.s.run("scripts/runlog.py", "questions", self.s.project, env=env)
                self.assertEqual((done.returncode, done.stdout, done.stderr), (0, f"questionBoard: {want}\n", ""))
                self.assertEqual(os.listdir(self.reports), [])
                done = self.s.run("scripts/runlog.py", "open", self.s.project, "run", env=env)
                log = done.stdout.split(" ")[1]
                self.assertEqual(self.read(log).splitlines()[1], f"questionBoard: {want}")
                os.remove(log)
                self.assertEqual(self.read(path), text)

    def test_questions_before_the_project_exists_is_false(self):
        done = self.s.run("scripts/runlog.py", "questions", self.s.project + "-new")
        self.assertEqual((done.returncode, done.stdout), (0, "questionBoard: false\n"), done.stderr)
        self.assertEqual(self.s.run("scripts/runlog.py", "open", self.s.project + "-new", "run").returncode, 2)

    def test_an_unknown_questions_setting_is_exit_2_and_writes_nothing(self):
        for args in (("questions", self.s.project), ("open", self.s.project, "run")):
            with self.subTest(args):
                done = self.s.run("scripts/runlog.py", *args, env={"CODE_FACTORY_QUESTIONS": "discord"})
                self.assertEqual((done.returncode, done.stdout, done.stderr),
                                 (2, "", "runlog.py: CODE_FACTORY_QUESTIONS must be chat or board, got 'discord'\n"))
        self.assertEqual(os.listdir(self.reports), [])

    def test_name_comes_from_the_local_clock(self):
        self.assertEqual(self.open_fixed(), (0, f"log: {self.reports}/run-{STAMP}.md created\n"))


class ResumeTest(RunlogCase):
    def test_a_second_call_resumes_and_writes_nothing(self):
        path, _ = self.opened()
        with open(path, "a") as f:
            f.write("14:02 ENG-1 review: APPROVE -> reviewed\n")
        before = self.read(path)
        self.assertEqual(self.opened("babysit"), (path, "resumed"))
        self.assertEqual(self.read(path), before)

    def test_an_ended_line_in_either_form_starts_a_new_log(self):
        for name, line in (("run-20260101-000000.md", "ended 14:02 drained"),
                           ("run-20260102-000000.md", "14:02 ended")):
            with self.subTest(line):
                old = self.write_log(name, f"mode: run\n{line}\n")
                path, how = self.opened()
                self.assertEqual(self.read(old), f"mode: run\n{line}\n")
                self.assertEqual(how, "created")
                os.remove(path)

    def test_a_line_that_only_mentions_ended_does_not_end_the_log(self):
        old = self.write_log("run-20260101-000000.md", "mode: run\n14:02 issue: the session ended early\n")
        self.assertEqual(self.opened(), (old, "resumed"))

    def test_resume_picks_the_newest_by_name_not_by_mtime(self):
        open_old = self.write_log("run-20260101-000000.md", "mode: run\n", mtime=2_000_000_000)
        ended_new = self.write_log("run-20260102-000000.md", "mode: run\n14:00 ended\n", mtime=1_000_000_000)
        _, how = self.opened()
        self.assertEqual(self.read(open_old), "mode: run\n")
        self.assertEqual(self.read(ended_new), "mode: run\n14:00 ended\n")
        self.assertEqual(how, "created")

    def test_a_suffixed_log_is_newer_than_its_plain_name(self):
        self.write_log(f"run-{STAMP}.md", "mode: run\n", mtime=2_000_000_000)
        newest = self.write_log(f"run-{STAMP}_01.md", "mode: run\n", mtime=1_000_000_000)
        self.write_log("run-20261128-101529.md", "mode: run\n10:15 ended\n", mtime=2_000_000_000)
        self.assertEqual(self.opened(), (newest, "resumed"))


class NoClobberTest(RunlogCase):
    def test_a_taken_name_moves_to_the_next_suffix(self):
        plain = self.write_log(f"run-{STAMP}.md", "taken\n14:00 ended\n")
        first = self.open_fixed()
        self.assertEqual(self.read(plain), "taken\n14:00 ended\n")
        self.assertEqual(first, (0, f"log: {self.reports}/run-{STAMP}_01.md created\n"))
        with open(os.path.join(self.reports, f"run-{STAMP}_01.md"), "a") as f:
            f.write("10:16 ended\n")
        self.assertEqual(self.open_fixed(), (0, f"log: {self.reports}/run-{STAMP}_02.md created\n"))
        self.assertTrue(self.read(os.path.join(self.reports, f"run-{STAMP}_02.md")).startswith("mode: run\n"))

    def test_every_name_taken_is_exit_2_and_writes_nothing(self):
        names = [runlog.log_name(STAMP, n) for n in range(100)]
        for name in names:
            self.write_log(name, f"taken {name}\n00:00 ended\n")
        result = self.open_fixed()
        for name in names:
            self.assertEqual(self.read(os.path.join(self.reports, name)), f"taken {name}\n00:00 ended\n")
        self.assertEqual(sorted(os.listdir(self.reports)), sorted(names))
        self.assertEqual(result, (2, ""))

    def test_create_writes_nothing_and_raises_past_99(self):
        path, f = runlog.create(self.reports, STAMP)
        f.close()
        self.assertEqual((os.path.basename(path), self.read(path)), (f"run-{STAMP}.md", ""))
        for n in range(1, 100):
            self.write_log(runlog.log_name(STAMP, n), "x\n")
        with self.assertRaises(runlog.NamesTaken):
            runlog.create(self.reports, STAMP)


class UsageTest(RunlogCase):
    def test_bad_calls_and_a_malformed_graph_exit_2_and_write_nothing(self):
        cases = [["open", self.s.project], ["shut", self.s.project, "run"], ["open", os.path.relpath(self.s.project), "run"],
                 ["open", self.s.project, ""], ["open", self.s.project, "a\nb"]]
        for argv in cases:
            with self.subTest(argv=argv):
                p = subprocess.run([sys.executable, SCRIPT, *argv], env=self.s.env, capture_output=True,
                                   text=True, timeout=TIMEOUT)
                self.assertEqual((p.returncode, p.stdout), (2, ""))
        with open(os.path.join(self.s.project, "TASK-GRAPH.md"), "a") as f:
            f.write("| ENG-3 | x |\n")
        p = self.open()
        self.assertEqual((p.returncode, p.stdout), (2, ""))
        self.assertIn("TASK-GRAPH.md", p.stderr)
        self.assertEqual(os.listdir(self.reports), [])

import os
import shutil
import subprocess

from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase

HEADER = ("| id | title | milestone | criteria | component | risk | dependsOn | relatesTo | branch | "
          "branchTip | status | reworkCount | pr | ticket |\n"
          "|----|-------|-----------|----------|-----------|------|-----------|-----------|--------|"
          "-----------|--------|-------------|----|--------|\n")
RUN = "https://github.com/o/r/actions/runs/777"
BOARD = os.path.join(PLUGIN_ROOT, "bot", "board.py")


class BacklogCase(ScratchCase):
    def write(self, path, text):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)

    def backlog(self, text):
        self.write(os.path.join(self.s.factory, "BACKLOG.md"), text)

    def project(self, name="test", board=False):
        path = os.path.join(self.s.factory, "projects", name)
        self.write(os.path.join(path, "PROJECT.md"), "---\nquestionBoard: %s\n---\n" % str(board).lower())
        self.write(os.path.join(path, "TASK-GRAPH.md"), HEADER)
        return path

    def ticket(self, path, tid, title="t", status="ready", scope="", source="", file=True):
        rel = "tickets/%s.md" % tid
        with open(os.path.join(path, "TASK-GRAPH.md"), "a") as f:
            f.write("| %s | %s | M6 | | | standard | | | | | %s | | | %s |\n" % (tid, title, status, rel))
        if file:
            self.write(os.path.join(path, rel),
                       "# %s: %s\n\n- **Source**: %s\n\n## Scope\n\n%s\n\n## Diagrams\n\nnone\n"
                       % (tid, title, source, scope))

    def board(self, path, *items):
        """items: (question, body, answer or None); the board cap is 1, so a second open item queues."""
        shutil.copy(os.path.join(PLUGIN_ROOT, "templates", "QUESTIONS.md"), os.path.join(path, "QUESTIONS.md"))
        board = os.path.join(path, "QUESTIONS.md")
        self.write(os.path.join(path, "PROJECT.md"), "---\nquestionBoard: true\nmaxOpenQuestions: 1\n---\n")
        for n, (question, body, answer) in enumerate(items, 1):
            subprocess.run(["python3", BOARD, board, "add", "question=" + question, "kind=decision"],
                           input=body, env=self.s.env, text=True, check=True, capture_output=True,
                           timeout=TIMEOUT)
            if answer:
                subprocess.run(["python3", BOARD, board, "answer", "Q%d" % n, "test"], input=answer,
                               env=self.s.env, text=True, check=True, capture_output=True, timeout=TIMEOUT)

    def call(self, *args):
        return subprocess.run(["python3", os.path.join(PLUGIN_ROOT, "scripts", "backlog.py"), *args],
                              env=self.s.env, capture_output=True, text=True, timeout=TIMEOUT)

    def match(self, finding, project=None, code=0):
        done = self.call("match", project or self.s.project, finding)
        self.assertEqual(done.returncode, code, done.stderr)
        return done.stdout.strip(), done.stderr


class MatchTableTest(BacklogCase):
    def test_match_table(self):
        # finding, item text, expected line
        rows = [
            ("same file, shared symbol", "`a/x.py` `foo` fails", "a/x.py has `foo` and `bar`", "match backlog 1"),
            ("same file, symbols with none shared", "`a/x.py` `foo` fails", "a/x.py `bar`", "file"),
            ("finding names a symbol, item only the file", "`a/x.py` `foo` fails", "a/x.py rework", "file"),
            ("finding names only the file, item a symbol", "a/x.py rework", "`a/x.py` `foo`", "file"),
            ("both name only the file", "a/x.py rework", "a/x.py is slow", "match backlog 1"),
            ("shared symbol, no shared file", "`a/x.py` `foo`", "`b/y.py` `foo`", "file"),
            ("nothing shared", "`a/x.py` `foo`", "`b/y.py` `bar`", "file"),
            ("same issue number, other files", "`a/x.py` see #42", "`b/y.py` is #42", "match backlog 1"),
            ("same issue number, no files", "see #42", "is #42", "match backlog 1"),
            ("different issue number", "see #42", "is #43", "file"),
            ("same run by number", "failed " + RUN, "run %s/job/9 red" % RUN, "match backlog 1"),
            ("run number is not an issue number", "see #777", "failed " + RUN, "file"),
            ("GHSA case-insensitive", "GHSA-abcd-1234-wxyz in `a/x.py`", "ghsa-ABCD-1234-WXYZ", "match backlog 1"),
            ("different GHSA", "GHSA-abcd-1234-wxyz", "GHSA-abcd-1234-wxyy", "file"),
            ("no file and no id", "an idea about `foo`", "an idea about `foo`", "file"),
            ("any shared file of several", "`a/x.py` `b/y.py`", "`c/z.py` `b/y.py`", "match backlog 1"),
            ("symbols compare flat across files", "`a/x.py` is slow\n`b/y.py`: `foo` breaks",
             "`a/x.py` `foo`", "match backlog 1"),
            ("file with line and backticks is the bare file", "`a/x.py:12` broke", "a/x.py is slow",
             "match backlog 1"),
            ("sentence-final period", "it is in a/x.py.", "see a/x.py", "match backlog 1"),
            ("name() is the symbol name", "a/x.py `foo()`", "a/x.py `foo`", "match backlog 1"),
            ("name() differs from another name", "a/x.py `foo()`", "a/x.py `bar`", "file"),
            ("bare name() is a symbol", "a/x.py foo() fails", "a/x.py `foo`", "match backlog 1"),
            ("a URL is not a file", "see https://example.com/docs/x", "see https://example.com/docs/x", "file"),
            ("a known extension is a file", "x.md", "see x.md", "match backlog 1"),
            ("files compare by exact string", "a/x.py", "b/x.py", "file"),
        ]
        for name, finding, item, want in rows:
            with self.subTest(name):
                self.backlog("- " + item + "\n")
                self.project()
                self.assertEqual(self.match(finding)[0], want)


class ExtractionAndOrderTest(BacklogCase):
    def test_ticket_source_line_matches_by_id_only(self):
        proj = self.project()
        self.ticket(proj, "T-1", scope="touches `a/x.py`", source="issue #42 and `s/only.py` `sym`")
        for finding, want in [
            ("see #42", "match ticket T-1"),
            ("a/x.py", "match ticket T-1"),
            ("s/only.py `sym`", "file"),
            ("s/only.py", "file"),
        ]:
            with self.subTest(finding):
                self.assertEqual(self.match(finding)[0], want)

    def test_ticket_run_url_in_source_matches_by_number(self):
        proj = self.project()
        self.ticket(proj, "T-1", source=RUN)
        self.assertEqual(self.match("failed %s/job/3" % RUN)[0], "match ticket T-1")

    def test_ticket_title_and_scope_are_compared_not_the_rest(self):
        proj = self.project()
        self.ticket(proj, "T-1", title="fix `foo` in a/x.py", scope="nothing")
        self.ticket(proj, "T-2", title="other", scope="b/y.py")
        with open(os.path.join(proj, "tickets", "T-2.md"), "a") as f:
            f.write("\nmore text c/z.py\n")
        self.assertEqual(self.match("a/x.py `foo`")[0], "match ticket T-1")
        self.assertEqual(self.match("b/y.py")[0], "match ticket T-2")
        self.assertEqual(self.match("c/z.py")[0], "file")

    def test_ticket_out_of_scope_paragraph_is_not_compared(self):
        proj = self.project()
        self.ticket(proj, "T-1", title="work", scope="touches `a/x.py`\n\n**Out of scope:** `b/y.py`, #55")
        self.assertEqual(self.match("a/x.py")[0], "match ticket T-1")
        self.assertEqual(self.match("b/y.py")[0], "file")
        self.assertEqual(self.match("see #55")[0], "file")

    def test_ticket_title_and_scope_ids_are_compared(self):
        proj = self.project()
        self.ticket(proj, "T-3", title="regress #99", scope="and #100")
        self.assertEqual(self.match("see #99")[0], "match ticket T-3")
        self.assertEqual(self.match("see #100")[0], "match ticket T-3")

    def test_backlog_beats_ticket_and_first_bullet_wins(self):
        proj = self.project()
        self.ticket(proj, "T-1", scope="a/x.py")
        self.assertEqual(self.match("a/x.py")[0], "match ticket T-1")
        self.backlog("# Backlog\n\n- other\n- first a/x.py\n  more\n- second a/x.py\n")
        self.assertEqual(self.match("a/x.py")[0], "match backlog 4")

    def test_multi_line_bullet_reports_first_line_and_compares_continuation(self):
        self.project()
        self.backlog("- unrelated\n\n- idea\n  continued in `a/x.py`\n    `foo`\n- tail\n")
        self.assertEqual(self.match("`a/x.py` `foo`")[0], "match backlog 3")
        self.assertEqual(self.match("tail text a/x.py `bar`")[0], "file")

    def test_ticket_beats_board(self):
        proj = self.project()
        self.board(proj, ("a/x.py q", "", None))
        self.assertEqual(self.match("a/x.py")[0], "match board Q1")
        self.ticket(proj, "T-1", scope="a/x.py")
        self.assertEqual(self.match("a/x.py")[0], "match ticket T-1")

    def test_closed_tickets_are_skipped_and_other_projects_are_read(self):
        proj = self.project()
        for n, status in enumerate(("integrated", "superseded", "discarded")):
            self.ticket(proj, "T-%d" % n, status=status, scope="a/x.py")
        self.assertEqual(self.match("a/x.py")[0], "file")
        self.ticket(self.project("other"), "O-1", status="in_progress", scope="a/x.py")
        self.assertEqual(self.match("a/x.py")[0], "match ticket O-1")

    def test_board_answered_is_skipped_and_queued_is_compared(self):
        proj = self.project(board=True)
        self.board(proj, ("a/x.py answered", "", "yes"), ("b/y.py open", "", None),
                   ("c/z.py queued", "body `foo`", None))
        listed = {l.split("\t")[0]: l.split("\t")[2] for l in subprocess.run(
            ["python3", BOARD, os.path.join(proj, "QUESTIONS.md"), "list"], env=self.s.env,
            capture_output=True, text=True, check=True, timeout=TIMEOUT).stdout.splitlines()}
        self.assertEqual((listed["Q1"], listed["Q3"]), ("answered", "queued"))
        self.assertEqual(self.match("a/x.py")[0], "file")
        self.assertEqual(self.match("b/y.py")[0], "match board Q2")
        self.assertEqual(self.match("`c/z.py` `foo`")[0], "match board Q3")

    def test_board_compares_question_and_body(self):
        proj = self.project(board=True)
        self.board(proj, ("fix a/x.py now", "details for #42", None))
        self.assertEqual(self.match("a/x.py")[0], "match board Q1")
        self.assertEqual(self.match("see #42")[0], "match board Q1")


class StateTest(BacklogCase):
    def test_board_off_or_missing(self):
        proj = self.project(board=True)
        self.board(proj, ("a/x.py", "", None))
        self.assertEqual(self.match("a/x.py")[0], "match board Q1")
        self.write(os.path.join(proj, "PROJECT.md"), "---\nquestionBoard: false\n---\n")
        self.assertEqual(self.match("a/x.py"), ("file", ""))
        self.write(os.path.join(proj, "PROJECT.md"), "---\nquestionBoard: true\n---\n")
        os.remove(os.path.join(proj, "QUESTIONS.md"))
        self.assertIn("QUESTIONS.md", self.match("a/x.py")[1])

    def test_malformed_graph_row_exits_2(self):
        proj = self.project()
        with open(os.path.join(proj, "TASK-GRAPH.md"), "a") as f:
            f.write("| T-1 | short row |\n")
        done = self.call("match", proj, "a/x.py")
        self.assertEqual((done.returncode, done.stdout), (2, ""))
        self.assertIn("TASK-GRAPH.md", done.stderr)

    def test_missing_backlog_and_missing_ticket_file_do_not_fail(self):
        proj = self.project()
        self.ticket(proj, "T-1", title="fix a/x.py", file=False)
        if os.path.exists(os.path.join(self.s.factory, "BACKLOG.md")):
            os.remove(os.path.join(self.s.factory, "BACKLOG.md"))
        out, err = self.match("a/x.py")
        self.assertEqual(out, "match ticket T-1")
        self.assertIn("T-1", err)

    def test_usage_errors(self):
        proj = self.project()
        for args in [(), ("match", proj), ("match", proj, "a", "b"), ("match", proj + "-none", "a"),
                     ("tag",), ("tag", "a", "b"), ("nope", "1", "2", "3", "4", "5", "6")]:
            with self.subTest(args=args):
                done = self.call(*args)
                self.assertEqual((done.returncode, done.stdout), (2, ""))


class TagTest(BacklogCase):
    def test_tag(self):
        for text, want in [
            ("(milestone) x", "milestone"),
            ("(standalone bug) x", "standalone bug"),
            ("(standalone chore) x", "standalone chore"),
            ("(debug) x", "debug"),
            ("(docs) x", "docs"),
            ("- see page (debug) blank", "debug"),
            ("- [follow-up ENG-1] (docs) x", "docs"),
            ("- (maybe) idea", "none"),
            ("- idea\n  (debug) continued", "none"),
            ("- (docs) a (milestone) b", "docs"),
            ("- (milestone) a (docs) b", "milestone"),
            ("- no tag", "none"),
        ]:
            with self.subTest(text=text):
                done = self.call("tag", text)
                self.assertEqual((done.returncode, done.stdout), (0, want + "\n"), done.stderr)


class TallyTest(BacklogCase):
    def test_line(self):
        done = self.call("tally", "1", "2", "3", "4", "5", "6")
        self.assertEqual(done.stdout,
                         "triage: found 1 untagged, tagged 2, filed 3, asked 4, left 5, queued 6\n")
        self.assertEqual(done.returncode, 0)

    def test_bad_arguments(self):
        for args in [("1", "2", "3", "4", "5"), ("1", "2", "3", "4", "5", "6", "7"), ("-1", "0", "0", "0", "0", "0"),
                     ("a1", "0", "0", "0", "0", "0"), ("1.5", "0", "0", "0", "0", "0"),
                     ("+3", "0", "0", "0", "0", "0"), ("1_0", "0", "0", "0", "0", "0"),
                     ("\u0663", "0", "0", "0", "0", "0")]:
            with self.subTest(args=args):
                done = self.call("tally", *args)
                self.assertEqual((done.returncode, done.stdout), (2, ""))

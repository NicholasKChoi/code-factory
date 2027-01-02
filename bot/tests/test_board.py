import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from datetime import datetime, timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import board  # noqa: E402
from state_home import isolate  # noqa: E402


setUpModule = isolate


ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
TEMPLATE = os.path.join(ROOT, "templates", "QUESTIONS.md")
SCRIPT = os.path.join(ROOT, "bot", "board.py")
NOW = datetime(2026, 10, 30, 14, 2, tzinfo=timezone.utc)


def read(path):
    with open(path) as f:
        return f.read()


def waits_on_flock(proc, timeout=10):
    """True once /proc/locks lists proc as a blocked FLOCK waiter (a `->` line); False when proc
    exits first or on timeout."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline and proc.poll() is None:
        for line in read("/proc/locks").splitlines():
            parts = line.split()
            if parts[1:3] == ["->", "FLOCK"] and parts[5] == str(proc.pid):
                return True
        time.sleep(0.02)
    return False

SAMPLE = """# Sim: Questions

Intro text.

next: Q8

## Q6: Who builds automatic houses?
kind: decision
blocks: M2
options: A) 1 from wood | B) 1 from food
recommendation: A: wood is idle early
research: reports/M2-research-2.md

Houses are placed automatically.
Keep  odd   spacing here.

### Answer

## Q7: Gather-rate convention
kind: decision
blocks: M2, SGS-014
thread: 111

Why it matters.

### Answer
B
"""


class Parse(unittest.TestCase):
    def test_roundtrip_is_exact(self):
        self.assertEqual(board.parse(SAMPLE).render(), SAMPLE)

    def test_template_roundtrips_and_has_no_items(self):
        text = read(TEMPLATE)
        b = board.parse(text)
        self.assertEqual(b.items, [])
        self.assertEqual(b.render(), text)

    def test_fields_body_answer(self):
        b = board.parse(SAMPLE)
        q6, q7 = b.items
        self.assertEqual(q6.question, "Who builds automatic houses?")
        self.assertEqual(q6.fields["options"], "A) 1 from wood | B) 1 from food")
        self.assertIn("Keep  odd   spacing here.", q6.body)
        self.assertEqual(q6.answer, "")
        self.assertEqual(q7.answer, "B")
        self.assertEqual(q7.fields["thread"], "111")


class Edit(unittest.TestCase):
    def test_answer_touches_only_its_item(self):
        b = board.parse(SAMPLE)
        self.assertEqual(board.set_answer(b, "Q6", "A", "discord", "222", NOW), "set")
        out = b.render()
        q7_start = SAMPLE.index("## Q7")
        self.assertTrue(out.endswith(SAMPLE[q7_start:]))
        self.assertTrue(out.startswith(SAMPLE[:SAMPLE.index("## Q6")]))
        q6 = board.parse(out).get("Q6")
        self.assertEqual(q6.answer, "A")
        self.assertEqual(q6.fields["answered"], "2026-10-30T14:02Z discord")
        self.assertEqual(q6.fields["thread"], "222")
        self.assertIn("Keep  odd   spacing here.", q6.body)

    def test_same_answer_twice_is_unchanged(self):
        b = board.parse(SAMPLE)
        board.set_answer(b, "Q6", "A", "discord", now=NOW)
        once = b.render()
        later = datetime(2026, 10, 31, tzinfo=timezone.utc)
        self.assertEqual(board.set_answer(b, "Q6", "A", "discord", now=later), "unchanged")
        self.assertEqual(b.render(), once)

    def test_revised_answer_replaces(self):
        b = board.parse(SAMPLE)
        self.assertEqual(board.set_answer(b, "Q7", "A after all", "discord", "111", NOW), "set")
        self.assertEqual(board.parse(b.render()).get("Q7").answer, "A after all")

    def test_multiline_answer_with_headings_stays_one_item(self):
        b = board.parse(SAMPLE)
        text = "Option B.\n\n## Q99: not a question\n### Answer\nsecond paragraph"
        board.set_answer(b, "Q6", text, "discord", now=NOW)
        again = board.parse(b.render())
        self.assertEqual([i.id for i in again.items], ["Q6", "Q7"])
        self.assertIn("second paragraph", again.get("Q6").answer)
        self.assertIn("\\## Q99", again.get("Q6").answer)
        self.assertEqual(again.get("Q7").answer, "B")

    def test_deleted_question_is_gone(self):
        b = board.parse(SAMPLE)
        board.delete(b, "Q6")
        self.assertEqual(board.set_answer(b, "Q6", "A", "discord", now=NOW), "gone")
        self.assertEqual([i.id for i in board.parse(b.render()).items], ["Q7"])

    def test_reply_from_another_thread_is_gone(self):
        b = board.parse(SAMPLE)
        self.assertEqual(board.set_answer(b, "Q7", "A", "discord", "999", NOW), "gone")
        self.assertEqual(b.render(), SAMPLE)

    def test_add_uses_next_and_never_reuses_ids(self):
        b = board.parse(SAMPLE)
        board.delete(b, "Q7")
        qid = board.add(b, "Which triggers in v1?", {"kind": "decision", "blocks": "M2"}, "Body.")
        self.assertEqual(qid, "Q8")
        out = board.parse(b.render())
        self.assertEqual([i.id for i in out.items], ["Q6", "Q8"])
        self.assertIn("next: Q9", out.preamble)
        self.assertEqual(out.get("Q8").body.strip(), "Body.")
        self.assertEqual(board.parse(out.render()).render(), out.render())

    def test_add_to_template(self):
        b = board.parse(read(TEMPLATE))
        self.assertEqual(board.add(b, "First?", {"kind": "confirmation"}), "Q1")
        self.assertEqual(board.add(b, "Second?", {"kind": "decision"}), "Q2")
        out = board.parse(b.render())
        self.assertEqual([i.id for i in out.items], ["Q1", "Q2"])
        self.assertIn("next: Q3", out.preamble)

    def test_set_field_and_delete_field(self):
        b = board.parse(SAMPLE)
        board.set_fields(b, "Q7", {"thread": "", "research": "reports/x.md"})
        q7 = board.parse(b.render()).get("Q7")
        self.assertNotIn("thread", q7.fields)
        self.assertEqual(list(q7.fields), ["kind", "blocks", "research"])

    def test_followup_takes_one_question_id_and_sits_before_thread(self):
        b = board.parse(SAMPLE)
        qid = board.add(b, "Net of what?", {"thread": "333", "followup": "Q118", "kind": "decision"})
        board.set_fields(b, "Q7", {"followup": "Q6"})
        out = board.parse(b.render())
        self.assertEqual(list(out.get(qid).fields.items()),
                         [("kind", "decision"), ("followup", "Q118"), ("thread", "333")])
        self.assertEqual(list(out.get("Q7").fields), ["kind", "blocks", "followup", "thread"])
        board.set_fields(out, "Q7", {"followup": ""})
        self.assertNotIn("followup", out.get("Q7").fields)
        for bad in ("118", "Q118 ", "q118", "Q", "Q1,Q2", "Q1x"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    board.add(b, "Again?", {"followup": bad})
                with self.assertRaises(ValueError):
                    board.set_fields(b, "Q6", {"followup": bad})
        self.assertNotIn("followup", b.get("Q6").fields)

    def test_links_are_deduplicated_in_first_seen_order_and_sit_after_research(self):
        b = board.parse(SAMPLE)
        urls = "https://c.example/3 https://a.example/1 https://c.example/3 https://b.example/2"
        qid = board.add(b, "Which?", {"links": urls, "kind": "decision", "research": "r.md", "priority": "low",
                                      "thread": "9"})
        board.set_fields(b, "Q7", {"links": urls})
        out = board.parse(b.render())
        want = "https://c.example/3 https://a.example/1 https://b.example/2"
        self.assertEqual(out.get(qid).fields["links"], want)
        self.assertEqual(out.get("Q7").fields["links"], want)
        self.assertEqual(list(out.get(qid).fields), ["kind", "research", "links", "priority", "thread"])
        self.assertEqual(list(out.get("Q7").fields), ["kind", "blocks", "links", "thread"])
        board.set_fields(out, "Q7", {"links": ""})
        self.assertNotIn("links", out.get("Q7").fields)

    def test_links_take_five_distinct_https_urls_and_nothing_else(self):
        five = " ".join(f"https://x.example/{n}" for n in range(5))
        b = board.parse(SAMPLE)
        board.add(b, "Five?", {"links": five})
        board.set_fields(b, "Q6", {"links": five})
        self.assertEqual(b.get("Q6").fields["links"], five)
        board.set_fields(b, "Q7", {"links": five + " https://x.example/0"})
        self.assertEqual(b.get("Q7").fields["links"], five)
        before = b.render()
        for bad in ("http://x.example", "reports/x.md", "https://a.example/1 reports/x.md",
                    five + " https://x.example/5"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    board.add(b, "Again?", {"links": bad})
                with self.assertRaises(ValueError):
                    board.set_fields(b, "Q7", {"links": bad})
        self.assertEqual(b.render(), before)

    def test_digest_takes_one_to_six_entries_with_a_priority_only_on_bug_and_chore(self):
        ds = [f"{n:012x}" for n in range(1, 8)]
        b = board.parse(SAMPLE)
        good = [f"{ds[0]}=docs", f"{ds[0]}=bug", f"{ds[0]}=bug/blocker", f"{ds[0]}=chore/low",
                f"{ds[0]}=debug {ds[1]}=milestone {ds[2]}=drop {ds[3]}=chore/high {ds[4]}=bug/medium {ds[5]}=docs"]
        for value in good:
            with self.subTest(value=value):
                qid = board.add(b, "Triage?", {"digest": value})
                self.assertEqual(b.get(qid).fields["digest"], value)
                board.set_fields(b, "Q7", {"digest": value})
                self.assertEqual(b.get("Q7").fields["digest"], value)
        before = b.render()
        bad = [" ".join(f"{d}=docs" for d in ds), f"{ds[0]}=feature", f"{ds[0]}=bug/urgent", f"{ds[0]}=BUG",
               f"{ds[0]}=docs/low", f"{ds[0]}=debug/low", f"{ds[0]}=milestone/high", f"{ds[0]}=drop/low",
               ds[0], f"{ds[0]}:bug", ds[0][:11] + "=bug", ds[0] + "0=bug", ds[0].upper()[:11] + "G=bug",
               f"{ds[0]}=bug {ds[0]}=docs", f"{ds[0]}=bug {ds[0]}=bug", f"{ds[0]}=bug  {ds[1]}=bug",
               f"{ds[0]}=bug,{ds[1]}=bug", f"{ds[0]}=bug/"]
        for value in bad:
            with self.subTest(value=value):
                with self.assertRaises(ValueError) as caught:
                    board.add(b, "Again?", {"digest": value})
                self.assertIn("digest", str(caught.exception))
                with self.assertRaises(ValueError):
                    board.set_fields(b, "Q7", {"digest": value})
        self.assertEqual(b.render(), before)
        board.set_fields(b, "Q7", {"digest": ""})
        self.assertNotIn("digest", b.get("Q7").fields)

    def test_auto_takes_off_or_a_real_utc_minute(self):
        b = board.parse(SAMPLE)
        for value in ("off", "2027-02-28T10:00Z", "2028-02-29T23:59Z", "2027-01-01T00:00Z"):
            with self.subTest(value=value):
                board.set_fields(b, "Q7", {"auto": value})
                self.assertEqual(b.get("Q7").fields["auto"], value)
                self.assertEqual(board.parse(b.render()).get("Q7").fields["auto"], value)
        before = b.render()
        for value in ("2027-02-28T10:00", "2027-02-28T10:00:00Z", "2027-02-30T10:00Z", "2027-02-29T10:00Z",
                      "2027-02-28T24:00Z", "2027-02-28T10:60Z", "2027-13-01T10:00Z", "OFF", "never", "off ",
                      "2027-02-28 10:00Z", "2027-2-28T10:00Z", "\u0662027-02-28T10:00Z"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError) as caught:
                    board.add(b, "Again?", {"auto": value})
                self.assertIn("auto", str(caught.exception))
                with self.assertRaises(ValueError):
                    board.set_fields(b, "Q7", {"auto": value})
        self.assertEqual(b.render(), before)

    def test_digest_and_auto_sit_after_criterion_and_before_thread_whatever_the_insertion_order(self):
        digest = "0123456789ab=bug/high"
        b = board.parse(SAMPLE)
        first = board.add(b, "One?", {"thread": "9", "auto": "off", "digest": digest, "criterion": "M1.2"})
        second = board.add(b, "Two?", {"auto": "off"})
        board.set_fields(b, second, {"thread": "4"})
        board.set_fields(b, second, {"digest": digest})
        board.set_fields(b, second, {"criterion": "M1.2"})
        out = board.parse(b.render())
        for qid in (first, second):
            self.assertEqual(list(out.get(qid).fields), ["criterion", "digest", "auto", "thread"])

    def test_newline_in_field_is_refused(self):
        b = board.parse(SAMPLE)
        with self.assertRaises(ValueError):
            board.set_fields(b, "Q6", {"blocks": "M2\nM3"})
        with self.assertRaises(ValueError):
            board.add(b, "two\nlines", {})


GRAPH = """# Sim: Task graph

| id | title | status |
|----|-------|--------|
| SGS-014 | Gather-rate data file | draft |
"""

MILESTONES = """# Sim: Milestones

## M2: AoE4 Build Order Simulator (English)

| id | criterion | kind | covered by | status |
|----|-----------|------|------------|--------|
| M2.1 | Simulates an English build order to the second, from versioned data files only | code | | open |
"""


class Gloss(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        for name, text in [("TASK-GRAPH.md", GRAPH), ("MILESTONES.md", MILESTONES),
                           ("ARCHIVE.md", "| id | title |\n|----|-------|\n| SGS-003 | Old task |\n")]:
            with open(os.path.join(self.dir, name), "w") as f:
                f.write(text)
        self.names = board.load_names(self.dir)

    def tearDown(self):
        shutil.rmtree(self.dir)

    def test_names_from_graph_archive_and_milestones(self):
        self.assertEqual(self.names["SGS-014"], "Gather-rate data file")
        self.assertEqual(self.names["SGS-003"], "Old task")
        self.assertEqual(self.names["M2"], "AoE4 Build Order Simulator (English)")
        self.assertTrue(self.names["M2.1"].startswith("Simulates an English"))
        self.assertNotIn("----", self.names)

    def test_gloss(self):
        self.assertEqual(board.gloss("SGS-014, M2, XYZ-1", self.names),
                         "SGS-014 (Gather-rate data file), M2 (AoE4 Build Order Simulator (English)), XYZ-1")
        once = board.gloss("SGS-014", self.names)
        self.assertEqual(board.gloss(once, self.names), once)
        long = board.gloss("M2.1", self.names)
        self.assertTrue(long.endswith("…)"))
        self.assertLessEqual(len(long), len("M2.1 ()") + board.GLOSS_MAX)

    def test_add_and_set_gloss_blocks(self):
        b = board.parse(SAMPLE)
        qid = board.add(b, "Q?", {"blocks": "SGS-014"}, names=self.names)
        self.assertEqual(b.get(qid).fields["blocks"], "SGS-014 (Gather-rate data file)")
        board.set_fields(b, "Q6", {"blocks": "M2, SGS-003"}, self.names)
        self.assertEqual(b.get("Q6").fields["blocks"],
                         "M2 (AoE4 Build Order Simulator (English)), SGS-003 (Old task)")

    def test_cli_glosses_from_files_beside_the_board(self):
        path = os.path.join(self.dir, "QUESTIONS.md")
        shutil.copy(TEMPLATE, path)
        r = subprocess.run([sys.executable, SCRIPT, path, "add", "question=Which rates?",
                            "blocks=SGS-014"], input="", capture_output=True, text=True)
        self.assertEqual(r.stdout.strip(), "Q1", r.stderr)
        self.assertIn("blocks: SGS-014 (Gather-rate data file)", read(path))


class File(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.path = os.path.join(self.dir, "QUESTIONS.md")
        with open(self.path, "w") as f:
            f.write(SAMPLE)

    def tearDown(self):
        shutil.rmtree(self.dir)

    def run_cli(self, *args, stdin="", env=None):
        return subprocess.run([sys.executable, SCRIPT, self.path, *args], input=stdin,
                              capture_output=True, text=True, env=env)

    def assert_one_line_error(self, r, path):
        lines = r.stderr.splitlines()
        self.assertEqual((r.returncode, r.stdout, len(lines)), (1, "", 1), r.stderr)
        self.assertIn(path, lines[0])
        self.assertNotIn("Traceback", r.stderr)

    def test_cli_refuses_bad_links_and_leaves_the_board_unchanged(self):
        with open(self.path) as f:
            before = f.read()
        six = " ".join(f"https://x.example/{n}" for n in range(6))
        for bad in ("http://x.example", "reports/x.md", six):
            with self.subTest(bad=bad):
                for args in (("add", "question=Q?", "links=" + bad), ("set", "Q6", "links=" + bad)):
                    r = self.run_cli(*args)
                    self.assertEqual((r.returncode, r.stdout), (1, ""), r.stderr)
                    self.assertIn("links", r.stderr)
                    with open(self.path) as f:
                        self.assertEqual(f.read(), before)
        r = self.run_cli("set", "Q6", "links=https://x.example/1")
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_noop_update_leaves_file_alone(self):
        before = os.stat(self.path).st_mtime_ns
        board.update(self.path, lambda b: board.set_answer(b, "Q7", "B", "discord", "111"))
        self.assertEqual(os.stat(self.path).st_mtime_ns, before)

    def test_concurrent_answers_all_land(self):
        def answer(qid, text):
            board.update(self.path, lambda b: board.set_answer(b, qid, text, "discord"))

        threads = [threading.Thread(target=answer, args=(q, t))
                   for q, t in [("Q6", "A"), ("Q7", "A"), ("Q6", "A")]]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        b = board.parse(read(self.path))
        self.assertEqual((b.get("Q6").answer, b.get("Q7").answer), ("A", "A"))
        self.assertEqual(os.listdir(self.dir), ["QUESTIONS.md"])

    def test_cli_flow(self):
        r = self.run_cli("add", "question=Pinned patch or several?", "kind=decision",
                         "blocks=M2", stdin="Patches change numbers.\n")
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "Q8"), r.stderr)
        self.assertEqual(self.run_cli("set", "Q8", "thread=333").returncode, 0)
        r = self.run_cli("answer", "Q8", "discord", "333", stdin="One pinned patch.\n")
        self.assertEqual(r.stdout.strip(), "set", r.stderr)
        r = self.run_cli("list")
        self.assertIn("Q8\tdecision\tanswered\tM2\tPinned patch or several?", r.stdout)
        r = self.run_cli("get", "Q8")
        self.assertIn("thread=333", r.stdout)
        self.assertIn("One pinned patch.", r.stdout)
        self.assertEqual(self.run_cli("delete", "Q8").returncode, 0)
        self.assertEqual(self.run_cli("answer", "Q8", "discord", stdin="x").stdout.strip(), "gone")

    def test_cli_errors(self):
        self.assertEqual(self.run_cli("get", "Q42").returncode, 1)
        self.assertEqual(self.run_cli("set", "Q6", "nokey").returncode, 1)
        self.assertEqual(self.run_cli("answer", "Q6", "discord", stdin="  ").returncode, 1)
        self.assertEqual(self.run_cli("bogus").returncode, 1)

    def test_delete_unanswered_refuses_an_answered_item(self):
        self.assertEqual(board.parse(SAMPLE).get("Q7").answer, "B")
        self.assertEqual(board.parse(SAMPLE).get("Q6").answer, "")
        for name, args, code, gone in (
                ("answered, guarded", ["Q7", "--unanswered"], 3, None),
                ("unanswered, guarded", ["Q6", "--unanswered"], 0, "Q6"),
                ("answered, unguarded", ["Q7"], 0, "Q7")):
            with self.subTest(name):
                with open(self.path, "w") as f:
                    f.write(SAMPLE)
                r = self.run_cli("delete", *args)
                self.assertEqual(r.returncode, code, r.stderr)
                ids = [i.id for i in board.parse(read(self.path)).items]
                if gone is None:
                    self.assertEqual(read(self.path), SAMPLE)
                    self.assertIn("Q7", r.stderr)
                else:
                    self.assertEqual(ids, [q for q in ("Q6", "Q7") if q != gone])

    def test_delete_rejects_a_missing_item_and_an_unknown_flag_with_exit_1_and_the_board_unchanged(self):
        for name, args in (("missing item, guarded", ["Q99", "--unanswered"]),
                           ("unknown flag", ["Q6", "--bogus"])):
            with self.subTest(name):
                with open(self.path, "w") as f:
                    f.write(SAMPLE)
                r = self.run_cli("delete", *args)
                self.assertEqual(r.returncode, 1, r.stderr)
                self.assertEqual(read(self.path), SAMPLE)

    def test_delete_unanswered_sees_an_answer_written_while_it_waits_on_the_lock(self):
        with board.locked(self.path):
            child = subprocess.Popen([sys.executable, SCRIPT, self.path, "delete", "Q6", "--unanswered"],
                                     stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                     stderr=subprocess.PIPE, text=True)
            self.addCleanup(child.wait, 10)
            self.addCleanup(child.kill)
            waited = waits_on_flock(child)
            b = board.parse(read(self.path))
            self.assertEqual(board.set_answer(b, "Q6", "A", "discord", now=NOW), "set")
            answered = b.render()
            with open(self.path, "w") as f:
                f.write(answered)
        _, err = child.communicate(timeout=10)
        self.assertEqual(child.returncode, 3, err)
        self.assertTrue(waited, "the delete never waited on the board lock")
        self.assertEqual(read(self.path), answered)

    def test_cli_write_with_unusable_state_dir_prints_one_line(self):
        blocker = os.path.join(self.dir, "not-a-dir")
        with open(blocker, "w") as f:
            f.write("x")
        env = {**os.environ, "XDG_STATE_HOME": blocker}
        before = read(self.path)
        for args in (["add", "question=Q?"], ["set", "Q6", "thread=1"],
                     ["answer", "Q6", "discord"], ["delete", "Q6"]):
            with self.subTest(cmd=args[0]):
                r = self.run_cli(*args, stdin="text\n", env=env)
                self.assert_one_line_error(r, blocker)
                self.assertEqual(read(self.path), before)

    @unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "root reads any file")
    def test_cli_read_of_unreadable_board_prints_one_line(self):
        os.chmod(self.path, 0)
        for cmd in ("list", "free"):
            with self.subTest(cmd=cmd):
                self.assert_one_line_error(self.run_cli(cmd), self.path)
        r = self.run_cli("get", "Q6")
        self.assert_one_line_error(r, self.path)


if __name__ == "__main__":
    unittest.main()


class Cap(unittest.TestCase):
    """PROJECT.md maxOpenQuestions caps open items; the rest queue and promote as room frees."""

    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.path = os.path.join(self.dir, "QUESTIONS.md")
        shutil.copy(TEMPLATE, self.path)
        self.cap(2)

    def tearDown(self):
        shutil.rmtree(self.dir)

    def cap(self, value):
        with open(os.path.join(self.dir, "PROJECT.md"), "w") as f:
            f.write(f"---\nslug: p\nmaxOpenQuestions: {value}            # cap\n---\n")

    def cli(self, *args, stdin=""):
        return subprocess.run([sys.executable, SCRIPT, self.path, *args], input=stdin,
                              capture_output=True, text=True)

    def add(self, question, **kv):
        done = self.cli("add", f"question={question}", *[f"{k}={v}" for k, v in kv.items()])
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.strip(), done.stderr

    def states(self):
        return {line.split("\t")[0]: line.split("\t")[2]
                for line in self.cli("list").stdout.splitlines()}

    def test_adds_past_the_cap_queue_and_say_so(self):
        q1, _ = self.add("one", kind="decision")
        q2, _ = self.add("two", kind="confirmation")
        q3, err = self.add("three", kind="decision")
        self.assertEqual(self.states(), {q1: "open", q2: "open", q3: "queued"})
        self.assertIn(f"{q3} queued", err)
        self.assertEqual(self.cli("free").stdout.strip(), "0")

    def test_blockers_are_never_queued(self):
        self.add("one", kind="decision")
        self.add("two", kind="decision")
        q3, err = self.add("run the upgrade", kind="handoff")
        q4, _ = self.add("reproduce it", kind="repro")
        self.assertEqual((self.states()[q3], self.states()[q4], err), ("open", "open", ""))
        self.assertEqual(self.cli("free").stdout.strip(), "0")

    def test_answer_or_delete_promotes_by_priority_then_age(self):
        q1, _ = self.add("one", kind="decision")
        q2, _ = self.add("two", kind="decision")
        low, _ = self.add("low", kind="decision", priority="low")
        old, _ = self.add("old", kind="decision")
        high, _ = self.add("high", kind="decision", priority="high")
        self.cli("answer", q1, "chat", stdin="A")
        self.assertEqual(self.states()[high], "open")
        self.cli("delete", q2)
        st = self.states()
        self.assertEqual((st[old], st[low]), ("open", "queued"))
        self.assertNotIn("queued:", board.parse(read(self.path)).get(old).render())

    def test_free_counts_only_unanswered_unqueued_items(self):
        self.assertEqual(self.cli("free").stdout.strip(), "2")
        q1, _ = self.add("one", kind="decision")
        self.cli("answer", q1, "chat", stdin="A")
        self.assertEqual(self.cli("free").stdout.strip(), "2")

    def test_no_cap_means_nothing_queues_and_free_is_none(self):
        for value in ("none", "0", '""'):
            with self.subTest(value):
                self.cap(value)
                for n in range(3):
                    self.add(f"q{n}", kind="decision")
                self.assertNotIn("queued", self.states().values())
                self.assertEqual(self.cli("free").stdout.strip(), "none")
        os.remove(os.path.join(self.dir, "PROJECT.md"))
        self.assertEqual(self.cli("free").stdout.strip(), "none")

    def test_raising_the_cap_promotes_on_the_next_write(self):
        for n in range(3):
            self.add(f"q{n}", kind="decision")
        self.cap(5)
        self.add("q3", kind="decision")
        self.assertNotIn("queued", self.states().values())

    def test_a_queued_field_passed_to_add_is_ignored(self):
        q1, _ = self.add("one", kind="decision", queued="yes")
        self.assertEqual(self.states()[q1], "open")

    def test_bad_priority_is_refused(self):
        done = self.cli("add", "question=x", "kind=decision", "priority=urgent")
        self.assertEqual(done.returncode, 1)
        self.assertIn("priority", done.stderr)

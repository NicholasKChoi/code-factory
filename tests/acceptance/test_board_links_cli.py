"""bot/board.py add and set keep a links field of up to 5 distinct https:// URLs, deduplicated, after research."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT

BOARD = os.path.join(PLUGIN_ROOT, "bot", "board.py")
UNSORTED = "https://c.example/3 https://a.example/1 https://c.example/3 https://b.example/2"
DEDUPED = "https://c.example/3 https://a.example/1 https://b.example/2"


class LinksCli(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="cf-links-cli-")
        self.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)
        self.env = dict(os.environ, XDG_STATE_HOME=os.path.join(self.dir, "state"))
        self.path = os.path.join(self.dir, "QUESTIONS.md")
        shutil.copy(os.path.join(PLUGIN_ROOT, "templates", "QUESTIONS.md"), self.path)

    def board(self, *args):
        return subprocess.run([sys.executable, BOARD, self.path, *args], capture_output=True, text=True,
                              timeout=TIMEOUT, env=self.env)

    def ok(self, *args):
        done = self.board(*args)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.strip()

    def fields(self, qid):
        out = self.ok("get", qid)
        return [line.split("=", 1) for line in out.split("--- body")[0].splitlines()[1:]]

    def read(self):
        with open(self.path) as f:
            return f.read()

    def test_add_and_set_store_a_repeated_url_once_in_first_seen_order(self):
        added = self.ok("add", "question=Which?", "links=" + UNSORTED)
        self.assertIn(("links", DEDUPED), map(tuple, self.fields(added)))
        other = self.ok("add", "question=Other?")
        self.ok("set", other, "links=" + UNSORTED)
        self.assertIn(("links", DEDUPED), map(tuple, self.fields(other)))

    def test_links_sit_right_after_research_and_an_empty_set_removes_them(self):
        qid = self.ok("add", "question=Which?", "thread=9", "priority=low", "links=https://a.example/1",
                      "research=r.md", "kind=decision")
        self.assertEqual([k for k, _ in self.fields(qid)], ["kind", "research", "links", "priority", "thread"])
        self.ok("set", qid, "links=")
        self.assertEqual([k for k, _ in self.fields(qid)], ["kind", "research", "priority", "thread"])

    def test_five_distinct_urls_are_accepted_and_a_sixth_or_non_https_value_is_refused_unchanged(self):
        five = " ".join(f"https://x.example/{n}" for n in range(5))
        qid = self.ok("add", "question=Five?", "links=" + five)
        self.assertIn(("links", five), map(tuple, self.fields(qid)))
        self.ok("set", qid, "links=" + five + " https://x.example/0")
        self.assertIn(("links", five), map(tuple, self.fields(qid)))
        before = self.read()
        for bad in ("http://x.example", "reports/x.md", "https://a.example/1 reports/x.md", five +" https://x.example/5"):
            with self.subTest(bad=bad):
                for args in (("add", "question=Again?", "links=" + bad), ("set", qid, "links=" + bad)):
                    done = self.board(*args)
                    self.assertEqual((done.returncode, done.stdout), (1, ""), done.stderr)
                    self.assertIn("links", done.stderr)
                    self.assertEqual(self.read(), before)


if __name__ == "__main__":
    unittest.main()

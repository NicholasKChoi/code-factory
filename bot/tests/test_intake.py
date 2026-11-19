import hashlib
import os
import shutil
import sys
import tempfile
import threading
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import board  # noqa: E402
import intake  # noqa: E402


def setUpModule():
    state = tempfile.mkdtemp()
    unittest.addModuleCleanup(shutil.rmtree, state)
    env = mock.patch.dict(os.environ, {"XDG_STATE_HOME": state})
    env.start()
    unittest.addModuleCleanup(env.stop)


class IntakeTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.dir)

    def project(self, repo, slug):
        p = os.path.join(self.dir, repo, ".claude", "code-factory", "projects", slug)
        os.makedirs(p)
        return p

    def test_bug_appends_a_tagged_bullet_and_creates_the_backlog(self):
        p = self.project("app", "pay")
        line = intake.add(p, "bug", "Totals  wrong\non the invoice page", now=0)
        self.assertTrue(line.startswith("- (standalone bug) Totals wrong on the invoice page (owner via Discord, "))
        with open(os.path.join(intake.factory_of(p), "BACKLOG.md")) as f:
            self.assertEqual(f.read(), "# Backlog\n" + line)

    def test_each_kind_has_its_tag_and_a_repeat_is_skipped(self):
        p = self.project("app", "pay")
        self.assertIn("(standalone chore)", intake.add(p, "chore", "bump deps"))
        self.assertIn("(docs)", intake.add(p, "docs", "README install is stale"))
        self.assertIsNone(intake.add(p, "docs", "README install is stale"))

    def test_existing_backlog_keeps_its_items(self):
        p = self.project("app", "pay")
        path = os.path.join(intake.factory_of(p), "BACKLOG.md")
        with open(path, "w") as f:
            f.write("# Backlog\n\n- (milestone) exports")
        line = intake.add(p, "bug", "x")
        with open(path) as f:
            self.assertEqual(f.read(), "# Backlog\n\n- (milestone) exports\n" + line)

    def test_empty_summary_is_refused(self):
        with self.assertRaises(ValueError):
            intake.add(self.project("app", "pay"), "bug", "  ")

    def backlog(self, p):
        return os.path.join(intake.factory_of(p), "BACKLOG.md")

    def test_bullet_and_add_write_the_source_label_defaulting_to_discord(self):
        p = self.project("app", "pay")
        self.assertIn("(owner via Discord, ", intake.bullet("bug", "x", now=0))
        self.assertIn("(owner via session, ", intake.bullet("bug", "x", now=0, source="session"))
        self.assertIn("(owner via session, ", intake.add(p, "bug", "y", source="session"))
        self.assertIn("(owner via Discord, ", intake.add(p, "bug", "z"))

    def test_same_tag_and_text_from_either_source_is_a_duplicate(self):
        for first, second in (("Discord", "session"), ("session", "Discord")):
            with self.subTest(first=first):
                p = self.project(first, "pay")
                self.assertIsNotNone(intake.add(p, "bug", "fix x", source=first))
                with open(self.backlog(p)) as f:
                    before = f.read()
                self.assertIsNone(intake.add(p, "bug", "fix  x", source=second))
                with open(self.backlog(p)) as f:
                    self.assertEqual(f.read(), before)

    def test_other_tag_or_an_extended_text_is_not_a_duplicate(self):
        p = self.project("app", "pay")
        with open(self.backlog(p), "w") as f:
            f.write("# Backlog\n\n- (standalone bug) fix x y (owner via Discord, 2026-11-01)\n")
        self.assertIsNotNone(intake.add(p, "bug", "fix x"))
        self.assertIsNotNone(intake.add(p, "chore", "fix x"))
        with open(self.backlog(p)) as f:
            self.assertEqual(len(f.read().splitlines()), 5)

    def held_add(self, p, written_in_window):
        path = self.backlog(p)
        with open(path, "w") as f:
            f.write("# Backlog\n")
        result = {}
        worker = threading.Thread(target=lambda: result.update(line=intake.add(p, "bug", "fix x")))
        with board.locked(path):
            worker.start()
            worker.join(0.5)
            self.assertTrue(worker.is_alive())
            with open(path) as f:
                self.assertEqual(f.read(), "# Backlog\n")
            with open(path, "a") as f:
                f.write(written_in_window)
        worker.join(5)
        self.assertFalse(worker.is_alive())
        with open(path) as f:
            return result["line"], f.read()

    def test_add_waits_for_the_backlog_lock_and_reads_after_taking_it(self):
        other = "- (docs) other item (owner via Discord, 2026-11-01)\n"
        line, text = self.held_add(self.project("app", "pay"), other)
        self.assertIsNotNone(line)
        self.assertEqual(text, "# Backlog\n" + other + line)

    def test_add_under_the_lock_sees_the_same_item_written_meanwhile(self):
        same = "- (standalone bug) fix x (owner via session, 2026-11-01)\n"
        line, text = self.held_add(self.project("app", "pay"), same)
        self.assertIsNone(line)
        self.assertEqual(text, "# Backlog\n" + same)

    def test_drive_on_answer_reads_project_md(self):
        p = self.project("app", "pay")
        self.assertFalse(intake.drive_on_answer(p))
        with open(os.path.join(p, "PROJECT.md"), "w") as f:
            f.write("---\ndriveOnAnswer: false\n---\n")
        self.assertFalse(intake.drive_on_answer(p))
        with open(os.path.join(p, "PROJECT.md"), "w") as f:
            f.write("---\ndriveOnAnswer: true   # comment\n---\n")
        self.assertTrue(intake.drive_on_answer(p))

    def test_state_dir_follows_xdg_state_home_else_home(self):
        home = os.path.join(self.dir, "home")
        xdg = os.path.join(self.dir, "xdg")
        cases = (("set", {"XDG_STATE_HOME": xdg}, os.path.join(xdg, "code-factory")),
                 ("empty", {"XDG_STATE_HOME": ""}, os.path.join(home, ".local", "state", "code-factory")),
                 ("unset", {}, os.path.join(home, ".local", "state", "code-factory")))
        for name, env, want in cases:
            with self.subTest(name), mock.patch.dict(os.environ, {"HOME": home, **env}):
                if not env:
                    os.environ.pop("XDG_STATE_HOME", None)
                shutil.rmtree(home, ignore_errors=True)
                shutil.rmtree(xdg, ignore_errors=True)
                self.assertEqual(intake.state_dir(), want)
                self.assertTrue(os.path.isdir(want))
                self.assertEqual(intake.alive_path(), os.path.join(want, "bot.alive"))

    def test_drive_request_path_is_keyed_by_the_resolved_project(self):
        p = self.project("app", "pay")
        link = os.path.join(self.dir, "link")
        os.symlink(p, link)
        with mock.patch.dict(os.environ, {"XDG_STATE_HOME": os.path.join(self.dir, "xdg")}):
            key = hashlib.sha1(os.path.realpath(p).encode()).hexdigest()[:16]
            want = os.path.join(intake.state_dir(), f"drive-{key}.request")
            self.assertEqual(intake.drive_request_path(p), want)
            self.assertEqual(intake.drive_request_path(link + "/"), want)

    def test_names_qualify_a_shared_slug_by_repo(self):
        a, b, c = self.project("web", "core"), self.project("api", "core"), self.project("api", "pay")
        self.assertEqual(intake.names([a, b, c]), {"web/core": a, "api/core": b, "pay": c})

    def test_resolve_defaults_to_the_only_project_and_names_choices(self):
        p = self.project("app", "pay")
        self.assertEqual(intake.resolve({"pay": p}, ""), p)
        with self.assertRaisesRegex(LookupError, "pick one"):
            intake.resolve({"pay": p, "core": p}, "")
        with self.assertRaisesRegex(LookupError, "choose from core, pay"):
            intake.resolve({"pay": p, "core": p}, "nope")


if __name__ == "__main__":
    unittest.main()

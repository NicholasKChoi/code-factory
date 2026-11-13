import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import intake  # noqa: E402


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

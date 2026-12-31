import os
import tempfile
import unittest

from fixture import PLUGIN_ROOT

# Caps on the manager prompt: commands/manage.md, which every manager pass reads in full, and the files
# under references/manage/ it reads on demand (manage.md, Reference files). Each cap sits about 10% above
# the file's size when it was set, so ordinary edits fit and growth shows. Lower a cap after a change
# that shrinks its file substantially, to a round figure that again leaves headroom; raise one only by
# an owner decision (the owner set these on 2026-12-21, after the split, in place of the 120 KB target).
MANAGE_LIMIT = 55000
REFERENCE_LIMITS = {
    "drive.md": 17000,
    "prs.md": 18000,
    "questions.md": 13000,
    "intake.md": 8500,
    "rework.md": 8500,
    "merge.md": 5000,
    "lean.md": 4000,
}
# Moving text between the core and a reference file, or into a new one, must not grow the whole.
TOTAL_LIMIT = 125000
# The heaviest single pass: a drive pass that opens PRs reads the core, drive.md, prs.md, and intake.md.
DRIVE_PASS = ("drive.md", "prs.md", "intake.md")
DRIVE_PASS_LIMIT = 100000
# What /code-factory:design reads of the plugin across its steps, on top of its brief (scripts/brief.py LIMIT).
DESIGN_SESSION = (("commands", "design.md"), ("agents", "designer.md"), ("templates", "DESIGN.md"),
                  ("templates", "MILESTONES.md"))
DESIGN_SESSION_LIMIT = 18000

MANAGE = os.path.join(PLUGIN_ROOT, "commands", "manage.md")
REFERENCES = os.path.join(PLUGIN_ROOT, "references", "manage")


def size(path):
    with open(path, "rb") as f:
        return len(f.read())


def budget_failure(path, limit):
    """The failure message when the file at path is over limit bytes, else None."""
    with open(path, "rb") as f:
        size = len(f.read())
    if size <= limit:
        return None
    return (
        f"{path} is {size} bytes, over its limit of {limit}. Trim redundancy from the file, "
        "or split content out of it."
    )


class LoadBudgetTest(unittest.TestCase):
    def write(self, text):
        fd, path = tempfile.mkstemp()
        self.addCleanup(os.remove, path)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        return path

    def test_file_exactly_at_limit_passes(self):
        self.assertIsNone(budget_failure(self.write("a" * 10), 10))

    def test_file_one_byte_over_limit_fails_naming_file_size_and_limit(self):
        path = self.write("a" * 11)
        msg = budget_failure(path, 10)
        self.assertIn(path, msg)
        self.assertIn("11 bytes", msg)
        self.assertIn("limit of 10", msg)

    def test_size_is_counted_in_bytes_not_characters(self):
        text = "é" * 8
        self.assertLess(len(text), 10)
        self.assertGreater(len(text.encode("utf-8")), 10)
        self.assertIsNotNone(budget_failure(self.write(text), 10))

    def test_manage_md_is_within_its_limit(self):
        self.assertIsNone(budget_failure(MANAGE, MANAGE_LIMIT))

    def test_every_reference_file_has_its_own_cap(self):
        names = {n for n in os.listdir(REFERENCES) if n.endswith(".md")}
        self.assertEqual(names, set(REFERENCE_LIMITS),
                         "each file under references/manage/ needs an entry in REFERENCE_LIMITS, and each "
                         "entry a file")

    def test_each_reference_file_is_within_its_limit(self):
        for name, limit in REFERENCE_LIMITS.items():
            with self.subTest(name=name):
                self.assertIsNone(budget_failure(os.path.join(REFERENCES, name), limit))

    def test_the_whole_manager_prompt_is_within_its_limit(self):
        total = size(MANAGE) + sum(size(os.path.join(REFERENCES, n)) for n in REFERENCE_LIMITS)
        self.assertLessEqual(total, TOTAL_LIMIT,
                             f"manage.md plus references/manage/ is {total} bytes, over {TOTAL_LIMIT}")

    def test_a_drive_pass_load_is_within_its_limit(self):
        total = size(MANAGE) + sum(size(os.path.join(REFERENCES, n)) for n in DRIVE_PASS)
        self.assertLessEqual(total, DRIVE_PASS_LIMIT,
                             f"a drive pass reads {total} bytes of manager prompt, over {DRIVE_PASS_LIMIT}")

    def test_a_design_session_load_is_within_its_limit(self):
        total = sum(size(os.path.join(PLUGIN_ROOT, *parts)) for parts in DESIGN_SESSION)
        self.assertLessEqual(total, DESIGN_SESSION_LIMIT,
                             f"a design session reads {total} bytes of plugin files, over {DESIGN_SESSION_LIMIT}")


if __name__ == "__main__":
    unittest.main()

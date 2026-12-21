import os
import tempfile
import unittest

from fixture import PLUGIN_ROOT

# Caps a file every manager pass reads in full. Not tied to the file's exact size: ordinary edits fit
# under it. Lower it only after a change that shrinks the file substantially (a split or trim), to a
# round figure that again leaves headroom; raise it only by an owner decision.
MANAGE_LIMIT = 60000
# Each file under references/manage/, which the manager reads on demand (manage.md, Reference files).
REFERENCE_LIMIT = 25000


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
        path = os.path.join(PLUGIN_ROOT, "commands", "manage.md")
        self.assertIsNone(budget_failure(path, MANAGE_LIMIT))

    def test_each_manage_reference_is_within_its_limit(self):
        folder = os.path.join(PLUGIN_ROOT, "references", "manage")
        names = sorted(n for n in os.listdir(folder) if n.endswith(".md"))
        self.assertTrue(names)
        for name in names:
            with self.subTest(name=name):
                self.assertIsNone(budget_failure(os.path.join(folder, name), REFERENCE_LIMIT))


if __name__ == "__main__":
    unittest.main()

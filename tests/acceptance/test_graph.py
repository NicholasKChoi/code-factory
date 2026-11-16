import os
import unittest

from fixture import ScratchCase

ARCHIVE_HEADER = "# Archive\n\nRetired task-graph rows. The ready-set scan ignores this file.\n\n"


class GraphTest(ScratchCase):
    def setUp(self):
        super().setUp()
        self.graph = os.path.join(self.s.project, "TASK-GRAPH.md")
        self.archive = os.path.join(self.s.project, "ARCHIVE.md")

    def run_graph(self, *args):
        return self.s.run("scripts/graph.sh", self.graph, *args)

    def ok(self, *args):
        done = self.run_graph(*args)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout

    def text(self, path):
        with open(path) as f:
            return f.read()

    def row_ids(self):
        return [line.split("\t")[0] for line in self.ok("list", "id").splitlines()]

    def test_get_prints_every_column(self):
        self.s.add_row(id="T-1", title="First", status="ready", dependsOn="T-0")
        lines = self.ok("get", "T-1").splitlines()
        self.assertEqual(len(lines), 14)
        self.assertEqual(lines[0], "id=T-1")
        self.assertIn("title=First", lines)
        self.assertIn("status=ready", lines)
        self.assertIn("dependsOn=T-0", lines)
        self.assertIn("pr=", lines)

    def test_set_changes_only_the_named_cells_of_that_row(self):
        self.s.add_row(id="T-1", title="First", status="ready")
        self.s.add_row(id="T-2", title="Second", status="ready")
        self.assertIn("status=ready", self.ok("get", "T-1").splitlines())
        self.ok("set", "T-1", "status=in_progress", "branch=t-1")
        after = self.ok("get", "T-1").splitlines()
        self.assertIn("status=in_progress", after)
        self.assertIn("branch=t-1", after)
        self.assertIn("title=First", after)
        self.assertIn("status=ready", self.ok("get", "T-2").splitlines())

    def test_add_appends_rows_in_order_with_empty_unnamed_cells(self):
        self.assertEqual(self.row_ids(), [])
        self.ok("add", "id=T-1", "title=First")
        self.ok("add", "id=T-2", "title=Second")
        self.assertEqual(self.row_ids(), ["T-1", "T-2"])
        self.assertIn("milestone=", self.ok("get", "T-1").splitlines())

    def test_list_prints_id_and_named_columns_tab_separated(self):
        self.s.add_row(id="T-1", title="First", status="ready")
        self.s.add_row(id="T-2", title="Second", status="draft")
        self.assertEqual(self.ok("list", "status", "title"),
                         "T-1\tready\tFirst\nT-2\tdraft\tSecond\n")

    def test_archive_moves_row_and_writes_header_once(self):
        self.s.add_row(id="T-1", title="First")
        self.s.add_row(id="T-2", title="Second")
        self.assertFalse(os.path.exists(self.archive))
        self.ok("archive", "T-1")
        self.assertEqual(self.row_ids(), ["T-2"])
        first = self.text(self.archive)
        self.assertTrue(first.startswith(ARCHIVE_HEADER))
        self.assertEqual(first.count("| T-1 |"), 1)
        self.ok("archive", "T-2")
        second = self.text(self.archive)
        self.assertEqual(second.count("# Archive"), 1)
        self.assertEqual(second.count("| id |"), 1)
        self.assertEqual(second.count("| T-1 |"), 1)
        self.assertEqual(second.count("| T-2 |"), 1)
        self.assertEqual(self.row_ids(), [])

    def test_archive_refused_while_live_row_depends_on_it(self):
        self.s.add_row(id="T-1", title="First")
        self.s.add_row(id="T-2", title="Second", dependsOn="T-1", status="ready")
        before = self.text(self.graph)
        done = self.run_graph("archive", "T-1")
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("T-2", done.stderr)
        self.assertEqual(self.text(self.graph), before)
        self.assertFalse(os.path.exists(self.archive))
        self.ok("set", "T-2", "status=integrated")
        self.ok("archive", "T-1")
        self.assertEqual(self.row_ids(), ["T-2"])
        self.assertIn("| T-1 |", self.text(self.archive))

    def test_rejected_inputs_leave_graph_unchanged(self):
        self.s.add_row(id="T-1", title="First")
        before = self.text(self.graph)
        cases = [
            ("pipe in value", ("set", "T-1", "title=a|b")),
            ("newline in value", ("set", "T-1", "title=a\nb")),
            ("pipe in add", ("add", "id=T-2", "title=a|b")),
            ("unknown column on set", ("set", "T-1", "nope=x")),
            ("unknown column on add", ("add", "id=T-2", "nope=x")),
            ("unknown column on list", ("list", "nope")),
            ("add of an existing id", ("add", "id=T-1", "title=Again")),
            ("set of a missing id", ("set", "T-9", "title=x")),
            ("archive of a missing id", ("archive", "T-9")),
        ]
        for name, args in cases:
            with self.subTest(name):
                done = self.run_graph(*args)
                self.assertNotEqual(done.returncode, 0)
                if name == "unknown column on list":
                    self.assertIn("unknown column: nope", done.stderr)
                self.assertEqual(self.text(self.graph), before)
        self.assertFalse(os.path.exists(self.archive))

    def test_list_without_columns_prints_ids(self):
        self.s.add_row(id="T-1")
        self.assertEqual(self.ok("list"), "T-1\n")

    def test_list_without_columns_prints_only_each_rows_id_in_order(self):
        self.s.add_row(id="T-2", title="Second", status="draft")
        self.s.add_row(id="T-1", title="First", status="ready")
        self.assertEqual(self.ok("list"), "T-2\nT-1\n")

    def test_get_of_missing_id_fails_naming_it(self):
        done = self.run_graph("get", "T-9")
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("no row: T-9", done.stderr)
        self.assertEqual(done.stdout, "")


if __name__ == "__main__":
    unittest.main()

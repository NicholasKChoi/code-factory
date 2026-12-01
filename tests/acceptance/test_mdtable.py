import os
import sys
import unittest

from fixture import PLUGIN_ROOT

sys.path.insert(0, os.path.join(PLUGIN_ROOT, "scripts"))
import mdtable  # noqa: E402

TABLE = ("| id | criterion | status |\n|----|----|----|\n"
         "| M1.1 | aliases (`New York \\| NYC`) | done |\n"
         "| M1.2 | plain | open |\n")


class MdTableTest(unittest.TestCase):
    def test_an_escaped_pipe_stays_in_its_cell(self):
        rows = mdtable.rows(TABLE, {"id", "status"})
        self.assertEqual([r["status"] for r in rows], ["done", "open"])
        self.assertEqual(rows[0]["criterion"], "aliases (`New York | NYC`)")

    def test_an_unescaped_pipe_is_an_error_naming_the_line(self):
        bad = TABLE.replace("\\|", "|")
        with self.assertRaises(mdtable.TableError) as e:
            mdtable.rows(bad, {"id"}, where="MILESTONES.md")
        self.assertIn("MILESTONES.md: line 3", str(e.exception))

    def test_lenient_skips_the_malformed_row(self):
        bad = TABLE.replace("\\|", "|")
        self.assertEqual([r["id"] for r in mdtable.rows(bad, {"id"}, strict=False)], ["M1.2"])

    def test_a_table_without_the_needed_columns_is_never_checked(self):
        other = "| name | value |\n|--|--|\n| a | b | c |\n\n" + TABLE
        self.assertEqual(len(mdtable.rows(other, {"id"})), 2)

    def test_first_reads_only_the_first_matching_table(self):
        self.assertEqual(len(mdtable.rows(TABLE + "\n" + TABLE, {"id"}, first=True)), 2)
        self.assertEqual(len(mdtable.rows(TABLE + "\n" + TABLE, {"id"})), 4)


if __name__ == "__main__":
    unittest.main()

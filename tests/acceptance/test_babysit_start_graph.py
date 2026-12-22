import os
import unittest

from test_babysit_start import BabysitStartCase, entry, write


class UnreadableGraphTest(BabysitStartCase):
    def test_an_unreadable_graph_fails_with_a_message_naming_graph_py(self):
        good = self.start("direct", entry(1), entry(2))
        self.assertEqual(good.returncode, 0, good.stderr)
        os.remove(self.graph)
        missing = self.start("direct", entry(1), entry(2))
        write(self.graph, "no table here\n")
        headerless = self.start("direct", entry(1), entry(2))
        for name, done in (("missing graph", missing), ("graph with no table", headerless)):
            with self.subTest(name):
                self.assertEqual((done.returncode, done.stdout), (1, ""), done.stderr)
                self.assertIn("babysit-start.sh: graph.py list: ", done.stderr)


if __name__ == "__main__":
    unittest.main()

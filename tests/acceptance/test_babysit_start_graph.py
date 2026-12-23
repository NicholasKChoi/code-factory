import os
import shutil
import subprocess
import sys
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT
from test_babysit_start import BabysitStartCase, S2, entry, write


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
                self.assertIn("babysit-start.py: graph.py list: ", done.stderr)


class ResolverTest(BabysitStartCase):
    def test_graph_is_reached_through_the_resolver_so_graph_py_alone_suffices(self):
        plugin = os.path.join(self.s.root, "plugin", "scripts")
        os.makedirs(plugin)
        for name in ("babysit-start.py", "plugin.py", "graph.py"):
            shutil.copy(os.path.join(PLUGIN_ROOT, "scripts", name), plugin)
        self.assertEqual(sorted(os.listdir(plugin)), ["babysit-start.py", "graph.py", "plugin.py"])
        done = subprocess.run([sys.executable, os.path.join(plugin, "babysit-start.py"), self.s.project,
                               "direct", entry(1), entry(2)], capture_output=True, text=True, timeout=TIMEOUT)
        self.assert_line(done, 0, "start #12 eng-2-mid " + S2)

    def test_a_plugin_dir_without_graph_fails_naming_graph(self):
        plugin = os.path.join(self.s.root, "plugin", "scripts")
        os.makedirs(plugin)
        for name in ("babysit-start.py", "plugin.py"):
            shutil.copy(os.path.join(PLUGIN_ROOT, "scripts", name), plugin)
        done = subprocess.run([sys.executable, os.path.join(plugin, "babysit-start.py"), self.s.project,
                               "direct", entry(1)], capture_output=True, text=True, timeout=TIMEOUT)
        self.assertEqual((done.returncode, done.stdout), (1, ""), done.stderr)
        self.assertIn("babysit-start.py: graph.py list: no script named graph", done.stderr)


if __name__ == "__main__":
    unittest.main()

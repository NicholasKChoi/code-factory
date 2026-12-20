import os

from fixture import ScratchCase
from test_next import scanners_off


class NextStateReadsTest(ScratchCase):
    def setUp(self):
        super().setUp()
        scanners_off(self.s.factory)
        self.path = os.path.join(self.s.project, "checkpoint.json")

    def pick(self):
        return self.s.run("scripts/next.sh", self.s.project)

    def write_checkpoint(self, text):
        with open(self.path, "w") as f:
            f.write(text)

    def test_a_missing_or_malformed_json_checkpoint_reads_as_empty(self):
        want = self.pick()
        self.assertEqual(want.returncode, 0, want.stderr)
        for name, text in (("malformed", "{not json"), ("empty file", ""), ("truncated", '{"milestone": {')):
            with self.subTest(name):
                self.write_checkpoint(text)
                got = self.pick()
                self.assertEqual((got.returncode, got.stdout), (0, want.stdout), got.stderr)
        os.remove(self.path)
        self.assertEqual(self.pick().stdout, want.stdout)

    def test_a_checkpoint_that_is_json_but_not_an_object_fails(self):
        for text in ("[]", "3", "null", '"x"'):
            with self.subTest(text=text):
                self.write_checkpoint(text)
                got = self.pick()
                self.assertEqual((got.returncode, got.stdout), (1, ""))
                self.assertIn("checkpoint.json is not a JSON object", got.stderr)

    def test_a_graph_with_a_malformed_row_fails_naming_the_file(self):
        self.s.add_row(id="ENG-1", title="t", milestone="none", status="open", pr="", dependsOn="")
        graph = os.path.join(self.s.project, "TASK-GRAPH.md")
        with open(graph, "a") as f:
            f.write("| ENG-2 | x |\n")
        got = self.pick()
        self.assertEqual((got.returncode, got.stdout), (1, ""))
        self.assertIn("has 2 cells", got.stderr)
        self.assertIn(graph, got.stderr)

import json
import os
import stat
import subprocess
import sys
import time

from fixture import PLUGIN_ROOT, ScratchCase

sys.path.insert(0, os.path.join(PLUGIN_ROOT, "scripts"))
import mdtable  # noqa: E402
import state  # noqa: E402

SHA7 = "abcdef0"
SHA40 = "0123456789abcdef0123456789abcdef01234567"


class StateCase(ScratchCase):
    def setUp(self):
        super().setUp()
        self.project = os.path.join(self.s.root, "proj")
        os.mkdir(self.project)

    def write(self, name, text):
        path = os.path.join(self.project, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)
        return path

    def temps(self):
        return [n for n in os.listdir(self.project) if n.endswith(".tmp")]


class GraphTest(StateCase):
    HEAD = "| id | status | dependsOn |\n|--|--|--|\n"

    def test_rows_of_every_same_header_table_are_returned_and_empty_ids_dropped(self):
        self.write("TASK-GRAPH.md", "| name | x |\n|--|--|\n| a | b |\n\n" + self.HEAD
                   + "| A-1 | done | |\n|  | done | |\n\n" + self.HEAD + "| A-2 | open | A-1 |\n")
        cols, rows = state.graph(self.project)
        self.assertEqual(cols, ["id", "status", "dependsOn"])
        self.assertEqual([r["id"] for r in rows], ["A-1", "A-2"])

    def test_rows_of_a_table_with_another_header_are_dropped(self):
        self.write("TASK-GRAPH.md", self.HEAD + "| A-1 | done | |\n\n| id | note |\n|--|--|\n| B-1 | x |\n")
        cols, rows = state.graph(self.project)
        self.assertEqual(cols, ["id", "status", "dependsOn"])
        self.assertEqual([r["id"] for r in rows], ["A-1"])

    def test_a_malformed_row_raises_in_the_first_and_in_a_different_header_table(self):
        cases = {
            "first": self.HEAD + "| A-1 | done |\n",
            "later same header": self.HEAD + "| A-1 | done | |\n\n" + self.HEAD + "| A-2 | open |\n",
            "different header": self.HEAD + "| A-1 | done | |\n\n| id | note |\n|--|--|\n| B-1 | x | y |\n",
        }
        for name, text in cases.items():
            with self.subTest(name):
                path = self.write("TASK-GRAPH.md", text)
                with self.assertRaises(mdtable.TableError) as e:
                    state.graph(self.project)
                self.assertIn(path, str(e.exception))

    def test_a_missing_file_gives_nothing(self):
        self.assertEqual(state.graph(self.project), ([], []))


class DepsTest(StateCase):
    def test_deps(self):
        cases = [
            ({"dependsOn": "ENG-1,ENG-2 ENG-3"}, ["ENG-1", "ENG-2", "ENG-3"]),
            ({"dependsOn": ""}, []),
            ({"dependsOn": "ENG-1, "}, ["ENG-1"]),
            ({"dependsOn": ",ENG-1,,ENG-2,"}, ["ENG-1", "ENG-2"]),
            ({"id": "ENG-1"}, []),
        ]
        for row, want in cases:
            with self.subTest(row=row):
                self.assertEqual(state.deps(row), want)


class CheckpointTest(StateCase):
    def test_missing_file_reads_as_empty_open_prs(self):
        self.assertEqual(state.checkpoint(self.project), {"openPRs": {}})

    def test_valid_file_is_returned(self):
        self.write("checkpoint.json", '{"milestone": {"id": "M1"}}')
        self.assertEqual(state.checkpoint(self.project), {"milestone": {"id": "M1"}})

    def test_malformed_json_and_non_objects_raise(self):
        for text in ("{not json", "", "[1]", "3", "null"):
            with self.subTest(text=text):
                self.write("checkpoint.json", text)
                with self.assertRaises(state.StateError):
                    state.checkpoint(self.project)

    def test_a_non_object_is_told_apart_from_malformed_json(self):
        self.write("checkpoint.json", "[]")
        with self.assertRaises(state.NotAnObject):
            state.checkpoint(self.project)
        self.write("checkpoint.json", "{")
        with self.assertRaises(state.StateError) as e:
            state.checkpoint(self.project)
        self.assertNotIsInstance(e.exception, state.NotAnObject)


class RecordedHeadTest(StateCase):
    def test_recorded_head(self):
        cases = [
            ({"openPRs": {"5": {"headSha": SHA7}}}, SHA7),
            ({"openPRs": {"5": {"headSha": SHA40}}}, SHA40),
            ({"openPRs": {"5": {"headSha": "ABCDEF0"}}}, None),
            ({"openPRs": {"5": {"headSha": "xyz1234"}}}, None),
            ({"openPRs": {"5": {"headSha": "abcdef"}}}, None),
            ({"openPRs": {"5": {"headSha": "abcdef0zz"}}}, None),
            ({"openPRs": {"5": {"headSha": 1234567}}}, None),
            ({"openPRs": {"6": {"headSha": SHA7}}}, None),
            ({"openPRs": {"5": {}}}, None),
            ({"openPRs": {"5": "x"}}, None),
            ({"openPRs": []}, None),
            ({"openPRs": "x"}, None),
            ({}, None),
        ]
        for cp, want in cases:
            with self.subTest(cp=cp):
                self.assertEqual(state.recorded_head(cp, "5"), want)


class UpdateCheckpointTest(StateCase):
    def setter(self, cp):
        cp.setdefault("openPRs", {})["5"] = {"headSha": SHA7}

    def read(self):
        with open(os.path.join(self.project, "checkpoint.json")) as f:
            return json.load(f)

    def test_the_change_is_written_and_other_keys_kept(self):
        self.write("checkpoint.json", '{"milestone": {"id": "M1"}, "rerunTally": {"5": 2}}')
        state.update_checkpoint(self.project, self.setter)
        self.assertEqual(self.read(), {"milestone": {"id": "M1"}, "rerunTally": {"5": 2},
                                       "openPRs": {"5": {"headSha": SHA7}}})
        self.assertEqual(self.temps(), [])

    def test_a_missing_file_is_created_with_open_prs_and_mode_644(self):
        state.update_checkpoint(self.project, lambda cp: cp.update(extra=1))
        self.assertEqual(self.read(), {"openPRs": {}, "extra": 1})
        mode = stat.S_IMODE(os.stat(os.path.join(self.project, "checkpoint.json")).st_mode)
        self.assertEqual(mode, 0o644)

    def test_a_stale_temp_does_not_block_or_leak(self):
        self.write("checkpoint.json", "{}")
        crash = ("import os, sys; sys.path.insert(0, sys.argv[1]); import state; "
                 "os.replace = lambda *a: os._exit(3); "
                 "state.update_checkpoint(sys.argv[2], lambda cp: cp.update(crashed=1))")
        done = subprocess.run([sys.executable, "-c", crash, os.path.join(PLUGIN_ROOT, "scripts"), self.project])
        self.assertEqual(done.returncode, 3)
        self.assertEqual(len(self.temps()), 1)
        self.assertEqual(self.read(), {})
        try:
            state.update_checkpoint(self.project, self.setter)
        except OSError as e:
            self.fail("a stale temp blocked the write: %s" % e)
        self.assertEqual(self.read(), {"openPRs": {"5": {"headSha": SHA7}}})
        self.assertEqual(len(self.temps()), 1)

    def test_the_file_mode_is_kept(self):
        path = self.write("checkpoint.json", "{}")
        os.chmod(path, 0o600)
        state.update_checkpoint(self.project, self.setter)
        self.assertEqual(stat.S_IMODE(os.stat(path).st_mode), 0o600)

    def test_a_raising_fn_or_a_malformed_file_leaves_the_target_and_no_temp(self):
        def boom(cp):
            cp["changed"] = True
            raise RuntimeError("boom")

        path = self.write("checkpoint.json", '{"a": 1}')
        with self.assertRaises(RuntimeError):
            state.update_checkpoint(self.project, boom)
        self.assertEqual(self.read(), {"a": 1})
        self.assertEqual(self.temps(), [])
        self.write("checkpoint.json", "{oops")
        with self.assertRaises(state.StateError):
            state.update_checkpoint(self.project, self.setter)
        with open(path) as f:
            self.assertEqual(f.read(), "{oops")
        self.assertEqual(self.temps(), [])

    def test_a_failed_write_removes_its_temp(self):
        self.write("checkpoint.json", "{}")
        with self.assertRaises(TypeError):
            state.update_checkpoint(self.project, lambda cp: cp.update(bad=object()))
        self.assertEqual(self.temps(), [])


class RunLogsTest(StateCase):
    def test_only_run_logs_sorted_by_name(self):
        self.assertEqual(state.run_logs(self.project), [])
        for name in ("run-2026-02.md", "run-2026-01.md", "run-x.txt", "other-run-1.md", "ENG-1-rca.md"):
            self.write(os.path.join("reports", name), "x")
            time.sleep(0.01)
        want = [os.path.join(self.project, "reports", n) for n in ("run-2026-01.md", "run-2026-02.md")]
        self.assertEqual(state.run_logs(self.project), want)

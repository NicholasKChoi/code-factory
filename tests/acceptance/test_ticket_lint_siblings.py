import os
import subprocess
import sys

from fixture import PLUGIN_ROOT, ScratchCase
from test_ticket_lint_invariants import TICKET

SCRIPT = os.path.join(PLUGIN_ROOT, "scripts", "ticket-lint.py")
SHARED = "- `src/util.py`: edit"
GRAPH = "| id | status | risk |\n|----|--------|------|\n{rows}"


class SiblingOverlapTest(ScratchCase):
    def setUp(self):
        super().setUp()
        self.tickets = os.path.join(self.s.project, "tickets")
        os.makedirs(self.tickets, exist_ok=True)
        self.statuses = {}

    def ticket(self, num, scope=SHARED, deps="none", status="ready"):
        text = (TICKET.format(inv="none", scope=scope)
                .replace("# T-001:", f"# T-{num:03d}:")
                .replace("**Depends on**: none", f"**Depends on**: {deps}"))
        path = os.path.join(self.tickets, f"T-{num:03d}-title.md")
        with open(path, "w") as f:
            f.write(text)
        self.statuses[f"T-{num:03d}"] = status
        return path

    def lint(self, *targets, graph=True):
        args = []
        if graph:
            rows = "".join(f"| {i} | {s} | standard |\n" for i, s in self.statuses.items())
            path = os.path.join(self.s.project, "TASK-GRAPH.md")
            with open(path, "w") as f:
                f.write(GRAPH.format(rows=rows))
            args = ["--graph", path]
        done = subprocess.run([sys.executable, SCRIPT, *args, *targets],
                              capture_output=True, text=True, timeout=60)
        return done.returncode, [l for l in done.stdout.splitlines() if "sibling-overlap" in l]

    def test_open_siblings_sharing_a_file_warn_once_naming_both_ids_and_the_file(self):
        self.ticket(1)
        self.ticket(2)
        code, out = self.lint(self.tickets)
        self.assertEqual(code, 0)
        self.assertEqual(len(out), 1, out)
        for token in ("warning: sibling-overlap", "T-001", "T-002", "src/util.py"):
            self.assertIn(token, out[0])

    def test_dependency_in_either_direction_silences_the_warning(self):
        other = "- `src/other.py`: edit"
        cases = [
            ("direct, linted depends", {1: ("T-002", SHARED), 2: ("none", SHARED)}),
            ("direct, sibling depends", {1: ("none", SHARED), 2: ("T-001", SHARED)}),
            ("indirect, linted depends", {1: ("T-002", SHARED), 2: ("T-003", other), 3: ("none", SHARED)}),
            ("indirect, sibling depends", {1: ("none", SHARED), 2: ("T-001", other), 3: ("T-002", SHARED)}),
        ]
        for name, tickets in cases:
            with self.subTest(name):
                self.statuses = {}
                last = max(tickets)
                paths = [os.path.join(self.tickets, f"T-{n:03d}-title.md") for n in (1, last)]
                for num, (deps, scope) in tickets.items():
                    self.ticket(num, scope=scope, deps=deps)
                for path in paths:
                    self.assertEqual(self.lint(path)[1], [])
                for num, (_, scope) in tickets.items():
                    self.ticket(num, scope=scope)
                for path in paths:
                    self.assertEqual(len(self.lint(path)[1]), 1, "control: without the dependency it warns")

    def test_done_or_missing_sibling_is_ignored_and_an_open_one_warns(self):
        one = self.ticket(1)
        for status in ("integrated", "superseded", "discarded"):
            with self.subTest(status):
                self.ticket(2, status=status)
                self.assertEqual(self.lint(one)[1], [])
        self.ticket(2, status="in_progress")
        self.assertEqual(len(self.lint(one)[1]), 1)
        del self.statuses["T-002"]
        self.assertEqual(self.lint(one)[1], [])

    def test_different_files_and_out_of_scope_paths_do_not_count(self):
        one = self.ticket(1)
        self.ticket(2, scope="- `src/other.py`: edit")
        self.assertEqual(self.lint(one)[1], [])
        self.ticket(2, scope="- `src/other.py`: edit\n\n**Out of scope:** `src/util.py`")
        self.assertEqual(self.lint(one)[1], [])
        one = self.ticket(1, scope="- `src/other.py`: edit\n\n**Out of scope:** `src/util.py`")
        self.ticket(2)
        self.assertEqual(self.lint(one)[1], [])

    def test_without_graph_the_rule_does_not_run(self):
        one = self.ticket(1)
        self.ticket(2)
        self.assertEqual(self.lint(one, graph=False)[1], [])

    def test_single_ticket_path_warns_against_an_open_sibling(self):
        one = self.ticket(1)
        self.ticket(2, scope="- `src/other.py`: edit")
        self.assertEqual(self.lint(one)[1], [])
        self.ticket(1, scope="- `src/util.py`: edit\n- `src/other.py`: edit")
        code, out = self.lint(one)
        self.assertEqual(code, 0)
        self.assertEqual(len(out), 1)
        self.assertIn("src/other.py", out[0])

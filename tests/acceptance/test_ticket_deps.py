"""scripts/ticket-deps.py adds open rows that share a file to a new ticket's Depends on."""
import json
import os
import re
import stat
import subprocess
import sys

from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase
from test_ticket_lint_invariants import TICKET

SCRIPT = os.path.join(PLUGIN_ROOT, "scripts", "ticket-deps.py")
REPO_MD = """---
host: github.com
repo: owner/repo
criticalPaths:
  - path: docs/hub.md
    why: not a hub
{hub}exemplars: []
---
"""
BLOCK_HUBS = "hubFiles:\n  - src/first.py   # trailing comment\n  - docs/hub.md\n"


class TicketDepsTest(ScratchCase):
    def setUp(self):
        super().setUp()
        self.tickets = os.path.join(self.s.project, "tickets")
        os.makedirs(self.tickets)
        self.set_repo_md("hubFiles: []\n")
        self.gh_calls = os.path.join(self.s.root, "gh-calls")
        self.gh_fail = []

    def set_repo_md(self, hub):
        with open(os.path.join(self.s.factory, "REPO.md"), "w") as f:
            f.write(REPO_MD.format(hub=hub))

    def stub_gh(self, prs):
        """prs: {pr number: [paths]}; a PR listed in self.gh_fail exits 1."""
        path = os.path.join(self.s.root, "bin", "gh")
        with open(path, "w") as f:
            f.write("#!/usr/bin/env python3\nimport json, sys\n"
                    f"open({self.gh_calls!r}, 'a').write(' '.join(sys.argv[1:]) + '\\n')\n"
                    f"prs = {({str(k): v for k, v in prs.items()})!r}\n"
                    "pr = sys.argv[-1].partition('/pulls/')[2].partition('/files?')[0]\n"
                    f"if pr in {[str(p) for p in self.gh_fail]!r}:\n"
                    "    sys.stderr.write('boom\\n'); sys.exit(1)\n"
                    "print(json.dumps([{'filename': p} for p in prs.get(pr, [])]))\n")
        os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR)

    def ticket(self, tid, scope, deps="none"):
        rel = f"tickets/{tid}-t.md"
        text = TICKET.format(inv="none", scope=scope).replace("T-001", tid)
        with open(os.path.join(self.s.project, rel), "w") as f:
            f.write(text.replace("**Depends on**: none", f"**Depends on**: {deps}"))
        return rel

    def row(self, tid, scope, status="in_progress", deps="none", pr=""):
        rel = self.ticket(tid, scope, deps)
        cells = dict(id=tid, title=tid, status=status, ticket=rel, pr=pr)
        if deps != "none":
            cells["dependsOn"] = deps.replace(" ", "")
        self.s.add_row(**cells)

    def run_deps(self, tid="ENG-9", scope="- `src/a.py`: edit", deps="none"):
        rel = self.ticket(tid, scope, deps)
        done = subprocess.run([sys.executable, SCRIPT, os.path.join(self.s.project, "TASK-GRAPH.md"),
                               os.path.join(self.s.project, rel)], env=self.s.env, capture_output=True,
                              text=True, timeout=TIMEOUT)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        with open(os.path.join(self.s.project, rel)) as f:
            field = re.search(r"(?m)^- \*\*Depends on\*\*: (.*)$", f.read()).group(1)
        return field, done.stdout

    def test_a_row_whose_ticket_scope_shares_a_file_is_added(self):
        self.row("ENG-1", "- `src/a.py`: edit")
        self.row("ENG-2", "- `src/other.py`: edit")
        field, out = self.run_deps()
        self.assertEqual(field, "ENG-1")
        self.assertEqual(out.splitlines(), ["ENG-9 depends on ENG-1: src/a.py (from ENG-1 ticket)"])

    def test_a_file_only_in_the_prs_file_list_adds_the_prs_row(self):
        self.stub_gh({7: ["src/a.py", "README.md"], 8: ["src/zzz.py"]})
        self.row("ENG-1", "- `src/other.py`: edit", pr="7")
        self.row("ENG-2", "- `src/other2.py`: edit", pr="8")
        field, out = self.run_deps()
        self.assertEqual(field, "ENG-1")
        self.assertEqual(out.splitlines(), ["ENG-9 depends on ENG-1: src/a.py (from PR 7)"])
        with open(self.gh_calls) as f:
            self.assertIn("api --hostname github.com repos/owner/repo/pulls/7/files?", f.read())

    def test_hub_files_add_nothing_from_scope_or_pr_and_empty_hub_files_does(self):
        self.stub_gh({7: ["docs/hub.md"]})
        self.row("ENG-1", "- `src/first.py`: edit")
        self.row("ENG-2", "- `src/other.py`: edit", pr="7")
        scope = "- `src/first.py`: edit\n- `docs/hub.md`: edit"
        self.assertEqual(self.run_deps(scope=scope)[0], "ENG-1, ENG-2")
        self.set_repo_md(BLOCK_HUBS)
        self.assertEqual(self.run_deps(scope=scope), ("none", ""))

    def test_hub_files_reads_every_block_entry_and_not_critical_paths(self):
        self.row("ENG-1", "- `src/first.py`: edit\n- `src/last.py`: edit\n- `docs/hub.md`: edit")
        self.set_repo_md("hubFiles:\n  - src/first.py\n  - src/last.py   # trailing comment\n")
        self.assertEqual(self.run_deps(scope="- `src/first.py`: edit")[0], "none")
        self.assertEqual(self.run_deps(scope="- `src/last.py`: edit")[0], "none")
        self.assertEqual(self.run_deps(scope="- `docs/hub.md`: edit")[0], "ENG-1")

    def test_finished_rows_and_the_tickets_own_row_add_nothing(self):
        for n, status in enumerate(("integrated", "superseded", "discarded"), 1):
            self.row(f"ENG-{n}", "- `src/a.py`: edit", status=status)
        self.row("ENG-9", "- `src/a.py`: edit")
        self.assertEqual(self.run_deps(), ("none", ""))

    def test_a_row_already_reached_is_not_added_again(self):
        self.row("ENG-1", "- `src/a.py`: edit")
        self.row("ENG-2", "- `src/b.py`: edit", deps="ENG-1")
        self.assertEqual(self.run_deps(deps="ENG-1")[1], "")
        field, out = self.run_deps(scope="- `src/a.py`: edit\n- `src/b.py`: edit", deps="ENG-2")
        self.assertEqual((field, out), ("ENG-2", ""))

    def test_none_is_replaced_and_existing_ids_are_kept_without_duplicates(self):
        self.row("ENG-1", "- `src/a.py`: edit")
        self.row("ENG-2", "- `src/a.py`: edit")
        self.row("ENG-3", "- `src/c.py`: edit")
        self.assertEqual(self.run_deps()[0], "ENG-1, ENG-2")
        self.assertEqual(self.run_deps(scope="- `src/a.py`: edit\n- `src/c.py`: edit", deps="ENG-3")[0],
                         "ENG-3, ENG-1, ENG-2")
        self.assertEqual(self.run_deps(deps="ENG-1")[0], "ENG-1, ENG-2")

    def test_a_failed_gh_call_prints_unavailable_and_uses_the_rows_scope(self):
        self.gh_fail = [7]
        self.stub_gh({8: ["src/a.py"]})
        self.row("ENG-1", "- `src/a.py`: edit", pr="7")
        self.row("ENG-2", "- `src/other.py`: edit", pr="7")
        field, out = self.run_deps()
        self.assertEqual(field, "ENG-1")
        self.assertEqual(len(re.findall(r"(?m)^unavailable: PR 7 ", out)), 2)
        self.assertIn("ENG-9 depends on ENG-1: src/a.py (from ENG-1 ticket)", out)

    def test_an_unreadable_graph_or_ticket_exits_1(self):
        rel = self.ticket("ENG-9", "- `src/a.py`: edit")
        for graph, ticket in (("missing.md", rel), ("TASK-GRAPH.md", "tickets/none.md")):
            with self.subTest(graph=graph, ticket=ticket):
                done = subprocess.run([sys.executable, SCRIPT, os.path.join(self.s.project, graph),
                                       os.path.join(self.s.project, ticket)], env=self.s.env,
                                      capture_output=True, text=True, timeout=TIMEOUT)
                self.assertEqual(done.returncode, 1)
                self.assertIn("ticket-deps.py:", done.stderr)

    def test_a_second_run_on_the_same_ticket_adds_nothing(self):
        self.row("ENG-1", "- `src/a.py`: edit")
        rel = self.ticket("ENG-9", "- `src/a.py`: edit")
        argv = [sys.executable, SCRIPT, os.path.join(self.s.project, "TASK-GRAPH.md"),
                os.path.join(self.s.project, rel)]
        outs = [subprocess.run(argv, env=self.s.env, capture_output=True, text=True, timeout=TIMEOUT)
                for _ in range(2)]
        self.assertIn("depends on ENG-1", outs[0].stdout)
        self.assertEqual((outs[1].returncode, outs[1].stdout), (0, ""))

    def test_a_row_that_already_depends_on_the_ticket_is_not_added(self):
        self.row("ENG-1", "- `src/a.py`: edit", deps="ENG-9")
        self.assertEqual(self.run_deps(), ("none", ""))

    def test_a_pr_cell_written_with_a_hash_is_looked_up_by_number(self):
        self.stub_gh({7: ["src/a.py"]})
        self.row("ENG-1", "- `src/other.py`: edit", pr="#7")
        field, out = self.run_deps()
        self.assertEqual((field, out.splitlines()), ("ENG-1", ["ENG-9 depends on ENG-1: src/a.py (from PR 7)"]))

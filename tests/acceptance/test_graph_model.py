"""State-machine model of scripts/graph (tests/acceptance/models/graph.json).

A state is the bytes of TASK-GRAPH.md (in the linked states, of the file its symlink points at) and the
bytes of the ARCHIVE.md beside it, or its absence. Builders write those bytes and the R-* tickets the
rework guard reads; predicates compare the whole of both files and the link, so each state is one world.
"""
import os
import unittest

from fixture import PLUGIN_ROOT
from modelcheck import ModelCase

COLUMNS = ("id", "title", "milestone", "criteria", "component", "risk", "dependsOn", "relatesTo", "branch",
           "branchTip", "status", "reworkCount", "pr", "ticket")
PREAMBLE = b"# Test: Task graph\n\nText before the table.\n\n"
HEADER = ("| " + " | ".join(COLUMNS) + " |\n").encode()
SEPARATOR = ("|" + "|".join("-" * (len(c) + 2) for c in COLUMNS) + "|\n").encode()
PROSE = b"\nNotes after the table.\n"
ARCHIVE_HEADER = b"# Archive\n\nRetired task-graph rows. The ready-set scan ignores this file.\n\n"
BRANCH = "a\tb\\c"


def row(id, **cells):
    values = [cells.get(c, "") for c in COLUMNS[1:]]
    return ("|" + "".join(" |" if v == "" else f" {v} |" for v in [id, *values]) + "\n").encode()


TICKETS = {
    "R-open": "## Rework 1 - review\n\n- [x] done\n\n## Rework 2 - review\n\n- [x] done\n- [ ] todo\n",
    "R-respec": "## Rework 1 - review\n\n- [x] done\n\n## Re-spec 1 - gate\n\nRewritten.\n",
    "R-ticked": "## Rework 1 - review\n\n- [ ] old\n\n## Rework 2 - review\n\n- [x] done\n",
    "R-plain": "## Acceptance criteria\n\n- [ ] top-level criterion\n",
    "R-fenced": "## Rework 1 - review\n\n- [x] done\n\n```\n~~~\n## Rework 2 - review\n\n- [ ] fenced\n```\n",
    "R-tilde": "## Rework 1 - review\n\n- [x] done\n\n~~~\n```\n- [ ] fenced\n## Re-spec 1 - gate\n~~~\n",
}
TABLE_ROWS = {
    "T-1": row("T-1", title="a \\| b", status="ready"),
    "T-2": row("T-2", status="in_progress", dependsOn="T-0 T-1"),
    "T-3": row("T-3", status="ready", dependsOn="T-1,T-2"),
    "T-4": row("T-4", status="integrated", dependsOn="T-5"),
    "T-5": row("T-5", status="ready", dependsOn="T-6"),
    "T-6": row("T-6", status="ready"),
    "T-7": row("T-7", status="superseded", dependsOn="T-5"),
    "T-8": row("T-8", status="discarded", dependsOn="T-5"),
    **{r: row(r, status="ready" if r == "R-plain" else "rework", ticket=f"tickets/{r}.md") for r in TICKETS},
    "R-cell": row("R-cell", status="ready"),
    "R-gone": row("R-gone", status="ready", ticket="tickets/R-gone.md"),
}
NEW_ROW = row("N-1", title="New", status="draft")


def table(without=(), **changed):
    rows = {**TABLE_ROWS, **changed}
    return PREAMBLE + HEADER + SEPARATOR + b"".join(v for k, v in rows.items() if k not in without)


def archive(*rows):
    return ARCHIVE_HEADER + HEADER + SEPARATOR + b"".join(TABLE_ROWS[r] for r in rows)


GRAPH = PREAMBLE + HEADER + SEPARATOR
DUPES = (row("T-1", title="First", status="ready"), row("T-1", title="Second", status="ready"))
NO_DEPENDS = (b"| id | title | status |\n|----|-------|--------|\n", b"| T-1 | First | ready |\n",
              b"| T-2 | Second | ready |\n")
LINKED_T2 = row("T-2", title="y")[:-1] + b"\xff\xfe"

# state -> (graph bytes, ARCHIVE.md bytes or None)
WORLDS = {
    "table": (table() + PROSE, None),
    "table-set": (table(**{"T-1": row("T-1", title="a \\| b", status="draft", branch=BRANCH)}) + PROSE, None),
    "table-added": (table() + NEW_ROW + PROSE, None),
    "archived": (table(without=("T-5",)) + PROSE, archive("T-5")),
    "archived-twice": (table(without=("T-5", "T-6")) + PROSE, archive("T-5", "T-6")),
    "empty": (GRAPH + PROSE, None),
    "empty-added": (GRAPH + NEW_ROW + PROSE, None),
    "headerless": (b"# Notes\n\nNo task table here.\n\n| name | value |\n|------|-------|\n| a | b |\n", None),
    "bad-row": (GRAPH + row("T-1", title="ok") + row("T-2", title="a | b"), None),
    "two-tables": (GRAPH + row("T-1", title="x") + b"\nA second table:\n\n| id | note |\n|----|------|\n| X-1 | y |\n",
                   None),
    "dupes": (GRAPH + DUPES[0] + DUPES[1], None),
    "dupes-set": (GRAPH + DUPES[0] + row("T-1", title="Second", status="draft", branch=BRANCH), None),
    "dupes-archived": (GRAPH + DUPES[0], ARCHIVE_HEADER + HEADER + SEPARATOR + DUPES[1]),
    "no-depends": (b"".join(NO_DEPENDS), None),
    "no-depends-archived": (NO_DEPENDS[0] + NO_DEPENDS[2], ARCHIVE_HEADER + NO_DEPENDS[0] + NO_DEPENDS[1]),
    "linked": (GRAPH + row("T-1", title="x", status="ready") + LINKED_T2, None),
    "linked-set": (GRAPH + row("T-1", title="x", status="draft", branch=BRANCH) + LINKED_T2 + b"\n", None),
}
LINKED = ("linked", "linked-set")


class GraphModel(ModelCase):
    MODEL = "graph"
    with_state = False

    @property
    def dir(self):
        return os.path.join(self.s.root, "project")

    @property
    def graph(self):
        return os.path.join(self.dir, "TASK-GRAPH.md")

    @property
    def target(self):
        return os.path.join(self.s.root, "elsewhere", "graph.md")

    @property
    def archive(self):
        return os.path.join(self.dir, "ARCHIVE.md")

    def build(self, name):
        graph, archived = WORLDS[name]
        os.makedirs(os.path.join(self.dir, "tickets"))
        for ticket, text in TICKETS.items():
            with open(os.path.join(self.dir, "tickets", ticket + ".md"), "w") as f:
                f.write(text)
        path = self.graph
        if name in LINKED:
            os.makedirs(os.path.dirname(self.target))
            os.symlink(self.target, self.graph)
            path = self.target
        with open(path, "wb") as f:
            f.write(graph)
        if archived is not None:
            with open(self.archive, "wb") as f:
                f.write(archived)

    def holds(self, name):
        graph, archived = WORLDS[name]
        if os.path.islink(self.graph) != (name in LINKED):
            return False
        if name in LINKED and os.readlink(self.graph) != self.target:
            return False
        with open(self.graph, "rb") as f:
            if f.read() != graph:
                return False
        if archived is None:
            return not os.path.lexists(self.archive)
        with open(self.archive, "rb") as f:
            return f.read() == archived

    def state_table(self):
        self.build("table")

    def state_table_set(self):
        self.build("table-set")

    def state_table_added(self):
        self.build("table-added")

    def state_archived(self):
        self.build("archived")

    def state_archived_twice(self):
        self.build("archived-twice")

    def state_empty(self):
        self.build("empty")

    def state_empty_added(self):
        self.build("empty-added")

    def state_headerless(self):
        self.build("headerless")

    def state_bad_row(self):
        self.build("bad-row")

    def state_two_tables(self):
        self.build("two-tables")

    def state_dupes(self):
        self.build("dupes")

    def state_dupes_set(self):
        self.build("dupes-set")

    def state_dupes_archived(self):
        self.build("dupes-archived")

    def state_no_depends(self):
        self.build("no-depends")

    def state_no_depends_archived(self):
        self.build("no-depends-archived")

    def state_linked(self):
        self.build("linked")

    def state_linked_set(self):
        self.build("linked-set")

    def is_table(self):
        return self.holds("table")

    def is_table_set(self):
        return self.holds("table-set")

    def is_table_added(self):
        return self.holds("table-added")

    def is_archived(self):
        return self.holds("archived")

    def is_archived_twice(self):
        return self.holds("archived-twice")

    def is_empty(self):
        return self.holds("empty")

    def is_empty_added(self):
        return self.holds("empty-added")

    def is_headerless(self):
        return self.holds("headerless")

    def is_bad_row(self):
        return self.holds("bad-row")

    def is_two_tables(self):
        return self.holds("two-tables")

    def is_dupes(self):
        return self.holds("dupes")

    def is_dupes_set(self):
        return self.holds("dupes-set")

    def is_dupes_archived(self):
        return self.holds("dupes-archived")

    def is_no_depends(self):
        return self.holds("no-depends")

    def is_no_depends_archived(self):
        return self.holds("no-depends-archived")

    def is_linked(self):
        return self.holds("linked")

    def is_linked_set(self):
        return self.holds("linked-set")

    def on_graph(self, *args):
        return [self.graph, *args], {}

    def input_too_few(self):
        return self.on_graph()

    def input_missing_file(self):
        return [os.path.join(self.dir, "absent.md"), "frob", "a|b"], {}

    def input_pipe_first(self):
        return self.on_graph("frob", "a|b")

    def input_set_pipe(self):
        return self.on_graph("set", "T-1", "title=a|b")

    def input_add_newline(self):
        return self.on_graph("add", "id=N-1", "title=a\nb")

    def input_get_usage(self):
        return self.on_graph("get", "T-1", "T-2")

    def input_archive_usage(self):
        return self.on_graph("archive")

    def input_set_usage(self):
        return self.on_graph("set", "T-1")

    def input_add_usage(self):
        return self.on_graph("add", "title=x")

    def input_unknown_cmd(self):
        return self.on_graph("frob", "T-1")

    def input_get(self):
        return self.on_graph("get", "T-1")

    def input_get_missing(self):
        return self.on_graph("get", "T-9")

    def input_set(self):
        return self.on_graph("set", "T-1", "status=draft", "branch=a\\tb\\\\c")

    def input_set_missing(self):
        return self.on_graph("set", "T-9", "status=draft")

    def input_set_unknown_col(self):
        return self.on_graph("set", "T-1", "nope=x")

    def input_set_not_pair(self):
        return self.on_graph("set", "T-1", "status")

    def input_add(self):
        return self.on_graph("add", "id=N-1", "title=New", "status=draft")

    def input_add_exists(self):
        return self.on_graph("add", "id=T-1")

    def input_add_unknown_col(self):
        return self.on_graph("add", "id=N-1", "nope=x")

    def input_add_not_pair(self):
        return self.on_graph("add", "id=N-1", "junk")

    def input_list(self):
        return self.on_graph("list")

    def input_list_cols(self):
        return self.on_graph("list", "status", "title")

    def input_list_unknown(self):
        return self.on_graph("list", "nope")

    def input_archive_free(self):
        return self.on_graph("archive", "T-5")

    def input_archive_space(self):
        return self.on_graph("archive", "T-1")

    def input_archive_comma(self):
        return self.on_graph("archive", "T-2")

    def input_archive_later(self):
        return self.on_graph("archive", "T-6")

    def input_archive_missing(self):
        return self.on_graph("archive", "T-9")

    def input_rework_open(self):
        return self.on_graph("set", "R-open", "status=rework")

    def input_rework_respec(self):
        return self.on_graph("set", "R-respec", "status=rework")

    def input_rework_ticked(self):
        return self.on_graph("set", "R-ticked", "status=rework")

    def input_rework_plain(self):
        return self.on_graph("set", "R-plain", "status=rework")

    def input_rework_fenced(self):
        return self.on_graph("set", "R-fenced", "status=rework")

    def input_rework_tilde(self):
        return self.on_graph("set", "R-tilde", "status=rework")

    def input_rework_no_cell(self):
        return self.on_graph("set", "R-cell", "status=rework")

    def input_rework_no_file(self):
        return self.on_graph("set", "R-gone", "nope=x", "status=rework")

    def input_rework_last(self):
        return self.on_graph("set", "R-plain", "status=rework", "status=ready")

    def input_rework_not_last(self):
        return self.on_graph("set", "R-plain", "status=ready", "status=rework")

    def input_rework_missing(self):
        return self.on_graph("set", "T-9", "status=rework")


class ModelOriginTest(unittest.TestCase):
    def test_the_live_graph_sh_is_gone(self):
        self.assertFalse(os.path.exists(os.path.join(PLUGIN_ROOT, "scripts", "graph.sh")))


if __name__ == "__main__":
    unittest.main()

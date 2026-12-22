"""State-machine model of scripts/decided (tests/acceptance/models/decided.json).

A state is the file set of the project dir. Builders write that set from `WORLDS` into an emptied project
dir, and a predicate holds when the dir holds exactly that set, so states are disjoint by construction and
a run that wrote any state file would leave its state.
"""
import os
import shutil
import subprocess
import unittest

from fixture import TIMEOUT
from modelcheck import ModelCase
from test_decided import DESIGN, GRAPH_HEAD, PROJECT, item, row

SPACED = PROJECT.replace("Keep the bot on one server", "Keep the   bot\ton  one server")
NO_ENTRIES = "## Decisions\n\n<!-- nothing -->\n\n## Open questions\n"
QUESTIONS = ("# Q\n\n" + item("Q1", "Which db?", "ENG-1", "Postgres please\nmore")
             + item("Q2", "Open one?", "ENG-1") + item("Q3", "glossed", "ENG-175 the title", "yes"))
GRAPH = GRAPH_HEAD + row("ENG-1", "M1") + row("ENG-2", "none") + row("ENG-3", "M9")
FULL = {
    "PROJECT.md": SPACED,
    "design/M1.md": DESIGN,
    "design/none.md": DESIGN,
    "TASK-GRAPH.md": GRAPH,
    "ARCHIVE.md": GRAPH_HEAD + row("ENG-4", "M1"),
    "QUESTIONS.md": QUESTIONS,
}
WORLDS = {
    "no-project-md": {},
    "bad-encoding": {"PROJECT.md": SPACED, "TASK-GRAPH.md": b"\xff\xfe not utf-8\n"},
    "bad-table": {"PROJECT.md": SPACED, "TASK-GRAPH.md": GRAPH_HEAD + "| ENG-1 | t |\n"},
    "empty": {"PROJECT.md": NO_ENTRIES},
    "full": FULL,
    "no-design": {name: text for name, text in FULL.items() if name != "design/M1.md"},
}


def as_bytes(text):
    return text if isinstance(text, bytes) else text.encode()


class DecidedModel(ModelCase):
    MODEL = "decided"

    def _sh_path(self):
        """The old script imports `board` from `<scripts>/../bot`, which `old_scripts` does not extract."""
        path = super()._sh_path()
        old = os.path.dirname(os.path.dirname(path))
        bot = os.path.join(old, "bot")
        if old != os.path.dirname(self.SCRIPTS_DIR) and not os.path.isdir(bot):
            archive = subprocess.run(["git", "-C", self.HISTORY_REPO, "archive", self.MODEL_DATA.origin_commit,
                                      "bot"], capture_output=True, timeout=TIMEOUT, check=True).stdout
            try:
                subprocess.run(["tar", "-x", "-C", old], input=archive, timeout=TIMEOUT, check=True)
            except BaseException:
                shutil.rmtree(bot, ignore_errors=True)
                raise
        return path

    def build(self, state):
        shutil.rmtree(self.s.project, ignore_errors=True)
        os.makedirs(self.s.project)
        for name, text in WORLDS[state].items():
            path = os.path.join(self.s.project, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as f:
                f.write(as_bytes(text))

    def holds(self, state):
        found = {}
        for base, _, names in os.walk(self.s.project):
            for name in names:
                path = os.path.join(base, name)
                with open(path, "rb") as f:
                    found[os.path.relpath(path, self.s.project)] = f.read()
        return found == {name: as_bytes(text) for name, text in WORLDS[state].items()}

    def state_no_project_md(self): self.build("no-project-md")
    def state_bad_encoding(self): self.build("bad-encoding")
    def state_bad_table(self): self.build("bad-table")
    def state_empty(self): self.build("empty")
    def state_full(self): self.build("full")
    def state_no_design(self): self.build("no-design")

    def is_no_project_md(self): return self.holds("no-project-md")
    def is_bad_encoding(self): return self.holds("bad-encoding")
    def is_bad_table(self): return self.holds("bad-table")
    def is_empty(self): return self.holds("empty")
    def is_full(self): return self.holds("full")
    def is_no_design(self): return self.holds("no-design")

    def ids(self, *ids):
        return [self.s.project, *ids], {}

    def input_usage_none(self): return [], {}
    def input_usage_dir_only(self): return self.ids()
    def input_usage_empty_id(self): return self.ids("")
    def input_usage_empty_dir(self): return ["", "ENG-1"], {}
    def input_task(self): return self.ids("ENG-1")
    def input_archived(self): return self.ids("ENG-4")
    def input_milestone(self): return self.ids("M1")
    def input_backlog(self): return self.ids("backlog")
    def input_no_milestone(self): return self.ids("ENG-2")
    def input_several(self): return self.ids("ENG-1", "ENG-4", "M1")
    def input_first_token(self): return self.ids("ENG-175")
    def input_gloss_word(self): return self.ids("title")


if __name__ == "__main__":
    unittest.main()

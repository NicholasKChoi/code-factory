"""State-machine model of scripts/fold-knowledge (tests/acceptance/models/fold-knowledge.json).

A state is the set of files under `projects/` plus the four root knowledge files of the state dir, each
with its full content (`TREES`); a builder replaces both with the tree, and a predicate compares the whole
tree, so a missing marker, a kept source, a misrouted section, or a stray write fails the model.
"""
import os
import shutil
import unittest

from fixture import PLUGIN_ROOT
from modelcheck import ModelCase

ROOT_FILES = ("INVARIANTS.md", "spec-checklist.md", "LESSONS.md", "CONTEXT.md")

INV = "# Invariants\n\n## Rule one\nStays true.\n"
SPEC = "# Spec checklist\n\n- check one\n"
LES = "# Lessons\n\n## Lesson A\nDo it.\n"
ROOT_INV = "# Invariants\n\nroot rule\n"
ROOT_SPEC = "# Spec-review checklist\n\nroot check\n"
ROOT_LES = "# Repo lessons\n\nroot lesson\n"
MARK = "<!-- from project alpha -->"

CONTEXT = ("# Context\n\n## COMPONENT MODEL\nParts and wiring.\n\n## Purpose\nWhy it exists.\n\n"
           "## key Surfaces\nThe API.\n\n## Open questions\n<!-- none -->\n\n## Design Docs\nSee design.\n\n"
           "## Key surfaces area\nNot a repo section.\n")
ROOT_CTX = "# Context\n\nroot ctx\n"
PROJECT = "# alpha\n"
CTX_REPO = "## COMPONENT MODEL\nParts and wiring.\n\n## key Surfaces\nThe API.\n\n## Design Docs\nSee design."
CTX_PROJECT = "## Purpose\nWhy it exists.\n\n## Key surfaces area\nNot a repo section."

EMPTY_FILES = {
    "projects/alpha/PROJECT.md": PROJECT,
    "projects/alpha/INVARIANTS.md": "# Invariants\n\n<!-- nothing yet -->\n## Heading only\n",
    "projects/alpha/spec-checklist.md": "# Spec\n\n|---|---|\n|:--|--:|\n",
    "projects/alpha/LESSONS.md": "",
    "projects/alpha/CONTEXT.md": "# Context\n\n## Purpose\n<!-- x -->\n",
}
FOLD_NEW = {
    "projects/alpha/PROJECT.md": PROJECT,
    "projects/alpha/INVARIANTS.md": INV,
    "projects/alpha/spec-checklist.md": SPEC,
    "projects/alpha/LESSONS.md": LES,
}
FOLD_ONTO = {**FOLD_NEW, "INVARIANTS.md": ROOT_INV, "spec-checklist.md": ROOT_SPEC, "LESSONS.md": ROOT_LES}
TWO = {
    "projects/beta/LESSONS.md": "# Lessons\n\nbeta lesson\n",
    "projects/alpha/LESSONS.md": "# Lessons\n\nalpha lesson\n",
    "projects/NOTES.txt": "stray\n",
}

TREES = {
    "no-projects": {},
    "bare": {"projects/test/PROJECT.md": PROJECT},
    "fold-new": FOLD_NEW,
    "fold-onto": FOLD_ONTO,
    "empty-files": EMPTY_FILES,
    "context-new": {"projects/alpha/CONTEXT.md": CONTEXT},
    "context-onto": {"projects/alpha/CONTEXT.md": CONTEXT, "projects/alpha/PROJECT.md": "# alpha\n\n## Decisions\nx\n",
                     "CONTEXT.md": ROOT_CTX},
    "context-project-only": {"projects/alpha/CONTEXT.md": "# Context\n\n## Purpose\nWhy.\n\n## Design docs\n<!-- none -->\n"},
    "two-projects": TWO,
    "folded-new": {
        "projects/alpha/PROJECT.md": PROJECT,
        "INVARIANTS.md": f"# Invariants\n\n{MARK}\n\n## Rule one\nStays true.\n",
        "spec-checklist.md": f"# Spec-review checklist\n\n{MARK}\n\n- check one\n",
        "LESSONS.md": f"# Repo lessons\n\n{MARK}\n\n## Lesson A\nDo it.\n",
    },
    "folded-onto": {
        "projects/alpha/PROJECT.md": PROJECT,
        "INVARIANTS.md": f"# Invariants\n\nroot rule\n\n{MARK}\n\n## Rule one\nStays true.\n",
        "spec-checklist.md": f"# Spec-review checklist\n\nroot check\n\n{MARK}\n\n- check one\n",
        "LESSONS.md": f"# Repo lessons\n\nroot lesson\n\n{MARK}\n\n## Lesson A\nDo it.\n",
    },
    "folded-empty": {"projects/alpha/PROJECT.md": PROJECT},
    "folded-context-new": {
        "CONTEXT.md": f"# Context\n\n{MARK}\n\n{CTX_REPO}\n",
        "projects/alpha/PROJECT.md": f"\n\n<!-- from CONTEXT.md -->\n\n{CTX_PROJECT}\n",
    },
    "folded-context-onto": {
        "CONTEXT.md": f"# Context\n\nroot ctx\n\n{MARK}\n\n{CTX_REPO}\n",
        "projects/alpha/PROJECT.md": f"# alpha\n\n## Decisions\nx\n\n<!-- from CONTEXT.md -->\n\n{CTX_PROJECT}\n",
    },
    "folded-context-project-only": {
        "projects/alpha/PROJECT.md": "\n\n<!-- from CONTEXT.md -->\n\n## Purpose\nWhy.\n",
    },
    "folded-two": {
        "LESSONS.md": "# Repo lessons\n\n<!-- from project alpha -->\n\nalpha lesson"
                      "\n\n<!-- from project beta -->\n\nbeta lesson\n",
        "projects/NOTES.txt": "stray\n",
    },
}


class FoldKnowledgeModel(ModelCase):
    MODEL = "fold-knowledge"

    def snapshot(self):
        tree = {}
        for name in ROOT_FILES:
            path = os.path.join(self.s.factory, name)
            if os.path.isfile(path):
                tree[name] = self.read(path)
        projects = os.path.join(self.s.factory, "projects")
        for here, _, files in os.walk(projects):
            for name in files:
                path = os.path.join(here, name)
                tree[os.path.relpath(path, self.s.factory)] = self.read(path)
        return tree

    @staticmethod
    def read(path):
        with open(path) as f:
            return f.read()

    def build(self, name):
        for root_file in ROOT_FILES:
            if os.path.exists(os.path.join(self.s.factory, root_file)):
                os.unlink(os.path.join(self.s.factory, root_file))
        shutil.rmtree(os.path.join(self.s.factory, "projects"))
        for rel, text in TREES[name].items():
            path = os.path.join(self.s.factory, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write(text)

    def holds(self, name):
        return self.snapshot() == TREES[name]

    def state_no_projects(self): self.build("no-projects")
    def state_bare(self): self.build("bare")
    def state_fold_new(self): self.build("fold-new")
    def state_fold_onto(self): self.build("fold-onto")
    def state_empty_files(self): self.build("empty-files")
    def state_context_new(self): self.build("context-new")
    def state_context_onto(self): self.build("context-onto")
    def state_context_project_only(self): self.build("context-project-only")
    def state_two_projects(self): self.build("two-projects")
    def state_folded_new(self): self.build("folded-new")
    def state_folded_onto(self): self.build("folded-onto")
    def state_folded_empty(self): self.build("folded-empty")
    def state_folded_context_new(self): self.build("folded-context-new")
    def state_folded_context_onto(self): self.build("folded-context-onto")
    def state_folded_context_project_only(self): self.build("folded-context-project-only")
    def state_folded_two(self): self.build("folded-two")

    def is_no_projects(self): return self.holds("no-projects") and not os.path.exists(self.projects())
    def is_bare(self): return self.holds("bare")
    def is_fold_new(self): return self.holds("fold-new")
    def is_fold_onto(self): return self.holds("fold-onto")
    def is_empty_files(self): return self.holds("empty-files")
    def is_context_new(self): return self.holds("context-new")
    def is_context_onto(self): return self.holds("context-onto")
    def is_context_project_only(self): return self.holds("context-project-only")
    def is_two_projects(self): return self.holds("two-projects")
    def is_folded_new(self): return self.holds("folded-new")
    def is_folded_onto(self): return self.holds("folded-onto")
    def is_folded_empty(self): return self.holds("folded-empty")
    def is_folded_context_new(self): return self.holds("folded-context-new")
    def is_folded_context_onto(self): return self.holds("folded-context-onto")
    def is_folded_context_project_only(self): return self.holds("folded-context-project-only")
    def is_folded_two(self): return self.holds("folded-two")

    def projects(self):
        return os.path.join(self.s.factory, "projects")

    def input_run(self):
        return [self.s.factory], {}

    def input_no_argument(self):
        return [], {}

    def input_empty_argument(self):
        return [""], {}


class ModelOriginTest(unittest.TestCase):
    def test_the_live_sh_is_gone_and_the_port_stands_in_its_place(self):
        scripts = os.path.join(PLUGIN_ROOT, "scripts")
        self.assertFalse(os.path.exists(os.path.join(scripts, "fold-knowledge.sh")))
        with open(os.path.join(scripts, "fold-knowledge.py")) as f:
            text = f.read()
        self.assertTrue(text.startswith("#!/usr/bin/env python3\n"))
        self.assertIn("fold-knowledge.py", text.split('"""')[1])
        self.assertNotIn("fold-knowledge.sh", text)


if __name__ == "__main__":
    unittest.main()

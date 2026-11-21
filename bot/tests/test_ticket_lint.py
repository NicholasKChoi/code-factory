import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
SCRIPT = os.path.join(ROOT, "scripts", "ticket-lint.py")
TEMPLATE = os.path.join(ROOT, "templates", "ticket.md")

TICKET = """# ENG-001: Example

- **Type**: {type}
- **Component**: scripts
- **Milestone**: none
- **Priority**: high
- **Risk**: low
- **Invariants**: none
- **Unverified assumptions**: none
- **LOC estimate**: 5
- **Depends on**: none
- **On merge**: none
- **Source**: test

## Context

Why.

## Scope

What.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] It works

## Open questions

none
"""


def lint(path):
    r = subprocess.run([sys.executable, SCRIPT, path], capture_output=True, text=True)
    return r.returncode, r.stdout


class TicketLintTypeTest(unittest.TestCase):
    def lint_type(self, typ):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "ENG-001-example.md")
            with open(path, "w") as f:
                text = TICKET.format(type=typ)
                if typ == "Bug":
                    text = text.replace("Why.\n", "Why.\n\nDocs: none, file a docs item.\n")
                f.write(text)
            return lint(path)

    def test_valid_types_pass(self):
        for typ in ("Docs", "Chore", "Bug"):
            with self.subTest(typ=typ):
                self.assertEqual(self.lint_type(typ), (0, ""))

    def test_unknown_type_is_an_error_naming_every_valid_type(self):
        code, out = self.lint_type("Docz")
        self.assertEqual(code, 1)
        self.assertIn("type: Type is 'Docz'; must be exactly Feature, Bug, Chore, or Docs", out)

    def test_legacy_type_warns_naming_every_valid_type(self):
        code, out = self.lint_type("Task")
        self.assertEqual(code, 0)
        self.assertIn("use Feature, Bug, Chore, or Docs", out)

    def test_template_lints_clean(self):
        self.assertEqual(lint(TEMPLATE), (0, ""))


if __name__ == "__main__":
    unittest.main()

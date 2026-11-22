import os
import subprocess
import sys
import unittest

from fixture import PLUGIN_ROOT, ScratchCase

SCRIPT = os.path.join(PLUGIN_ROOT, "scripts", "ticket-lint.py")

INVARIANTS = """# Invariants

<!--
Example:

## Refunds never exceed the charge
Paths: src/billing/**
-->

## Guarded dir
Rule text.
Paths: dir/**, scripts/*.sh, q/?.py, x/a.sh, **/run.sh

## State scripts
Rule text.
Paths: s/*state*.sh

## Everywhere
Holds on every path, no Paths line.
"""

TICKET = """# T-001: title

- **Type**: Chore
- **Component**: x
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: {inv}
- **Unverified assumptions**: none
- **LOC estimate**: 1
- **Depends on**: none
- **On merge**: none
- **Source**: test

## Context

c

## Scope

{scope}

## Diagrams

none

## Acceptance criteria

- [ ] one

## Open questions

none
"""

GLOB_CASES = [
    ("dir/a.py", True), ("dir/a/b/c.py", True), ("other/a.py", False),
    ("scripts/x.sh", True), ("scripts/sub/x.sh", False),
    ("scripts/foo.py", False),
    ("s/foo-state.sh", True), ("s/state.sh", True),
    ("s/foo.sh", False), ("s/sub/state.sh", False),
    ("q/a.py", True), ("q/ab.py", False), ("q//.py", False),
    ("x/a.sh", True), ("x/absh", False), ("x/a.sh.bak", False),
]


TWO = "- `dir/a.py`: edit\n- `s/x-state.sh`: edit"
BOTH = {"Guarded dir", "State scripts"}
MISSING_CASES = [
    (TWO, "none", BOTH),
    (TWO, "Everywhere", BOTH),
    (TWO, "Guarded dir (reason)", {"State scripts"}),
    (TWO, "gUARDED DIR", {"State scripts"}),
    (TWO, "Guarded dir, State scripts", set()),
    ("- `dir/a.py`: edit", "gUARDED DIR", set()),
]


class InvariantsLintCase(ScratchCase):
    def setUp(self):
        super().setUp()
        self.tickets = os.path.join(self.s.project, "tickets")
        os.makedirs(self.tickets)
        self.write(os.path.join(self.s.factory, "INVARIANTS.md"), INVARIANTS)

    def write(self, path, text):
        with open(path, "w") as f:
            f.write(text)

    def lint(self, scope, inv="none", *args):
        path = os.path.join(self.tickets, "T-001-title.md")
        self.write(path, TICKET.format(inv=inv, scope=scope))
        return subprocess.run([sys.executable, SCRIPT, *args, path], cwd=self.s.root,
                              capture_output=True, text=True, timeout=60)

    def test_none_with_guarded_scope_path_errors_and_listing_passes(self):
        done = self.lint("- `dir/a.py`: edit")
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn("invariants:", done.stdout)
        self.assertIn("`dir/a.py`", done.stdout)
        self.assertIn("Guarded dir", done.stdout)
        self.assertIn(":8: invariants", done.stdout)
        ok = self.lint("- `dir/a.py`: edit", inv="Guarded dir")
        self.assertEqual(ok.returncode, 0, ok.stdout)

    def test_every_unnamed_matching_entry_is_reported(self):
        for scope, inv, missing in MISSING_CASES:
            with self.subTest(inv=inv, scope=scope):
                done = self.lint(scope, inv=inv)
                self.assertEqual(done.returncode, 1 if missing else 0, done.stdout)
                self.assertEqual(done.stdout.count(": invariants:"), len(missing), done.stdout)
                for title in ("Guarded dir", "State scripts"):
                    if title in missing:
                        self.assertIn(f"'{title}'", done.stdout)
                    else:
                        self.assertNotIn(f"'{title}'", done.stdout)
                if "State scripts" in missing:
                    self.assertIn("`s/x-state.sh`", done.stdout)
                if missing:
                    self.assertIn(":8: invariants", done.stdout)

    def test_listed_entry_without_matching_scope_passes(self):
        done = self.lint("- `elsewhere/x.py`", inv="Guarded dir, State scripts")
        self.assertEqual(done.returncode, 0, done.stdout)

    def test_glob_semantics(self):
        for path, matches in GLOB_CASES:
            with self.subTest(path=path):
                done = self.lint(f"- `{path}`")
                self.assertEqual(done.returncode, 1 if matches else 0, done.stdout)

    def test_non_matches_leave_none_passing(self):
        cases = {
            "no glob matches": "- `elsewhere/x.py`",
            "entry without Paths line": "- `README.md` and `docs/guide.md`",
            "only after the out-of-scope marker": "- `ok/x.py`\n\n**Out of scope:** `dir/a.py`",
            "token with a space": "- run `bash scripts/run.sh` first",
            "only the comment example glob": "- `src/billing/refund.py`",
        }
        for name, scope in cases.items():
            with self.subTest(name):
                done = self.lint(scope)
                self.assertEqual(done.returncode, 0, done.stdout)

    def test_unchanged_mention_before_out_of_scope_still_fires(self):
        done = self.lint("- keep `dir/a.py` as is\n\n**Out of scope:** `ok/x.py`")
        self.assertEqual(done.returncode, 1, done.stdout)

    def test_file_symbol_token_matches_on_file_part(self):
        done = self.lint("- `dir/a.py:some_func`")
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn("`dir/a.py`", done.stdout)

    def test_explicit_file_overrides_state_dir_and_missing_skips(self):
        other = os.path.join(self.s.root, "other-invariants.md")
        self.write(other, "# I\n\n## Other\nPaths: zzz/**\n")
        self.assertEqual(self.lint("- `dir/a.py`", "none", "--invariants", other).returncode, 0)
        self.assertEqual(self.lint("- `zzz/a.py`", "none", "--invariants", other).returncode, 1)
        os.remove(os.path.join(self.s.factory, "INVARIANTS.md"))
        self.assertEqual(self.lint("- `dir/a.py`").returncode, 0)

    def test_template_lints_clean(self):
        template = os.path.join(PLUGIN_ROOT, "templates", "ticket.md")
        done = subprocess.run([sys.executable, SCRIPT, "--invariants",
                               os.path.join(self.s.factory, "INVARIANTS.md"), template],
                              capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stdout)


if __name__ == "__main__":
    unittest.main()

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

    def test_non_none_field_still_checked_and_naming_the_entry_passes(self):
        scope = "- `dir/a.py`: edit\n- `s/x-state.sh`: edit"
        done = self.lint(scope, inv="Guarded dir (reason)")
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn("'State scripts'", done.stdout)
        self.assertIn("`s/x-state.sh`", done.stdout)
        self.assertNotIn("'Guarded dir'", done.stdout)
        self.assertIn(":8: invariants", done.stdout)
        ok = self.lint(scope, inv="Guarded dir, State scripts")
        self.assertEqual(ok.returncode, 0, ok.stdout)

    def test_every_missing_entry_is_reported_in_one_run(self):
        scope = "- `dir/a.py`: edit\n- `s/x-state.sh`: edit"
        for inv in ("none", "Everywhere"):
            with self.subTest(inv):
                done = self.lint(scope, inv=inv)
                self.assertEqual(done.returncode, 1, done.stdout)
                self.assertEqual(done.stdout.count(": invariants:"), 2, done.stdout)
                self.assertIn("'Guarded dir'", done.stdout)
                self.assertIn("'State scripts'", done.stdout)

    def test_name_match_ignores_case_and_other_entry_is_still_reported(self):
        scope = "- `dir/a.py`: edit\n- `s/x-state.sh`: edit"
        done = self.lint(scope, inv="gUARDED DIR")
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertEqual(done.stdout.count(": invariants:"), 1, done.stdout)
        self.assertIn("'State scripts'", done.stdout)
        ok = self.lint("- `dir/a.py`: edit", inv="gUARDED DIR")
        self.assertEqual(ok.returncode, 0, ok.stdout)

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

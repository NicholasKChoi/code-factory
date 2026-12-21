# ENG-259 spec-gate report

ticket-lint at origin/main: no errors, no warnings. Read at origin/main; ENG-254 only affects `scripts/run-pass.py` and the new rework.py, so it does not change `scripts/ticket-lint.py`.

## Notes

- `verdict.FENCE` and `fence_map` exist as the ticket says (`scripts/verdict.py` lines 90 and 132). `ticket-lint.py` already puts its own directory on `sys.path`, so `import verdict` works. Either route is fine.
- The `h2` assignment at `scripts/ticket-lint.py` line 407 is the only one in `lint`. The Rework, Re-spec, count, order, History, Open questions, and tag-range checks all read it, as Scope says.

## Spec gaps

- Scope / criterion 3 - Scope names `lint`'s `h2` and `section`, but `scope_paths` (`scripts/ticket-lint.py` line 150) has the same unfenced `l.startswith("## ")` bound. It feeds the spec checks (lines 193, 367, 479) and `scripts/ticket-deps.py` line 42. Criterion 3 says Scope paths after a fenced `## ` line are still checked, so fixing only `section` leaves `scope_paths` stopping early and an implementer would guess. Fix: add `scope_paths` to Scope, with its body ending at the next non-fenced `## ` line, and add a criterion that a Scope path after a fenced `## ` line is still returned by `scope_paths`. [mechanical]
- Scope `section` - `section` and `scope_paths` find the section start with `l.strip() == "## <name>"` over all lines, so a fenced `## Scope` or `## Context` line before the real one can be taken as the start. The ticket covers only the end bound. Fix: Scope states that the start lookup in both also skips fenced lines, and criterion 3 gets a case where a fenced `## Scope` line before the real Scope does not become the section start. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 2 owner=0 mechanical=2

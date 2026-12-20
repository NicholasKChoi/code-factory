# ENG-252 spec-gate report 4

Read at origin/main (2489f11). ENG-246 (`state.py`) has no branch tip, so its names were checked against its
ticket: `graph`, `deps`, `checkpoint`, `recorded_head`, `StateError` match this ticket's use.
`ticket-lint.py` exits with warnings only: sibling-overlap (hubFiles `commands/manage.md` and `docs/guide.md`,
cited-only files, and the ENG-250 `declines.py` mention, which this ticket only imports) and review-only on
criteria 14 and 15, which cover prose no test can run, so they are acceptable. All six gaps of report 2 are
closed in this version.

## Notes

- Grounding holds: `next.max_merge_risk` (raises `Failure` on an unknown value, returns None when empty or
  unset, and `next.read` returns "" for a missing REPO.md), `next.unquote`, `mdtable.TableError`,
  `declines.latest/prints/carried_head/CLASSES`, the `merge.sh` `import next as nx` pattern, and `stale-body.sh
  check` (exit 3, `open #<n> stale-body` / `open #<n> unsaved`) all match the ticket. `checks-evidence.sh`
  exit codes (0, 1, 5, 124) and its `qualified at <sha>` / `not qualified at <sha>` / `no current head` lines
  match.
- Item 17: the ticket adds no exception to a rule stated elsewhere. Item 14: ENG-250's Head pin site was
  dropped and ENG-256 depends on this ticket, so no throwaway work. Item 11: the stale docs found by grep are
  the ones Scope names (manage.md Auto-merge, the Stale PR body bullet, the `merge.sh` header, the
  `docs/guide.md` `PR` row); `commands/init.md:186`, `commands/upgrade.md:54`, and `scripts/allow.sh:14`
  stay true. `pipelines/retro.md:12` and `docs/guide.md:564` say "auto-merges those that qualify" and stay
  true.
- Risk `high` is right (merge gate). Hotspots (class order, lazy `stale-body.sh check`, pin source, repeat
  check on the recorded head, never `gh pr ready`/`gh pr merge`, risk read from the body, `stack` on
  `integrated`) each have a failing-test criterion.

## Spec gaps

- Scope class 5 (pin and `no-head`) and Acceptance 5, 6 - the pin rule is stated for exit 0 ("taken ... only on exit 0"; "otherwise `state.recorded_head`"), but `no-head` fires "when no pin can be read", so the result for `open-pr` with `requireChecks` true and a non-zero `<checks>` exit (124, 5, other) with no recorded head is unstated: it is `no-head` if the pin is read first (no-head precedes the checks classes), or `checks-pending`/`checks-failed` if the pin is only needed once checks hold. An implementer guesses, and the two readings print different classes for the same call. Acceptance 6's `open-pr` exit 124 `not qualified at <sha>` row also holds only when a head is recorded. Fix: Scope states whether a non-zero `<checks>` exit with no readable pin is `no-head` or the checks class (the old Auto-merge text reserves `no-head` for a failed PR view or exit 1 `no current head`), and Acceptance 5 or 6 adds that row; Acceptance 6's setup records a head or says it does not.
- Acceptance 3 (class order) - "for each pair of simultaneously unmet adjacent classes" includes `checks-pending` and `checks-failed`, which cannot be unmet together (one `<checks>` exit gives one class), so the criterion asks for a case that cannot exist. Fix: Acceptance 3 names the adjacent pairs it covers: every adjacent pair in the Decline line order except `checks-pending`/`checks-failed`, with `no-head` and a checks class covered both ways (an absent recorded head with exit 124 or 1, and a recorded head with a `no current head` exit 1 line that would otherwise be `checks-failed`). [mechanical]
- Scope exit 3 (detail-drop rule) and Acceptance 7 - Scope says a detail ending in ` head <hex>` is dropped with the `issue:` line "the same way" as `merge.sh decline`, but no criterion exercises it, and this rule is what stops a `<checks>` line from faking a carried head and defeating the repeat rule. Fix: add a criterion for that case Scope already states: a `<checks>` line ending in ` head <hex>` gives the same stdout as `merge.sh decline` with that detail (the detail dropped, the `issue:` line printed), also when the repeat rule holds the decline line back; a test compares the two calls. [mechanical]

## Verdict

verdict: NEEDS_SPEC
gaps: 3 owner=0 mechanical=2

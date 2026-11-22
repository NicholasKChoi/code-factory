# ENG-132 spec gate (report 2)

Verdict: NEEDS_SPEC

ticket-lint printed no errors or warnings. Grounding checked at origin/main: the quoted manage.md sentences
("Skip `low` risk tasks.", "`skip` for a skipped trim or a `low` risk member", "Skipped trims, `low` risk
members, and base-only branches keep the rules above", the Lean clause, the step 4 "every batch member is
`low`, launch it on `sonnet`" sentence), the guide.md bullet and BATCH row, the README sentence, the
simplify-proof.sh header, and the init/upgrade lists all exist. The design C6 rows match the script's table.
test_allow_coverage.py's call regex handles the new call (no subcommand token, rule without a subcommand).

## Gaps

1. **Untested hotspots (item 16, risk high)** - Acceptance criterion 4 (manage.md) is "checked by reading;
   wording is not tested". It carries three decisions that no test fails on: (a) the fallback "a failed or
   denied call -> treat every member as `high`" ("a failure never weakens a gate" is the stated point),
   (b) that the manager passes each member's confirmed risk (not the stale or unconfirmed one) to the
   script, (c) that `simplify: none` launches no simplify agent while `run` passes `skip` only for
   script-printed `skip` members. Tech-lead returns NEEDS_SPEC for a hotspot met only by reading. Proposed
   fix: move the fail-closed decision into the script so a test pins it. Concretely, make the script treat
   an unknown risk word as `high` (matches manage.md "Unsure means the higher tier") and print the all-high
   decision lines at exit 0, with a table row asserting it; keep exit 2 only for no arguments or an odd
   argument count. The remaining prose-only case (denied call) is then covered by the existing
   `test_allow_coverage.py` criterion, which fails when the rule is missing, so a denial in practice cannot
   occur with the rule installed. State in the ticket that the manager's fallback applies only to a
   non-zero exit or a denial, and that the tested behavior is the script's. For (b) and (c), the script's
   per-member `trim|skip` lines are already the tested decision; say that the manager passes them through
   unchanged and drop the "falls back ... checked by reading" from the criteria as the thing that proves the
   hotspot.

## Notes

- The Overlap paragraph says ENG-123 is "in progress"; TASK-GRAPH shows it `integrated` (cbfe2ff). The step 4
  text at origin/main already carries ENG-123's "rebase them (Rebases)" wording, so the implementer edits on
  top of it. Update that paragraph so the implementer does not wait for or look for ENG-123's branch.
- The hand-off from the Context section to the draft ("design question 10") is fine; no open questions remain.
- Docs search criterion (5) is over doc and prompt wording, which is allowed. It covers `agents/` too; the
  only agent-side statement found (`agents/tech-lead.md` frontmatter `model: opus`) is the default the
  launch overrides and needs no edit.
- Items 1-15, 17 pass: no exception clauses are added (the rule is changed in every statement the ticket
  lists; `commands/manage.md` Lean line 830, line 1212, the Proof check and relaunch sentences, upgrade.md
  lines 31, 39, 50, init.md line 169, allow.sh header line 8 are all in Scope).

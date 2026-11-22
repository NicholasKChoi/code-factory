# ENG-121 review 6

Branch eng-121-ticket-lint-invariants-must-list-every-match, tip 91ecab45de1185947008d9eb2b622529bb28326c, base origin/main (full review, not delta).

**Verdict: REQUEST CHANGES** (one convention finding in the tests; the production change is correct)

## Blocking findings

1. `tests/acceptance/test_ticket_lint_invariants.py:104-132` - convention - The three new tests
   `test_non_none_field_still_checked_and_naming_the_entry_passes`, `test_every_missing_entry_is_reported_in_one_run`
   and `test_name_match_ignores_case_and_other_entry_is_still_reported` each repeat the same setup
   (`scope = "- \`dir/a.py\`: edit\n- \`s/x-state.sh\`: edit"`, then `self.lint(scope, inv=...)`). They differ
   only in the `Invariants` value and the expected missing entries, and their assertions follow the same pattern
   (exit code, which titles appear, which do not). - common.md Tests ("Cases that differ only in input and
   expected value are rows in one table"; setup shared by three or more tests goes in a helper). The Bar makes
   three or more added blocks like this blocking. - Direction: replace the three tests with one table test
   (a module-level list beside `GLOB_CASES`, e.g. `MISSING_CASES`), rows `(scope, inv, missing titles)`:
   - two-entry scope, `"none"` -> `{"Guarded dir", "State scripts"}`
   - two-entry scope, `"Everywhere"` -> both
   - two-entry scope, `"Guarded dir (reason)"` -> `{"State scripts"}`
   - two-entry scope, `"gUARDED DIR"` -> `{"State scripts"}`
   - two-entry scope, `"Guarded dir, State scripts"` -> `{}`
   - `"- \`dir/a.py\`: edit"`, `"gUARDED DIR"` -> `{}`

   In a `subTest` per row, assert: `returncode == (1 if missing else 0)`; `stdout.count(": invariants:") == len(missing)`;
   each missing title appears as `'<title>'`; each of the two titles not in `missing` is absent; and, when
   `missing` is non-empty, `":8: invariants"` appears. Keep the `` `s/x-state.sh` `` check on a row where
   State scripts is missing. Every mutation the implementer recorded still fails at least one row:
   only-`none` fails the Everywhere, reason, and case rows; a case-sensitive compare fails both case rows;
   `break` after the first fails the none and Everywhere rows (count 1, expected 2); line 1 fails the `:8:`
   check; dropping the name check fails the reason and case rows.
   `test_listed_entry_without_matching_scope_passes` can stay or become a row.

## Spec gaps

none

## Acceptance criteria

- Non-`none` field naming one entry while Scope matches a second: exit 1, `invariants` error names the missing
  entry; adding it gives exit 0. **pass**. `scripts/ticket-lint.py:359-368` now runs for any value; the test at
  :104 exits 0 at base (the check ran only for `none` there), so it fails if the check still runs only for `none`.
- Two matched entries, neither named (incl. `none`): both reported in one run. **pass**. The loop reports once per
  entry with no `break`. The test at :115 counts 2 for `none` and `Everywhere`; base gives 1 and 0.
- Case-insensitive naming: **pass**. `title.lower() not in value.lower()`; test :131 expects exit 0.
- (respec 1) Mixed: one entry named in another case, the other missing: only the other one is reported. **pass**. Test :125-129
  (count 1, `'State scripts'`).
- (respec 1) This ticket file lints with no `invariants` error. **pass**. I ran the changed script on the ticket
  against the state dir's INVARIANTS.md: exit 0, no output.
- Non-match cases still exit 0 (listed entry with no Scope match, entry with no `Paths:`, path only after
  `**Out of scope:**`, missing INVARIANTS.md), also under a non-`none` field. **pass**. The existing tests at
  :144-172 cover these with `none`. The code now runs the same path for every value, and `none` is a substring
  of no title, so a pass under `none` implies a pass under any value. Under a non-`none` value, only the
  no-match case is tested directly (:134). See note 1.
- Error line is the `Invariants` field's line: **pass**. It uses `fields["Invariants"][0]`; tests :100 and :111
  assert `:8:`.
- `templates/ticket.md` lints clean: **pass**. I ran it with `--invariants` set to the state INVARIANTS.md: exit 0.
  The template is still exempt (`not template`).
- Pre-existing tests keep their assertions; `commands.acceptance` and `commands.lint` pass: assertions **pass**
  (the diff adds lines only in tests; no line removed or changed). `commands.lint`: **pass** (I ran it: exit 0,
  shellcheck present). `commands.acceptance` across the suite: **unverified**. Review runs no acceptance tests,
  and the implementer ran only `test_ticket_lint*.py` (27 pass) and `bot/tests` (pass). acceptance-test does not
  run on a Chore, so the full suite first runs in CI.
- No INVARIANTS.md regressions: **pass** (below).

Chore check: the diff edits no pre-existing test assertion. The lint's behavior changes, but only agents read
its output (the ticket agent, spec-gate, and manage.md's re-lint steps), not the owner. The ticket was specced
and gated as a Chore. See note 2.

## Invariants touched

- Merging stays gated (`scripts/**`): holds. The lint is still read-only and adds no gh call.
- Rules agree across agents (`agents/**`): holds. `agents/ticket.md:231` matches the script header.
  `agents/ticket.md:80-81` ("adjacent" entries go in the field) and `agents/spec-gate.md:64` check 4 still agree
  with the narrower mechanical rule. `templates/ticket.md:25` makes no claim the change breaks. Other callers
  (`commands/manage.md:610,724,768`, `agents/spec-gate.md:38`) lint one ticket at a time and act on its errors.
  None runs over a tickets directory as a gate, so the 190 new errors on older tickets in this project
  (directory run) block nothing.
- Plugin paths stay portable: holds; the diff adds no paths.
- State upgrades are never skipped: holds. No template, REPO.md field, or state format change, so no migration.
- No owner answer is lost: holds. No bot code changed; `bot/tests/test_ticket_lint.py` passes unedited, per
  the implementer's run.

spec-checklist: Contracts (no Key surface touched), Scope (nothing out of scope; no open questions), Naming: all
hold. Engine-invariant items for `agents/**` and `scripts/**`: hold, as above.

## Linter

`commands.lint`: exit 0, no findings.

## Bot reconciliation

REPO.md has no `reviewBot` block; skipped.

## Conventions

- Script change edited in place, in the style of the neighbouring rule blocks (`On merge` at :369 and the docs
  block at :350-358): same `rep(path, line, rule, msg)` shape and message form.
- Header docstring sentence: replaced in place, in the same register as the `--spec` rule lines.
- Tests: Blocking finding 1. The other tests follow the file's existing `subTest` table style (`test_glob_semantics`
  :138, `test_non_matches_leave_none_passing` :144), which is the shape to follow.
- CHANGELOG: one Unreleased bullet. Re-read against the whole branch diff: every clause is true (any value;
  case-insensitive substring; each missing entry reported; older tickets not edited).

## Correctness

- `scripts/ticket-lint.py:359-368`: entries are checked in file order (a list, so the order is deterministic).
  `hit` is the first matching Scope path. A continued field line is appended to `value` (:304), so a multi-line
  `Invariants` field is matched in full. No inverted conditions or off-by-ones. An entry without `Paths:` is
  never in `entries` (`read_invariants`), so it is never required, as specified.
- Doc claims: the script header, the `agents/ticket.md:231` sentence, and the CHANGELOG bullet are each true
  against the code.
- REPO.md Review checklist: Every diff (no REPO.md field change, no migration needed, `${CLAUDE_PLUGIN_ROOT}`
  unaffected, rules consistent, CHANGELOG entry present) holds. Scripts: the usage header matches the behavior
  and the exit codes are unchanged; no git commands and no destructive steps. Engine prompts: the one sentence
  edit adds no new step.

## Non-blocking notes

1. Criterion 6's "under a non-`none` field too" is covered by one direct test (no glob match), plus the code
   argument above. If the table in finding 1 is written, rows for "only after `**Out of scope:**`" and "entry
   without Paths" under a non-`none` value would cover it directly. Optional.
2. Type: the change alters what the lint reports to the agents that call it. That is arguably behavior, which a
   Chore should not change. Spec-gate accepted the Chore type and the owner never sees the output, so I have not
   raised it as a finding.

## Coverage

Reviewed: `scripts/ticket-lint.py` (full header, `glob_regex`, `read_invariants`, `scope_paths`,
`find_invariants`, field parsing, the Invariants block), `tests/acceptance/test_ticket_lint_invariants.py` (whole
file), `agents/ticket.md` Lint section and :80-81, `agents/spec-gate.md` check 4, `templates/ticket.md`,
`CHANGELOG.md` Unreleased, every ticket-lint caller found by grep. Ran: `commands.lint`; the changed script on the
ENG-121 ticket, on `templates/ticket.md`, and on the project's tickets directory (to size the effect on older
tickets). Not run: acceptance tests (review role). UI inspection: not applicable (no browser UI;
`commands.preview` is empty). No REVIEW.md at the repo root.

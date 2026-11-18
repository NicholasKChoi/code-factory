# ENG-083 review 7

Verdict: **APPROVE**

Branch eng-083-ticket-lint-invariants-none, tip ce4812b, base origin/main. This is a full re-review after review 5 bounced tip 25e0e27. Chore, risk standard. The delta `25e0e27..ce4812b` touches only the test fixture and GLOB_CASES, plus the optional `blank_comments` reuse in `lint()`. I re-read the whole branch diff (`origin/main...HEAD`) against the ticket.

## Blocking findings

None.

## Rework 1 required fixes

- Fixture entry `## State scripts` / `Paths: s/*state*.sh`, with rows `s/foo-state.sh` True, `s/state.sh` True, `s/foo.sh` False, `s/sub/state.sh` False. Landed verbatim (`tests/acceptance/test_ticket_lint_invariants.py:23-25,70-71`). `scripts/*state*.sh` was removed from `Guarded dir`. No other fixture glob covers `s/...`: `**/run.sh` needs a `run.sh` basename.
- Mutation check re-run. I ran my own probe on a copy of the script in the scratch, using the test file's INVARIANTS, TICKET, and GLOB_CASES, with no test runner:
  - original: every row passes.
  - `*` -> `[^/]+`: fails `s/foo-state.sh` and `s/state.sh`.
  - `*` -> `.*`: fails `scripts/sub/x.sh` and `s/sub/state.sh`.
  - `?` -> `.`: fails `q//.py`.
  - no `re.escape`: fails `x/absh`.
- Optional: `lint()` now calls `blank_comments(open(path).read())` (`scripts/ticket-lint.py:121`). Behavior is the same as the removed inline regex.

## Spec gaps

None.

## Acceptance criteria

1. Pass. Exit 1 with `invariants` on line 8, naming the path and the title. Listing the entry exits 0 (`test_none_with_guarded_scope_path_errors_and_listing_passes`; code `scripts/ticket-lint.py:185-193`).
2. Pass. Every named case has a row now. My mutation probe above shows each glob rule is guarded by a row that can fail.
3. Pass. No-match, no-Paths entry, after-Out-of-scope, and space-token each have their own subTest. The unchanged-mention case fires (`test_unchanged_mention_before_out_of_scope_still_fires`).
4. Pass. The comment Example glob is ignored (`src/billing/refund.py` case).
5. Pass. The test covers explicit `--invariants`, state-dir inference, the skip when no file exists, and that the template lints clean.
6. Pass. `file:symbol` is matched on its file part.
7. Pass. The module docstring and `agents/ticket.md:209-212` describe the check. No other doc lists the lint's checks.
8. Pass. `bot/tests/test_ticket_lint.py` is unchanged; I ran it: 4 tests OK.
9. Pass (see Invariants).
10. Pass. The diff edits no ticket file.

Chore check: no pre-existing test assertion changed. The only owner-visible change is the lint error the ticket declares.

## Invariants touched

- Merging stays gated: holds. No gh call was added.
- Rules agree across agents: holds. The `agents/ticket.md` sentence matches `lint()`.
- Plugin paths stay portable: holds.
- State upgrades: not touched. No template field or state format changed.

## Doc claims

The implementer's report lists no new doc claims. The docstring, the `agents/ticket.md` sentence, and the CHANGELOG entry are unchanged since review 5, which checked each one against the code. They are still true at ce4812b.

## Linter

`commands.lint` passed (exit 0) with no output.

## Bot reconciliation

Skipped: REPO.md has no `reviewBot` block.

## Non-blocking notes (carried from review 5, still apply)

- `scripts/ticket-lint.py:104`: `split("**Out of scope:**")[0]` cuts Scope at the first mention of the marker anywhere, including an inline one. That gives a rare false negative.
- The `not template` guard has no test that can fail it, because the template's Invariants value is never exactly `none`. This is harmless.
- Linting the engine tickets dir now reports `invariants` errors on older tickets. This is accepted: the ticket rules out a retro-fix.

## UI inspection

Not run. There is no UI, and `commands.preview` is empty.

## Coverage

I reviewed `scripts/ticket-lint.py`, `tests/acceptance/test_ticket_lint_invariants.py`, `agents/ticket.md`, and `CHANGELOG.md`. The REPO.md Review checklist sections that apply are Every diff and Scripts, both checked in review 5, and the delta changes nothing they cover. Per instructions, I ran no acceptance tests. The mutation probe ran a copy of the script directly in the review scratch.

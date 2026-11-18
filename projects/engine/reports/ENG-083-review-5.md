# ENG-083 review 5

Verdict: **REQUEST CHANGES**

Branch eng-083-ticket-lint-invariants-none, tip 25e0e27, base origin/main (a5d6e8e). Full review, Chore, risk standard.

## Blocking findings

1. `tests/acceptance/test_ticket_lint_invariants.py:21,65-66` - test - The criterion 2 cases for `scripts/*state*.sh` cannot fail. That glob sits in the same entry as `scripts/*.sh`, and `scripts/*.sh` already matches `scripts/foo-state.sh` and `scripts/state.sh`. So rows 65-66 pass whatever `*state*` translates to. The criterion's own non-match `scripts/foo.sh` was swapped for `scripts/foo.py`, and `scripts/*.sh` makes the original case impossible to test in this fixture. Probe: I changed `glob_regex`'s `*` to `[^/]+` at `scripts/ticket-lint.py:73` (`"[^/]*" if c == "*"` -> `"[^/]+" if c == "*"`). Every GLOB_CASES row still passed. With an INVARIANTS.md holding only `Paths: scripts/*state*.sh`, the same mutant lets `scripts/state.sh` exit 0, where it should exit 1. So the break is real and the table misses it. The fix also leaves "`*` matches zero characters" untested. - why: criterion 2 names these cases, and a test that cannot fail does not verify them. - direction: put the `*state*` glob in its own entry under a directory no other glob in the fixture covers, for example `## State scripts` with `Paths: s/*state*.sh`. Add rows `s/foo-state.sh` True, `s/state.sh` True, `s/foo.sh` False, `s/sub/state.sh` False. Precondition: no other fixture glob matches any `s/...` path. Before the fix, the `[^/]+` mutant leaves `s/state.sh` exiting 1 in the table; after the fix it exits 0 under that mutant and the row fails. Drop or keep the `scripts/foo-state.sh`/`scripts/state.sh` rows, but stop citing them as `*state*` evidence.

## Spec gaps

None.

## Acceptance criteria

1. Pass. `Invariants: none` with a guarded Scope path exits 1. The message names the path and title on line 8. Listing the entry exits 0 (test lines 89-97, code `scripts/ticket-lint.py:186-194`).
2. **Fail (test).** `dir/**`, `scripts/*.sh`, `?`, and literal `.` are covered and the code is correct for them. The code is also correct for `scripts/*state*.sh`: I checked it directly and it matches `scripts/state.sh` with rc 1. But the test for that glob cannot fail (finding 1).
3. Pass. No-match, no-Paths entry, after-Out-of-scope, and space-token each have their own subTest. The space-token case is guarded by `**/run.sh`, so it fails if the space exclusion is removed. The unchanged-mention case is at test line 118.
4. Pass. The comment Example is blanked (`blank_comments`). The `src/billing/refund.py` case fails if the blanking is removed.
5. Pass. Explicit `--invariants` overrides the state dir, the state dir is found from the ticket path, and a missing file is skipped with exit 0. The template lints clean (test lines 127-140). I also checked the path logic: `<state>/projects/<slug>/tickets/<f>` takes four dirnames, which gives `<state>`.
6. Pass. The `:symbol` suffix is stripped (test line 122).
7. Pass. The module docstring and `agents/ticket.md:209-212` describe the check. The other mentions, `commands/manage.md:683,719` and `templates/ticket.md:83`, only tell the reader to run the script and do not list its checks.
8. Pass. `bot/tests/test_ticket_lint.py` is unchanged. I ran it: 4 tests, OK.
9. Pass (see Invariants).
10. Pass. The diff touches no ticket file.

Chore check: no pre-existing test assertion changed. The only owner-visible change is the new lint error, which the ticket declares.

## Invariants touched

- Merging stays gated (`scripts/**`, `agents/**`): holds. The diff adds no gh call.
- Rules agree across agents (`agents/**`): holds. `agents/ticket.md` is the only place that lists the lint's checks. Its new sentence matches `lint()`: the value must be exactly `none`, the path must be backticked and before `**Out of scope:**`, and it must match an entry's Paths globs.
- Plugin paths stay portable: holds (`${CLAUDE_PLUGIN_ROOT}` is unchanged).
- State upgrades: not touched. No template field or state format changed, so no migration is needed.

## Doc claims

- `agents/ticket.md` sentence: true against `scripts/ticket-lint.py:186-194` and `scope_paths`.
- Docstring: true. It says "the state dir above the ticket's projects/<slug>/tickets/", and the code takes four dirnames without checking that layout. That matches the ticket's "three directories above the tickets dir".
- CHANGELOG entry: true against the whole branch diff, including "Older tickets are not edited".

## Linter

`commands.lint`: exit 0. All of `bash -n` and `py_compile` passed. Shellcheck was either run or reported as skipped, and no output was printed.

## Bot reconciliation

REPO.md has no `reviewBot` block, so I skipped this section.

## Non-blocking notes

- `scripts/ticket-lint.py:77-78` vs `:122`: the new `blank_comments` helper duplicates the inline regex in `lint()` character for character. Have `lint()` call `blank_comments(raw)` so there is one copy (Code shape).
- `scripts/ticket-lint.py:104`: `split("**Out of scope:**")[0]` cuts at the first occurrence anywhere in Scope, including inside backticks or prose. A ticket whose Scope mentions the marker inline drops every path after that mention. ENG-083's own Scope is one example. This is a rare false negative and is not part of the contract. Anchoring on a line that starts with the marker would avoid it.
- Running the script over `projects/engine/tickets/` now reports `invariants` errors on many older tickets (for example ENG-007, ENG-016, ENG-025). The ticket accepts this: there is no retro-fix, and `--graph` directory mode skips done tickets. Matches include bare dir tokens such as `scripts/` and `bot/tests`, because `**` matches an empty remainder. This is consistent with the ticket's glob rule.
- The `not template` guard is not covered by any test. The template's Invariants value is never exactly `none`, as the implementer noted. This is harmless.

## UI inspection

Not run. The diff has no UI, and `commands.preview` is empty.

## Coverage

Reviewed: `scripts/ticket-lint.py` (whole diff plus `lint()` context), `tests/acceptance/test_ticket_lint_invariants.py`, `agents/ticket.md`, `CHANGELOG.md`, `tests/acceptance/fixture.py` (ScratchCase), `tests/acceptance/test_lock.py` (exemplar), and the ticket-lint references in `commands/` and `templates/`. REPO.md Review checklist: I applied Every diff and Scripts. The usage header matches the parsing, and the script has no git commands or destructive steps. Engine prompts: the `agents/ticket.md` step is still run by the ticket agent with an absolute ticket path, so state-dir inference works. Bot and Hook sections do not apply. Per instructions, I ran no acceptance tests. I judged the acceptance coverage by reading the tests, plus a standalone mutation probe of the script that I put in the scratch dir.

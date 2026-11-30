# ENG-203 review 7

Branch eng-203-lint-sibling-overlap-path-matching, tip b10fa1c5d58d3cc30bb743fdb6497c5cda9bb996, base origin/main (0c5015f; ENG-200 already in base). Full review (first review of this ticket). Scratch: worktrees/review-eng-203-lint-sibling-overlap-path-matching.

## Blocking findings

1. `scripts/ticket-lint.py:185` - contract - `scope_files` keeps a token only when `stem != ""`, and `name.rpartition(".")` gives an empty stem for any name with no dot. So every path with a directory and no extension is dropped: `deploy/Dockerfile`, `bin/run`, `cmd/server/main`, and also `a/.gitignore` (I checked this by loading the module and calling `scope_files` on those tokens: only `scripts/allow.sh` and `util.py` came back). The ticket's Scope says "A token is a file name when it contains a `/`", and drops only placeholder or glob tokens and empty file names (`.git`, `.md`). Why it matters: two open tickets that both edit `deploy/Dockerfile` get no warning. That is the false negative this rule exists to catch, and the plugin runs on any repo, where extensionless files with a directory are common. Direction: limit the empty-stem test to bare names, `if name and ("/" in tok or (stem and ext in FILE_EXTENSIONS)):`. A token with a `/` then counts whenever its last segment is non-empty (`commands/` is still dropped, `.git` and `.md` still dropped). Add a test on the existing helpers. Make `test_bare_real_file_name_still_warns` a table, `test_real_file_names_still_warn`, over the rows `README.md` and `deploy/Dockerfile`. For each row, `self.pair` the token in both Scopes and assert `len(out) == 1`. Precondition: both tickets are `ready` with no Depends on. The `deploy/Dockerfile` row gives 0 warnings at this tip and 1 after the fix. It fails when line 185 goes back to `... and stem != ""`.

2. `scripts/ticket-lint.py:45-51` - contract (text) - the header says "only file names count: a token with a `/`, or a bare name ending in a known file extension". The code drops `deploy/Dockerfile` (a token with a `/`, finding 1) and the bare `.md` (a bare name ending in a known extension). Line 51 also runs to 168 columns against the header's roughly 110-column wrap (base line 48 is the longest at 122). Why it matters: the ticket's criterion 8 requires this paragraph to match the matching, and a writer reads it to learn what pairs. Direction: after the finding 1 code fix, replace lines 45-51 with this exact text:
   ```
     sibling-overlap  warning: the ticket's Scope paths (before `**Out of scope:**`; only file names count:
                    a token with a `/` and a non-empty last segment, or a bare name with a non-empty stem
                    ending in a known file extension, and none with `<`, `>`, `*`, or `$`) share a file with
                    another ticket file in the same directory whose id has a graph row with a status outside
                    integrated, superseded, and discarded, and neither ticket's Depends on reaches the other,
                    directly or through other tickets' Depends on fields. One file named with and without its
                    directory (`allow.sh`, `scripts/allow.sh`, `./allow.sh`) counts once; two different
                    directories do not match. Each pair is reported once per shared file per run.
   ```
   Facts kept: before `**Out of scope:**`; the `<`, `>`, `*`, `$` exclusion; same directory; the integrated, superseded, and discarded statuses; Depends on reached directly or through others; the `allow.sh` / `scripts/allow.sh` / `./allow.sh` example counting once; different directories not matching; once per pair per shared file per run. Fact changed (the defect): what counts as a file name.

3. `tests/acceptance/test_ticket_lint_siblings.py:150` - test - stale mutation record. `mutation-items.sh` lists the assertion at line 150 (`self.assertEqual(self.lint(one)[1], [])` in `test_placeholder_glob_and_dot_only_tokens_do_not_count`), but no row of the implementer-6 Mutation checks cites it. The four placeholder rows (`docs/<id>.md`, `src/*.py`, `.git`, `.md`) all cite line 148 as the failing line, and line 148 is `with self.subTest(token):`, not an assertion, so no break fails there. Why it matters: the record does not show that each row fails on its own assertion. Direction: re-run the four row breaks and record each with its failing line, `test_ticket_lint_siblings.py:150`. Finding 1's code change alters the hash in any case, so re-run the whole record at the new tip.

## Acceptance criteria

1. Code-name tokens produce no warning; a real file path produces one; a regression test fails at the base: **pass**. Lines 114-121 cover the `sys.path` and `0.3` rows plus a control with `src/util.py`. The implementer's base run fails at 118 (subtests) and 121.
2. `allow.sh` vs `scripts/allow.sh` gives exactly one warning in both directions, naming the pair and the file: **pass**. Lines 123-131 lint each ticket separately and assert the count, `` `scripts/allow.sh` ``, T-001, and T-002. At the base it warns nothing.
3. (respec 1) `util.py` / `./util.py` count as one file and `a/util.py` / `b/util.py` do not pair; a mutation compares by final segment alone: **pass**. Lines 133-139; the final-segment break fails at 139.
4. A bare `README.md` still warns: **pass** (line 144).
5. Placeholder, glob, and dot-only tokens do not pair: **pass** on behavior (rows `docs/<id>.md`, `src/*.py`, `.git`, `.md`). The record for this criterion has a defect (finding 3).
6. Two forms plus another file give one warning per distinct file: **pass** (line 156 counts 2 over a run that lints both tickets).
7. The `--spec`, `criticalPaths`, and invariants checks see the same tokens: **pass**. `scope_paths` is unchanged at lines 136-151, only `sibling_overlap` calls the new `scope_files`, and no pre-existing test was edited (the diff only appends to the test file).
8. The header paragraph matches the new matching: **fail** (finding 2).
9. No INVARIANTS.md regressions: **pass** (below).

Ticket Type is Bug. The regression record runs the new tests against the base `scripts/ticket-lint.py` and they fail on the bug assertions. The fix lands at the cause the Context names (`sibling_overlap` comparing raw `scope_paths` strings).

## Invariants touched

- Merging stays gated (`scripts/**`): **holds**. The diff adds no gh call.
- Rules agree across agents: the diff touches no engine prompt. `agents/ticket.md:25` and `pipelines/standalone.md:54` / `pipelines/docs.md:50` say only that the lint warns on a shared file, which still agrees.

## Mutation record

`mutation-items.sh <scratch> origin/main` gives `at b10fa1c5d58d3cc30bb743fdb6497c5cda9bb996 f7c57253aaadca20`, the same hash as implementer-6. No acceptance-test report exists for this ticket. I checked the rows line by line. Every item has a row on its own failing line except the line 150 assertion (finding 3).

## Linter

`commands.lint` passes (exit 0). shellcheck was not found locally and the lint command skipped it with its note; this diff changes no shell file.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff has no browser UI.

## Non-blocking notes

- `shared_files` (line 197): when one Scope names both `README.md` and `docs/README.md` and the other names a bare `README.md`, the result is only `docs/README.md`, and the exact `README.md` match is folded into it. A bare name is ambiguous, so the ticket's "prefer the form with the directory" allows this. Still, the root file match is lost from the output.
- After finding 1, tokens like `origin/main` (39 uses across the engine tickets) count as files again under the ticket's rule. The current code drops them, which reduces noise. If the owner wants git refs or other slash tokens with no extension excluded, that needs a respec or a follow-up ticket, not this one.
- `pair()` returns `two`, and most callers do not use it (`one, two = ...` with `two` unused). This is harmless.

## Coverage

Reviewed `scripts/ticket-lint.py` (the diff, plus `scope_paths`, `depends_on`, `reaches`, and `sibling_overlap` in context) and `tests/acceptance/test_ticket_lint_siblings.py` (the whole file). I read the ticket, implementer-6, REPO.md, LESSONS.md, CONTEXT.md, INVARIANTS.md, and spec-checklist.md. The style sources were already loaded (CLAUDE.md, references/common.md). `commands/upgrade.md` does not apply: no migration and no state format change. The REPO.md Review checklist sections are Every diff and Scripts. The diff changes no REPO.md field or state format, has no destructive step, and has no new git command. Milestone is `none`, so there is no design doc. I ran no tests or mutations. The behavior probe in finding 1 called `scope_files` directly from a scratch script.

## Required fixes

- [ ] scripts/ticket-lint.py:185 - Change the condition to `if name and ("/" in tok or (stem and ext in FILE_EXTENSIONS)):` so a token with a `/` and a non-empty last segment (`deploy/Dockerfile`) counts as a file. Make `test_bare_real_file_name_still_warns` a table `test_real_file_names_still_warn` with the rows `README.md` and `deploy/Dockerfile`; each row pairs the token in both Scopes and asserts `len(out) == 1`. The `deploy/Dockerfile` row gives 0 at this tip and 1 after the fix, and it fails when the condition goes back to `... and stem != ""`.
- [ ] scripts/ticket-lint.py:45-51 - (text) Replace the `sibling-overlap` paragraph with exactly:
  ```
    sibling-overlap  warning: the ticket's Scope paths (before `**Out of scope:**`; only file names count:
                   a token with a `/` and a non-empty last segment, or a bare name with a non-empty stem
                   ending in a known file extension, and none with `<`, `>`, `*`, or `$`) share a file with
                   another ticket file in the same directory whose id has a graph row with a status outside
                   integrated, superseded, and discarded, and neither ticket's Depends on reaches the other,
                   directly or through other tickets' Depends on fields. One file named with and without its
                   directory (`allow.sh`, `scripts/allow.sh`, `./allow.sh`) counts once; two different
                   directories do not match. Each pair is reported once per shared file per run.
  ```
- [ ] tests/acceptance/test_ticket_lint_siblings.py:150 - Re-run the mutation record at the new tip and record the four placeholder, glob, and dot-only row breaks with their failing line, `test_ticket_lint_siblings.py:150` (the assertion), not 148 (the `subTest` line).

## Verdict
verdict: REQUEST_CHANGES
tip: b10fa1c5d58d3cc30bb743fdb6497c5cda9bb996
text-only: no

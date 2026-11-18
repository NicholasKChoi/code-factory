# ENG-088 review (report 11)

Verdict: **APPROVE**

- Branch `eng-088-simplify-must-run-skill`, tip `9fa15660c40dbed0916de20b7df3584a70369f82`, base `origin/main` (`aa5e663`). Full review (first review of this branch), Type Chore, risk high.
- Scratch: `worktrees/review-eng-088-simplify-must-run-skill` (removed after this report).

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

1. test_simplify_proof.py cases. **Pass.** Each listed case is there:
   - The range test uses `main:skip, a:trim(proof), b:trim(missing), other:skip, c:trim(proof)` and expects `rerun b, rebase other, rebase c`. It fails if the range starts at the bottom (`main`) or at the first trimmed member (`a`).
   - SHA on another branch: `other`'s tip against `a`. It fails under `cat-file -e` (mutation recorded).
   - The tip and below-tip SHAs pass; a malformed SHA and an unknown 40-hex SHA count as missing (table).
   - Relaunch with a missing line gives stop.
   - All `skip` gives pass and prints no range.
   - Each of the 3 kinds passes alone (subtests). A report whose only lines are for other branches gives missing.
   - The 4 header codes are distinct, and the real exits are checked against them in the other tests. An unreadable report gives exit 2.
   - The implementer recorded a mutation for each case, and each one fails. Every test can fail.
2. Scenario record. **Pass.** The report quotes the base prose at `aa5e663` and the changed prose, and shows the script output: first run `missing B, missing C, rerun B, rerun C, verdict relaunch` (exit 3); relaunch run `missing B, verdict stop` (exit 4). A is outside the range. C is rebased onto B's new tip by the brief's bottom-up order.
3. The brief requires the Skill tool, forbids a hand review, and gives the proof line form. **Pass** (manage.md:1108-1109, 1139-1143).
4. Step 2 calls the script after each run and gives the action for each verdict and for the error exit. A test fails if the call is dropped. **Pass** (manage.md:1144-1155; REQUIRED rows).
5. test_allow_coverage passes with the new call. **Pass per the implementer's record** (11 tests OK). The rule `Bash(bash $scripts/simplify-proof.sh *)` (allow.sh:54) covers both call lines. I did not run it myself (acceptance tests are acceptance-test's to run).
6. Plain `allow.sh` adds the rule, and the doc-list test reads each part separately. **Pass.** `SimplifyProofAllowTest` has one subtest per part, plus the exact cost sentence. Mutations for the upgrade.md parts are recorded.
7. Two call lines and four exit lines are pinned verbatim. **Pass** (9 REQUIRED rows, whitespace-normalised). The recorded mutations include the stop line, the relaunch-call marker, and the first-run call.
8. The usage header's exit codes equal the codes manage.md cites. **Pass** (`test_proof_check_exit_lines_cite_the_script_header_codes`). Mutations on both sides are recorded.
9. Tips are recorded after each run, including on the stop path. **Pass** (manage.md:1144-1146, "on every path below", and repeated in the relaunch and stop lines).
10. Other doc statements agree. **Pass.** I checked each: the Gate order row (manage.md:583), "Record the new tips" (1136), Recorded PR head (1231), the drift note (1180), docs/guide.md:106 and 164, README.md:49, and the common.md table row. Each still holds.
11. Lint, acceptance, and step 2 mechanics:
    - `commands.lint` passes. I ran it; shellcheck 0.9.0 is present, so it really ran.
    - `commands.acceptance` is **unverified**: I did not run the full suite (acceptance-test's job). The implementer ran 5 modules, 50 tests OK.
    - The fork-point, rebase, abort, failed-fetch, and skipped-trim text is unchanged (diff 1110-1135 untouched).
12. No invariant regressions, and the script makes no `gh` call and no push. **Pass.** The script's only subprocess is `git merge-base --is-ancestor`.

## Invariants touched

- **Rules agree across agents: holds.**
  - The always-allowed set names the script in all of: the allow.sh header, the allow.sh rules array, the init.md "base, always" item, and the upgrade.md look-up list, no-flag list, and cost sentence.
  - The exit mapping lives in the script header and in manage.md, and a test keeps the two equal.
  - The missing-report rule (manage.md:1464) runs before the proof check. A still-missing report reaches the script as unreadable, gives exit 2, and becomes a stop. These agree.
- **Merging stays gated: holds.** The script runs no `gh`, push, or PR action.
- **Plugin paths stay portable: holds.** Both calls use `bash "${CLAUDE_PLUGIN_ROOT}/scripts/simplify-proof.sh"`.
- **State upgrades are never skipped: not applicable.** The diff changes no REPO.md field, state file, or layout. An allow rule is a settings entry, and upgrade.md's permissions check surfaces it.

## Chore check

- No pre-existing assertion changed. test_manage_next_calls.py only adds REQUIRED rows and one new test, which the ticket Scope asks for.
- The one visible behavior change (a batch gate stops when proof is missing) is the change the ticket's Context declares.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Correctness

- I traced the script's decision:
  - `merge-base --is-ancestor <sha> <branch>` has its arguments in the correct order.
  - `missing` is computed only over trimmed members.
  - The range is `missing[0]..end`, and the relaunch run exits with stop before any range is printed.
  - The four exit codes 0/3/4/2 match the header.
  - The bash wrapper's `$# % 3` check and the python checks for marks, duplicate branches, and checkout dirs all exit 2.
  - A git timeout or a python exception exits 1, which the manage.md error line covers as "any other non-zero exit".
- I probed the script against a throwaway repo:
  - These pass: a full SHA, a short SHA, and the whole line wrapped in backticks.
  - A base commit that predates the run also passes (the ticket accepts this limit).
  - These count as missing and give a relaunch: a backticked branch, a SHA in backticks, a SHA with a trailing period, a numbered-list line, a `**simplify-proof:**` label, and `--all` as the SHA (rejected by the hex guard, so no option injection).
- None of these is unsafe. A formatting slip costs one relaunch and, at worst, a stop under Needs you.

## Non-blocking notes

- manage.md:1144-1155 and 1102-1130. The order of a first-run rebase failure and the proof check is not stated.
  - When simplify reports a failed `rebase --onto` on the first run, the existing text stops the batch, while the Proof check says to run the script, which would print `relaunch` for the members above.
  - Stop is the reading that wins, since it is terminal, and the ticket specified only the relaunch-run case. A clause such as "a stopped batch runs no proof check" would remove the doubt.
- manage.md:1109, 1149-1154: lines run to about 170 columns. The REQUIRED rows normalise whitespace, so these lines could be wrapped like the rest of the step. Nearby base lines (1111) are already long, so this is not a convention finding.
- tests/acceptance/test_simplify_proof.py:11-17 and tests/acceptance/test_manage_next_calls.py:108-112 parse the script header's `Exits:` line with the same code. One could import the other's helper, or the helper could move to `fixture.py`.
- The proof regex is strict about backticks: a SHA wrapped in backticks counts as missing, while a whole line in backticks passes. The brief shows the bare form, so this only costs a relaunch.
- Header `Exits:` line: "2 error (usage, an unreadable report, or a checkout that is not a directory)". A bad mark or a duplicate branch also exits 2, which "usage" covers.

## Coverage

- Files reviewed: `scripts/simplify-proof.sh`, `scripts/allow.sh`, `commands/manage.md` (the whole step 2, steps 3-4 context, and lines 583, 1180, 1231, 1464), `commands/init.md`, `commands/upgrade.md`, `CHANGELOG.md`, `tests/acceptance/test_simplify_proof.py`, `tests/acceptance/test_manage_next_calls.py`.
- Compared against the exemplar `scripts/discovery.sh`.
- Grepped `agents/`, `commands/`, `pipelines/`, `references/`, `README.md`, and `docs/guide.md` for simplify and the always-allowed script lists.
- REPO.md Review checklist: Every diff, Engine prompts, and Scripts were applied. No REPO.md field change, so no reader sweep or migration was needed. The CHANGELOG entry matches the whole branch diff.
- Not run: acceptance tests (by role), and UI inspection (no browser UI; `commands.preview` is empty). LSP was not available.

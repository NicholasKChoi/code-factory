# ENG-108 implementer report 7

- Ticket: ENG-108 (Bug, high risk)
- Branch: eng-108-checks-evidence-always-waits, base origin/main (5a7c99bb407d0063d8dbb1461cb86fd0b83c914c)
- Tip: 4c9ddd0fcb5a44cb5d8b5b6efad85d412033a368
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-108-checks-evidence-always-waits (newly created, so the own-commit check was skipped)

## Files touched

- scripts/checks-evidence.sh: removed the `babysit` argument, its validation, the exit-3 branch, and the header lines for both. Takes 4 or 5 arguments now.
- scripts/merge.sh: removed `no-green` from `CLASSES` and from the header class list.
- commands/manage.md: open-PR pass step 3 call line and prose, removed the `babysit` false paragraph, removed the `no-green` decline class, reworded the Mode `babysit <PR>` intro.
- commands/init.md: reworded the `babysit` question and added the requireChecks note.
- templates/REPO.md: reworded the `babysit` comment.
- docs/guide.md: babysitter row note.
- tests/acceptance/test_checks_evidence.py: new argument list, decision table without the babysit column, usage rows for the old shapes, header test.
- tests/acceptance/test_merge.py: `test_unknown_class_is_a_usage_error` is now a table (`flaky`, `no-green`) that checks exit 2, `unknown class: <cls>` on stderr, and empty stdout.
- CHANGELOG.md: Unreleased entry.

## Tests

Single-file command, run from tests/acceptance: `timeout 300 python3 -m unittest test_checks_evidence test_merge`. Result: 21 tests, OK.
`commands.unit` (`python3 -m unittest discover -s bot/tests`): 107 tests, OK, 37 skipped (discord.py is not installed locally).

What the tests check:
- With no logged GREEN at the current head, the script runs `ci-wait.sh` (`pr checks` is called) and exits with its code: 0, 8 passed through, or 1.
- A GREEN qualifies without `pr checks` only when it names this PR, sits exactly at the current head, and the current head equals the recorded head. A GREEN for a stale recorded head, another SHA, another PR (13 or 123), a prefix or extension of the head, or with no recorded head falls through to the wait. Those rows are paired with failing checks, so a looser GREEN check would turn exit 1 into 0.
- The output is one line. Its `qualified at <head>` pin equals the current head, and a declined line never matches the pin.
- Pending at the bound: exit 124, `pr checks` was called, and the call ends in under 15 s. That last check also fails if a child process outlives the call, because it keeps the captured pipe open.
- These calls exit 2 with `usage:` and make no gh call: the old shape (5 arguments ending in true or false, or 6 arguments), 3 arguments, a non-numeric pr, a zero bound.
- The header lists the arguments, exits 0, 1, 2, and 124, and the `#<pr> babysit: GREEN at <current head>` line. It does not contain `<true|false>` or `Exit 3:`.
- `merge.sh decline ... no-green` (and `flaky`) exits 2, prints `unknown class: <cls>` on stderr, and prints nothing on stdout.

## Pre-existing tests edited

- test_checks_evidence.py:`evidence` helper, `test_decisions`, `test_7_*`, `test_8_*`, `test_usage_errors_exit_2_without_calling_gh`, `test_header_lists_arguments_and_exit_codes`. They moved to the new argument list. Rows that expected exit 3 now expect the wait's result. Usage rows were swapped for the old-shape rows. The header test now requires the GREEN line and checks that `<true|false>` and `Exit 3:` are absent. The ticket's Scope (tests/acceptance bullet) allowed this. The assertions on other behavior are unchanged: the pin, one line, `pr view` called, 124 pending, and test_8 failing closed.
- test_merge.py:`test_unknown_class_is_a_usage_error`. It became a table with a `no-green` row, plus stderr and stdout assertions. The ticket's acceptance criterion for `merge.sh decline` (respec 2) allowed this.

## Doc claims

- checks-evidence.sh header: "Otherwise ci-wait.sh runs under the bound." True because the `timeout "$bound" bash .../ci-wait.sh` line is now reached on every path that does not exit earlier.
- manage.md step 3: "accepts a logged babysit GREEN only at that head when it equals the recorded head, and otherwise runs `ci-wait.sh` under the bound, whatever `babysit` is". True per the `[[ $head == "$recorded" ]]` block and the fact that the script no longer has a babysit input.
- manage.md babysit intro: "the factory starts no babysitting on its own after a push" when babysit is false. Per manage.md, the drive (line ~952) and Batch gate (~1264, ~1272) start babysitting only "if `babysit` is true". "Auto-merge's checks step still waits on CI (open-PR pass step 3, with `requireChecks` true)" is true per step 3 and the script.
- templates/REPO.md: "false turns off the babysitter and the post-push watch; Auto-merge's checks step still waits on CI". This is the On merge wording.
- init.md: "With `autoMerge.requireChecks` true, Auto-merge's checks step still waits on CI whatever `babysit` is."
- docs/guide.md: "Auto-merge with `requireChecks` still waits on CI".
- CHANGELOG entry: matches the whole branch diff (re-read against `git diff --stat origin/main`).

## Bug regression at base

- Base SHA: 5a7c99bb407d0063d8dbb1461cb86fd0b83c914c, scratch checkout `regress-ENG-108` (since removed).
- checks-evidence: I copied the new test_checks_evidence.py and set the helper to pass `"false"` as the fifth argument, which is the equivalent run at the base. Command: `python3 -m unittest test_checks_evidence.ChecksEvidenceDecisionTest.test_decisions`. Rows 1, 3, 4, both 5s, both 6s, and nothing-recorded fail at `self.assertEqual(done.returncode, code, ...)`, for example `AssertionError: 3 != 0 : #12: not qualified at aaaa... (no logged babysit GREEN at this head; babysit is false)` for "6 no logged GREEN, checks pass".
- merge.sh: I copied the new test_merge.py. Command: `python3 -m unittest test_merge.MergeDeclineTest.test_unknown_class_is_a_usage_error`. The [no-green] row fails with `AssertionError: 0 != 2` at `self.assertEqual(done.returncode, 2)`.

## Mutation checks

I applied each break to the script in the checkout, ran the named test, and restored the original from memory. After the restore, `git diff` showed only the intended changes.

- M1 `if [[ $head == "$recorded" ]]` replaced with `if true` (checks-evidence.sh:38): row [GREEN at current head but nothing recorded] failed the returncode assert (0 != 1).
- M2 GREEN judged at the recorded head: row [1 stale recorded head] failed the returncode assert.
- M3 drop `#$pr ` from the GREEN pattern: row [4 PR 13 and 123] failed the returncode assert.
- M4 match a 39-character prefix of the head: row [5 prefix] failed the returncode assert.
- M5 drop the `([^0-9a-f]|$)` boundary: row [5 extension] failed the returncode assert.
- M6 any 40-hex SHA: row [3 another SHA] failed the returncode assert.
- M7 GREEN branch made a no-op (`:`): row [2 GREEN equal] failed the returncode assert (1 != 0).
- M8 re-add an exit-3 branch before the wait (the base behavior): rows [6 checks pass] (3 != 0), [6 own code] (3 != 8), and all fall-through rows failed the returncode assert.
- M9 collapse the ci-wait exit to 0 or 1: row [6 own code] failed (1 != 8).
- A1 GREEN path also calls `gh pr checks`: row [2] failed the `"pr checks" in calls == checked` assert.
- A2 head taken from `$recorded` instead of `gh pr view`: rows failed the `assertIn("pr view")` assert (row 1 failed the returncode assert first).
- A3 extra stdout line on pass: row [6 pass] failed the one-line assert.
- A4 declined line prints `$recorded`: rows [1] and [nothing recorded] failed `assertIn(head, stdout)`.
- A5 pin printed as `x$head`: row [6 pass] failed assert_pin's group equality.
- A6 declined line made to match the pin: the declined rows failed assert_pin's `assertIsNone`.
- M10 `timeout "$bound"` removed: test_7 failed the returncode assert (0 != 124).
- M11 `timeout --foreground` (a child outlives the call): test_7 failed `assertLess(elapsed, 15)` (30.01).
- B1 "pending" wording dropped: test_7 failed `assertIn("pending")`.
- B2 ci-wait replaced by `sleep` under the timeout: test_7 failed `assertIn("pr checks")`.
- B3 the 124 line matches the pin: test_7 failed assert_pin's `assertIsNone`.
- C1 a failed `gh pr view` is ignored: test_8 [view fails] failed `assertNotEqual(returncode, 0)`.
- C2 empty-head check removed: test_8 [empty head] failed `assertNotEqual`.
- C3 no-head path calls `gh pr checks`: test_8 [empty head] failed the `gh_calls == ["pr view"]` assert.
- M12 old 5-argument and 6-argument shapes accepted: usage rows [old shape true], [false], and [with a bound] failed the returncode assert.
- M13 3 arguments accepted: row [missing project dir] failed the returncode assert.
- M14 pr not validated: row [non-numeric pr] failed the returncode assert.
- M15 bound not validated: row [zero bound] failed (0 != 2); the old-shape rows also failed (125).
- U1 `usage:` dropped from the message: every usage row failed `assertIn("usage:")`.
- U2 `usage()` calls gh: every usage row failed the `gh_calls == []` assert.
- M16 header re-adds `<true|false>` and `Exit 3:`: the header test failed `assertNotIn`.
- M17 header drops the GREEN line: the header test failed `assertIn`.
- H1 header drops `<project-dir>`: the header test failed `assertIn`.
- M18 merge.sh `CLASSES` regains `no-green`: [no-green] row failed (0 != 2).
- M19 `unknown class` message dropped: both rows failed the stderr assert.
- M20 a line printed to stdout before usage: both rows failed the `stdout == ""` assert.

## Codegen, build, lint

- codegen and build: not set in REPO.md.
- lint (`commands.lint`, shellcheck present): passed with no issues.

## Invariants

- Merging stays gated: upheld. No new gh ready or merge call was added. The script still only reads, and merging still goes through `merge.sh run` under Auto-merge.
- Rules agree across agents: upheld. A grep of commands/, agents/, pipelines/, references/, docs/, templates/, README.md, and scripts/ finds no `no-green`, no `<babysit>` argument, and no "babysit false watches no CI" claim. merge.sh `CLASSES` matches manage.md's decline list.
- State upgrades: not triggered. No REPO.md field, state format, or layout changed.

## Unverified assumptions added

None. Faked behavior: `gh pr view` and `gh pr checks` come from the existing stub. `ci-wait.sh` passing through the `gh pr checks` exit code is repo code, not an assumption.

## Out-of-scope findings

None.

## Status

needs_review

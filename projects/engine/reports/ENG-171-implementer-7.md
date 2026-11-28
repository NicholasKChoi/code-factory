# ENG-171 implementer report 7

- Ticket: ENG-171 (Bug, high risk), first implementation pass, resuming uncommitted partial work from an interrupted implementer
- Branch: `eng-171-merge-pass-retries-open-prs`
- Tip: `28a648591c811f61d7c5add495cdcf3c414196d7` (one commit on `origin/main` 0793c9f)
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-171-merge-pass-retries-open-prs`
- Status: **needs_review**

## Setup

- `checkout.sh task` reused the checkout at 757f877. It printed a warning about the uncommitted partial work and exited 0. The checkout had no `origin/<branch>` ref, so the own-commit check was skipped (common.md, Skips).
- I checked the partial work against the ticket and kept it. Changes I made:
  - tidied a triple blank line in next.sh;
  - narrowed the CHANGELOG wording;
  - made the test edits below so every mutation item has its own break;
  - deleted the leftover `.scratch/` folder in the checkout (the earlier implementer's `edit_manage.py`).
- **The base moved while I worked.** `origin/main` gained 4 commits, among them 285e2d2 "Remove CHANGELOG.md and its union merge rule", which deletes `CHANGELOG.md` and the CLAUDE.md rule requiring an entry. `git merge-tree` showed one conflict only, CHANGELOG.md (modify/delete); `commands/manage.md` merged cleanly. So I dropped the CHANGELOG change from the commit and rebased onto `origin/main` 0793c9f. **The Scope item "`CHANGELOG.md` `## Unreleased` entry" no longer applies and is not done**: the file no longer exists on the base.
- After the rebase I ran lint, unit, and the changed spec files again on the new tip; all pass.

## Files touched

- `scripts/declines.py` (new): reads decline lines (latest decline, class, carried head) and holds the repeat rule (`prints`) and the fire rule (`fires`). Its header states its contract.
- `scripts/merge.sh`: `decline` takes an optional `[head]`, which must be 7 to 40 lowercase hex digits or the call exits 2. It drops a detail that ends in a head and prints an `issue:` line for it. The repeat rule now comes from declines.py, and the header is updated.
- `scripts/next.sh`:
  - new `merge` pick with the candidate filter, the recorded-head reader, and the `maxMergeRisk` reader;
  - a `then:` line;
  - `rest()` applies the rule ahead of lean's movers `run`, lean's `drained`, the blocked milestone's pick, `wait`, and `continue`;
  - header updated.
- `commands/manage.md`:
  - new Mode `merge` (log and close, steps 1 to 4, Accepted cost) and a `merge` row in the drive pick table;
  - every statement the Scope lists is updated.
- `docs/guide.md`: the drive-loop paragraph and the lean drained list.
- `pipelines/retro.md`: the Intake paragraph.
- `tests/acceptance/test_next.py`: the `MergePickTest` class, plus a `scanners_off` helper taken out of `NextTest.setUp` (same behaviour).
- `tests/acceptance/test_merge.py`: the `MergeDeclineHeadTest` class.
- `tests/acceptance/test_drive_loop.py`: the `MergePickTest` case.

## Tests

**Lint** (`commands.lint`: `bash -n`, `py_compile`, `shellcheck -S warning`; shellcheck is installed): passes with zero issues.

**Unit** (`python3 -m unittest discover -s bot/tests`): 113 run, OK, 36 skipped (discord.py is not installed locally).

**Spec files I added to or edited**, plus the ones the criteria name. Command, run from `tests/acceptance`:
```
timeout 600 python3 -m unittest test_next test_merge test_drive_loop test_allow_coverage test_rebase
```
Result: 155 run, OK, on the rebased tip. `commands.acceptanceSetup` is empty. `test_rebase` `ForkTest` and `test_allow_coverage` pass unchanged. I did not run the whole `commands.acceptance` suite (that run belongs to acceptance-test).

**Invariants the new tests encode:**
- **Fires:** `checks-pending`, `merge-failed`, and `stack` fire. `risk`, `gate`, and `stale-body` fire only with a carried head that is not the same commit as the recorded head (prefix rule).
- **Does not fire:** no decline, an unreadable class, `checks-failed`, `no-head`, a final class with no carried head, a final class with no valid recorded head.
- **Candidates:** a `milestone=none` row, `in_review` or `awaiting_merge`, with a positive-integer `pr` cell.
- **`maxMergeRisk` reader:** reads only the frontmatter `autoMerge:` block at column 0, strips quotes and comments, exits 1 on an unknown value, and is read only when a candidate fires.
- **Ordering:** the rule comes after the tagged item, the gate row, the due scanner, and the live milestone.
- **`then:`** equals the pick the same state gives with the rule off.
- **Lean** prints `then: drained`, never `pick: drained`, while a candidate fires.
- **`merge.sh decline`:** the head goes at the end of the line; a detail ending in a head is dropped and its `issue:` line prints even when the decline line is suppressed. Repeat rule: non-final classes ignore the head; final classes compare it.
- **Convergence:** a final-class retry at a new head logs a line, and the PR stops firing.
- **Shared parsing:** merge.sh and next.sh agree on the same fixtures, including the `head moved from <a> to <b>` detail.
- **Drive loop:** an unforced `merge` pass that changes nothing ends the loop with exit 0 and no skipped line.

## Pre-existing tests edited

`tests/acceptance/test_next.py:NextTest.setUp`: the scanner-off code moved, unchanged, into a module helper `scanners_off` so `MergePickTest` can reuse it. No assertion changed. This is a refactor for reuse; the ticket's rule is that every existing test keeps its expected values.

## Test changes made in this pass (to pass the mutation rule)

- `test_merge.py` dropped-detail test:
  - deleted the `hexes` assertion, which only ever failed after `got[0] == want[0]` had already failed;
  - merged the two suppressed-path assertions into one anchored `assertRegex` over the whole output, so one break fails it on its own.
- `test_merge.py` repeat-rule table: deleted the non-final "same head, no head given" row. No realistic break fails it.
- `test_next.py` reader table: rewrote the "key under another block" and "past the frontmatter" rows to remove or rename the template's own key. Before that, the reader returned at the template's `""` value first, so the rows could not fail.
- `test_drive_loop.py`: moved the "no skipped line" assertion first. Any break that writes a skipped line also changes the exit code and the pass count.

## Doc claims (new or changed sentences, checked against the code)

- next.sh header:
  - "`merge` (forced: no; plain and lean) comes after the standalone (plain) or low-risk (lean) `run` picks and before every later pick ... which it names on `then:`." True by `next.sh:rest()`, the only exit after the step 5 picks.
  - "Only when one fires is REPO.md read" is true by `if retry and not max_merge_risk()`.
  - "(none when `openPRs` or the entry is not an object, or `headSha` is not a string of 7 to 40 lowercase hex digits)" is true by `next.sh:recorded_head`.
  - The exit 1 text (unknown value while a candidate fires; stderr names it, stdout empty) is true by `max_merge_risk`'s `sys.exit(1)`, which runs before any `out()`.
- merge.sh header:
  - Usage, the repeat-rule text, and "`[head]` ... 7 to 40 lowercase hex digits; empty or absent: none" are true by the case-arm validation and `declines.prints`.
  - "A detail that ends in ` head <hex>` (or is `head <hex>`) ... dropped ... prints one more line `issue: #<pr> decline detail dropped: ...`, printed whether or not the decline line printed." True by `dropped = ... carried_head(" " + detail)` and the unconditional `if dropped: print("issue: ...")`.
- declines.py header: each function's contract matches its body (`latest`, `carried_head`, `prints`, `fires`, `same_commit`).
- manage.md, docs/guide.md, retro.md: prose. The script-backed statements in them (classes that fire, the order after the standalone rules, the `then:` line, lean never printing `drained` while a candidate fires, the head argument and dropped detail, the final-class head comparison) match the code above.

## Bug regression at base

- Base: `origin/main` 0793c9f, scratch `regress-ENG-171`.
- Command, from `tests/acceptance`:
  ```
  timeout 590 python3 -m unittest test_next.MergePickTest test_merge.MergeDeclineHeadTest test_drive_loop.MergePickTest
  ```
- Result: 15 tests run, FAILED (88 failures). The assertions that name the bug:
  - `test_next.py:561 > :537` (all 10 firing rows): `AssertionError: Tuples differ: ('continue', 'no') != ('merge', 'no')`
  - `test_next.py:733` (convergence): `('continue', 'no') != ('merge', 'no')`
  - `test_next.py:714` (then rows): `('wait', 'no')`, `('milestone M2', 'no')`, `('run', 'no')`, and `('drained', 'no') != ('merge', 'no')`. The blocked-milestone row prints `wait` at the base.
  - `test_drive_loop.py:435`: `('continue', 'no') != ('merge', 'no')`
  - `test_merge.py` head cases: exit 2, because the base `decline` rejects the sixth argument.
- The non-firing rows pass at the base, as expected: they pin the base pick.
- The scratch was removed (exit 0).

## Mutation checks

**Setup:**
- Ran in scratch `mutate-ENG-171` (`checkout.sh scratch ... mutate-ENG-171 <branch> <branch>`), made after committing the work, so there was nothing to copy in.
- Provisioning: none needed (stdlib only; `codegen` and `acceptanceSetup` are empty).
- Driver: `.scratch/implementer-ENG-171/mut.py` inside the scratch. It makes one replacement, runs the tests, then `git checkout -- <file>` and `git diff --exit-code` after each break.
- `tree-record.sh` on the task checkout gave `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` with an empty status listing, both before the scratch was made and after it was removed: they match.
- The scratch was removed (exit 0).
- Mutations ran at e5a5112 (pre-rebase). The rebase changed only the base (and dropped CHANGELOG); the scripts and tests are byte-identical. The item list below is from `mutation-items.sh` after the last edit; line numbers are the same after the rebase.

Abbreviations: D = scripts/declines.py, N = scripts/next.sh, M = scripts/merge.sh, DL = scripts/drive-loop.sh. "Failed at" is the item's own assertion.

| Item | Break | Failed at |
|---|---|---|
| test_drive_loop.py:420 test | N `out("merge", ..., False` -> `True` (forced) | test_drive_loop.py:435 |
| test_drive_loop.py:435 | D RETRYABLE without `checks-pending` | :435 `('continue','no') != ('merge','no')` |
| test_drive_loop.py:437 | DL:447 `forced=yes` also for `pick: merge` (rejected alternative: merge is forced) | :437 `['pass 1 skipped next.sh pick merge; ...'] != []` |
| test_drive_loop.py:438 | DL:544-546 `status=1` before `break` | :438 `1 != 0` |
| test_drive_loop.py:439 | DL:449 treat `merge` like `wait` (idle, no pass) | :439 `[] != ['no']` |
| test_merge.py:166 | M decline `exit 0` -> `exit 1` | :177 > :166 |
| test_merge.py:176 test | M drop ` head <head>` from line | :177 |
| test_merge.py:177 | M drop ` head <head>` from line | :177 |
| test_merge.py:179 | M head only for final classes (rejected alternative) | :179 |
| test_merge.py:181 | M always append `head ` + head | :181 |
| test_merge.py:183 test / :185 rows | M head regex `[0-9a-z]` [xyz1234]; `{5,40}` [abc12]; `{7,}` [a*41]; `[0-9a-fA-F]` [ABCDEF1]; strip spaces before check [abc 1234] | :187 for each row |
| test_merge.py:187 | (the five breaks above) | :187 |
| test_merge.py:188 | M message `bad head` -> `invalid` | :188 |
| test_merge.py:190 test / :192 | D CARRIED -> `([0-9a-f]{7,40})$` (last hex at end of line) | :192 |
| test_merge.py:195 test / :198 rows (6) | M keep detail when dropped | :202 for all 6 rows |
| test_merge.py:202 | M keep detail when dropped | :202 |
| test_merge.py:203 | M no `issue:` line | :203 |
| test_merge.py:204 | M issue line without the PR number | :204 |
| test_merge.py:207 | M print `issue:` only when the decline line printed | :207 |
| test_merge.py:209 test / :211 rows / :212 | D CARRIED unanchored [head deadbee moved]; without the leading space [xhead deadbee]; `{6,40}` [head deadbe] | :212 for each row |
| test_merge.py:214 test / :230 non-final rows (10) | D drop the `NON_FINAL` early return (head compared for every class; rejected alternative) | :233 for all 10 |
| :230 final rows, latest head differs / no carried head (6) | D final same-class never prints (the base's class-only rule) | :233 |
| :230 final rows, no carried head (3) | D `last.head is None` -> `is not None` | :233 |
| :230 final rows, same commit full / abbreviated (9) | D `return bool(head)` [same full]; exact `!=` instead of prefix [abbreviated, both directions] | :233 |
| :230 final rows, no head given (6) | D no head given counts as new | :233 |
| test_merge.py:233 | (the breaks above) | :233 |
| test_merge.py:235 | M head before detail in line | :235 |
| test_next.py:537 | N merge `forced` True | :537 |
| test_next.py:539 | N why without PR numbers | :539 |
| test_next.py:541 test / :558 rows | D RETRYABLE without checks-pending [checks-pending, awaiting_merge, openPRs not object]; without merge-failed [merge-failed, malformed entry]; without stack [stack, bad headSha]; D final never fires (base) [risk, gate, stale-body at new head]; N candidates exclude `awaiting_merge` [awaiting_merge]; N require a recorded head (rejected alternative) [the 3 malformed rows] | :561 > :537 for each row |
| test_next.py:561 | (the breaks above) | :561 > :537 |
| test_next.py:563 test / :594 rows | N drop milestone check [milestone row]; drop status check [integrated row]; strip `#` from the pr cell [#232]; `[0-9]+` [pr 0]; `re.match` prefix instead of fullmatch [23a]; D exact compare [same head, both abbreviated rows]; D fire with no carried head [no carried head]; D fire with no recorded head [openPRs not object, entry not object, headSha not string, not hex, upper-case, too short]; N string entry as head [entry not object]; N `str(sha)` coercion [headSha not a string]; N no hex check [not hex, upper, short]; D checks-failed retryable [checks-failed, later non-firing class]; D no-head retryable [no-head]; D unreadable fires [unreadable]; N no-decline fires [no decline line, another PR, resolved merged, resolved closed]; D decline regex `#%s.*? not` [another PR's decline]; D resolved `(merged)` only [resolved closed]; `(closed)` only [resolved merged]; D first decline wins [later non-firing class]; D `fires` ignores the recorded head (`return last.cls in FINAL and last.head is not None`) [final at the same head, full SHA] | :598 for each row |
| test_next.py:598 | (the breaks above) | :598 |
| test_next.py:599 | N `out(pick, why, False, then=pick)` in `rest` | :599 |
| test_next.py:601 test / :633 rows | N REPO.md missing -> on [missing]; ignore block [no autoMerge, key under another block]; indented `autoMerge:` counts (rejected alternative: column 0) [indented]; key prefix `max\w*Risk` [no key]; no stop at the closing `---` [past frontmatter]; empty -> on [empty, quoted empty, empty with comment]; RETRYABLE without checks-pending [low, medium, high, quoted, single-quoted, comments]; no-quote strip [quoted low]; double quotes only [single-quoted medium]; no comment strip [high with comment]; quotes stripped before the comment (ordering alternative) [quoted high with comment]; drop low / medium / high from the accepted set [each value] | :644, or :643 > :33 (exit 0 check in `pick()`) for each row |
| test_next.py:644 | (the breaks above) | :644 |
| test_next.py:648 | N unknown value -> off | :648 |
| test_next.py:649 | N stderr message without the value | :649 |
| test_next.py:651 | N read `maxMergeRisk` with no firing candidate | :651 > :33 |
| test_next.py:653 test / :669 rows | N `out()` turns tagged `run` into merge [tagged]; gate `run` into merge [gate row]; `discover` into merge [due]; milestone into merge [live milestone] | :678 for each row |
| test_next.py:675 | D RETRYABLE without checks-pending | :675 |
| test_next.py:678 | (the four breaks above) | :678 |
| test_next.py:679 | N `out()` always prints `then:` | :679 |
| test_next.py:681 test / :707 rows | N `then=` fixed to "wait" [nothing else]; fixed to "continue" [blocked nothing moving, blocked with open PRs, blocked with live row, lean answered, lean nothing] (the fixed-value alternative the criterion names) | :719 for each row |
| test_next.py:714 | D RETRYABLE without checks-pending | :714 > :537 |
| test_next.py:717 | N `rest` prints `then:` with the rule off | :717 |
| test_next.py:718 | N blocked "nothing else" `wait` -> `continue` | :718 |
| test_next.py:719 | N `then=` fixed value | :719 |
| test_next.py:721 test / :728 | N why names only the first firing PR | :728 > :539 |
| test_next.py:729 | N why names every PR with a decline (not only firing ones) | :729 |
| test_next.py:731 test / :733 | D final never fires (base) | :733 > :537 |
| test_next.py:735 | M decline exit 1 | :735 |
| test_next.py:736 | D final same-class never prints (base repeat rule) | :736 `[] != [...]` |
| test_next.py:739 | D first decline wins | :739 `'merge' != 'continue'` |
| test_next.py:741 test / :761 rows | D final never fires [3 final carrying a head]; D fire with no carried head [3 final carrying none, head moved]; RETRYABLE without cp / mf / st [6 retryable rows]; checks-failed / no-head retryable [4 rows]; D resolved `(closed)` only [later resolved, :767]; D unreadable counts as same class [unreadable, :767]; D CARRIED last hex [head moved, :767] | :769 or :767 for each row |
| test_next.py:766 | M decline exit 1 | :766 |
| test_next.py:767 | D final same-class never prints | :767 |
| test_next.py:769 | (the next.sh breaks above) | :769 |

For the `test_next.py:594` row "final at the same head" (full SHA), I ran a second `mutate-ENG-171` scratch at tip 28a6485 with one break: `fires` ignores the recorded head. The row failed at `:598` (`'merge' != 'continue'`). The file was reset and `git diff --exit-code` was clean. The scratch was removed. `tree-record.sh` before and after gave `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times, matching.

Other choice breaks: whole pr cell, not a prefix (`re.match`); column-0 `autoMerge:`; head compared only for final classes; prefix same-commit, not exact. Each was run as a working wrong implementation, as listed.

## Mode `run` and Mode `merge` prose (criterion 11)

- **Base `run` step 0.2** (unchanged on the branch): "If the base tip equals `checkpoint.json` `lastBaseSha`, no PR can have merged; only check for un-drafted PRs with one `gh pr list` call. Otherwise one batched `gh pr list --json number,state,isDraft,mergedAt,headRefName,mergeStateStatus` for the tracked PRs."
- **Base `run` step 0.5** (unchanged): "**Behind PRs**, only when 0.2's batched read ran this pass: for each PR it reports open with `mergeStateStatus` `DIRTY` or `BEHIND` whose row is `milestone=none` and `in_review`, run the Rebases base-behind caller. ..."
- **New Mode `merge` step 1:** "**Reconcile**: `run` step 0, 0.1 to 0.5, with one change: 0.2 always makes the batched `gh pr list --json number,state,isDraft,mergedAt,headRefName,mergeStateStatus` read, whether or not the base tip equals `lastBaseSha` (that read also covers the un-drafted check). 0.3 Retire still runs only when the base tip moved. 0.4's `UNKNOWN` rule is unchanged; when the base did not move, 0.4 leaves `lastBaseSha` as it is. 0.5 Behind PRs then runs every `merge` pass with its own selection unchanged: open, `DIRTY` or `BEHIND`, row `milestone=none` and `in_review` (an `awaiting_merge` row is never rebased; `rebase.sh` refuses it), the babysit-in-flight skip, and the `behind:` dedupe at the current base tip. A PR reading `UNKNOWN` is not rebased this pass. Mode `merge` adds no selection of its own."
- Steps 2 to 4 cover intake once, then Open-PR pass steps 2 to 5 over the PRs `why:` names, then the `then:` pick with no second reconcile or intake.

## Log and close prose (criterion 12): base and changed statements

- **Manager lock**
  - Base: "A `run`, `drive`, or `babysit` ends in the order Final summary gives, and `... lock.sh release ...` is its last command"
  - Changed: "A `run`, `drive`, `babysit`, or `merge` (outside a drive pass, Mode: `merge`) ends in the order Final summary gives, ..."
- **Run log**
  - Base: "`run`, `drive`, and `babysit` keep a log at ..."
  - Changed: "`run`, `drive`, `babysit`, and `merge` (outside a drive pass, Mode: `merge`) keep a log at ..."
- **Final summary**
  - Base: "When `run`, `drive`, or `babysit` returns to the user, end the mode in this order"
  - Changed: "When `run`, `drive`, `babysit`, or `merge` (outside a drive pass) returns to the user, end the mode in this order"
- **Commits**
  - Base: "at the end of a `run`, `drive`, or `babysit` (Final summary), commit the state dir"
  - Changed: "at the end of a `run`, `drive`, `babysit`, or `merge` outside a drive pass (Final summary), commit the state dir"
- **Question board**
  - Base: "**`run`, `drive`, `babysit`**: never stop for a question."
  - Changed: "**`run`, `drive`, `babysit`, `merge`**: never stop for a question."
- **Checkouts**
  - Base: "At the start of `run`, `drive`, and `babysit`, under the lock and before any agent launches, run `... checkout.sh clean ...`"
  - Changed: "At the start of `run`, `drive`, `babysit`, and `merge` outside a drive pass (Mode: `merge`), under the lock and before any agent launches, run ..."
- **Auto-upgrade lock names**: gain `merge`.
- **Mode `merge` Log and close paragraph** covers scenarios (a) to (d).
- **Open-PR pass step 2**: "When the pass reached this `retro` through Mode `merge` (`then: continue`) ... skips steps 2 to 5 for every PR Mode `merge` step 3 considered this pass, logging `open-pr: #<n> skipped (merge considered)` ..." This covers (e).
- **Auto-merge Decline line**: "On a non-zero exit (exit 2, a malformed call) or a denied call, log one `issue:` line quoting the script's stderr ..., log no decline line, ... do not retry the call in that pass." This covers (f).

## Codegen, build, lint

- codegen and build are empty in REPO.md.
- Lint is clean.
- No stage was skipped. No acceptance spec was blocked.

## Invariant check

- **Merging stays gated:** upheld. No new `gh pr create`, `ready`, or `merge` path. Mode `merge` reuses the Open-PR pass steps 2 to 5 and the existing Auto-merge, and `next.sh` and `declines.py` make no gh call.
- **Rules agree across agents:** the manage.md statements the Scope lists were all updated. I grepped `agents/`, `commands/`, `pipelines/`, `references/`, and `docs/` for statements of which modes keep a run log or close and found no others. `drive-loop.sh` needs no change, its header still holds, and its test passes.
- **Plugin paths stay portable:** no absolute paths were added.

## Unverified assumptions added

None. The new tests fake no external behaviour: they use run-log, checkpoint, and REPO.md fixtures only. The ticket's existing assumptions (gh `mergeStateStatus`, `UNKNOWN`, `headSha` updates) apply to the manager prose and are untested by script.

## Out-of-scope findings

- **Base moved:** `origin/main` 285e2d2 removed `CHANGELOG.md`, and CLAUDE.md no longer requires an entry. The ticket's CHANGELOG Scope item and the review checklist line "`CHANGELOG.md` `## Unreleased` has an entry" (REPO.md Review checklist, Every diff) are now stale; REPO.md should drop that line.
- `scripts/next.sh` (pre-existing): a `checkpoint.json` whose top level is valid JSON but not an object (for example a list) makes `checkpoint.get` raise. That is a crash with exit 1 and a traceback, not a handled error.

## Status

**needs_review.** Note for the manager: the branch was rebased onto `origin/main` 0793c9f, and the CHANGELOG Scope item was dropped because the base removed the file.

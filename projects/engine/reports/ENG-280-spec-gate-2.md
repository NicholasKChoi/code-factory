# ENG-280 spec-gate report

Ticket: `tickets/ENG-280-port-merge.md`, read at `origin/main`. Dependencies ENG-264, ENG-266 and ENG-268 are integrated. ENG-277 is a draft, and its ticket shows what it leaves in `merge.sh`.

Lint: `ticket-lint.py --graph --spec` reports no errors. It reports `sibling-overlap` warnings only, listed under Notes.

## Checks
- **Grounded scope**: the symbols and files the ticket names exist at the base. These are `next.frontmatter_value` and `next.read`, `declines.decline_lines`, `plugin.script_cmd`, `automerge.py`, `refresh.py` and `merge.sh`. The `merge.sh run` sequence and messages quoted in Scope match the base code. I read the base `merge.sh` and the ENG-277 ticket, and ran no scratch checkout or tests.
- **Criteria**: every criterion has a test-observable outcome. Criteria 3 to 7 are each phrased as a break to catch. The data-set rule does not apply.
- **Risk is high**: it matches the ticket template.
- **Hotspots**: the order of ready, merge and clean, the pin and base checks, `--admin`, and the head-moved diagnostic each have a failing-test criterion (3 to 6).
- **ENG-277 / merge-message**: ENG-277 edits `merge.sh` to call `merge-message.py` and to print `merge-message.py` fallback texts. The model's old-`.sh` origin at this PR's base therefore already behaves as the `.py` should.
- **Rule exceptions**: none added. Contracts, docs, On merge and Unverified assumptions are fine.
- **Stale docs**: `git grep merge.sh` at the base finds the same prompt files the ticket lists. Those are `commands/manage.md` (lines 60, 66, 352, 661 and 664), `commands/init.md:187`, `commands/upgrade.md:55`, `references/manage/merge.md:50` and `references/manage/prs.md` (lines 43, 54, 74, 76, 95, 106, 127, 130, 137, 143 and 223). It also finds the script docstrings in item 3, so no doc is missed.
- **Tests naming `merge.sh`** at the base: `test_merge.py`, `test_automerge.py`, `test_next.py`, `test_allow.py` and `test_checkout.py` are all listed. One more test names it: `test_python_allow_rules_migration.py` (lines 181 to 189 and 283). It is not listed, and the catch-all rule in item 6 would break it (see the spec gap).

## Notes
- The `sibling-overlap` warnings are against ENG-269, 271, 272, 288 to 306 and 307, mainly on `commands/manage.md`, `commands/upgrade.md`, `commands/init.md` and `REPO.md`. They are hub-file edits to different lines. The ticket already says to edit what is left after rebasing, so parallel work is acceptable.
- `merge.sh` reads the PR base with `gh ... -q .baseRefName`. Scope says `--json baseRefName`. Either way is fine as long as the model pins the behavior.

## Spec gaps
- Scope item 6 - the catch-all rule "any other test found naming it gets the new name and keeps its expected values" would rewrite `tests/acceptance/test_python_allow_rules_migration.py`, which legitimately names `merge.sh` at lines 181 to 189 and 283. It tests migration 020's inference from old `bash merge.sh` and new `python3 merge.py` rules, and its `merge.sh` rows must stay (the migrations are frozen, per Out of scope). An implementer following the rule would rename them and make the test unable to fail on the `.sh` form; one that skips it would break the rule. Fix: add `tests/acceptance/test_python_allow_rules_migration.py` and its `merge.sh` rows to the exclusions (Out of scope, or an exception in item 6), keeping the old name there on purpose. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=1

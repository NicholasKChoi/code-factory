# ENG-232 ticket report 3 (re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-232-trim-manage-md-under-limit.md

## Summary

"Trim commands/manage.md under its load-budget limit", component commands, Bug, Milestone none, Risk standard, prose only (0 business-logic lines; net deletion about 650 to 900 bytes as of 2026-12-15), Depends on `none` (kept, so it does not wait on the red PRs it unblocks). Re-spec 1 folds in spec-gate report 2:

- Headroom gap: Scope and criterion 1 now set the target by rule. The trimmed file must sit under `MANAGE_LIMIT` by at least the combined growth of every open PR's `commands/manage.md` diff plus a 100-byte margin. Each PR's growth is its head size minus its merge-base size, measured when the implementer starts. Scope also says to stop and report a shortfall rather than cut a rule.
- Criterion 1 [mechanical]: the base byte count and the 300-byte margin are gone. The criterion states the rule and asks the report to record the base size, the trimmed size, and each PR's growth.
- Criterion 4: the jargon "a `test` finding" now reads "a review blocker".
- Context cites today's figures dated 2026-12-15. The LOC estimate is updated. Out of scope now names the open PRs, which pick up the trim by rebasing.

One correction to the launch figures: ENG-225 (#316) and ENG-228 (#314) both branch from 2828c80, where manage.md was 175146 bytes. Their own diffs add 107 and 415 bytes, 522 combined. The ~502 figure came from comparing the two branches with 7154c9a, and that comparison nets out the 10 bytes 7154c9a added. After rebase they bring their full diffs, so the ticket measures from each PR's merge-base. Today that means a trimmed size of at most 175146 - 522 - 100 = 174524, a deletion of at least 632 bytes from 175156. The other open PRs (#313, #315, #317) do not touch manage.md.

Diagrams: none. A single-component prose change, with the no-diagram sentence.

Open questions: none.

Overlap: ticket-lint warns `sibling-overlap` with ENG-223, ENG-225 and ENG-228 on `commands/manage.md` / `README.md`, and with ENG-224 on both. These stand by design. ENG-232 must not wait on those PRs: it is what turns their acceptance runs green, and they take the trim by rebasing. `README.md` shows up only in the reference search, and the trim edits no README text. ENG-224 is `spec_ready` with no PR yet. It starts from a base that already has the trim, so any growth it adds must fit under the limit on its own, as the ratchet requires. Lint also warns `review-only` on criterion 4. That stands because manage.md is a prompt no test runs (prose-only Bug).

Searches: the docs/references search over `agents/`, `commands/`, `pipelines/`, `references/`, `docs/` and `README.md` found one manage.md section reference, `references/common.md` Shell commands pointing at "Plugin script calls". Scope now names it. The only test that reads manage.md is `tests/acceptance/test_load_budget.py`, and it checks size only.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-232-trim-manage-md-under-limit.md
risk: standard
questions: 0

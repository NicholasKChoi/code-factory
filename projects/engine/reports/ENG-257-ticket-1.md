# ENG-257 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-257-reconcile-py-run-step-0-and-behind-dedupe.md

## Summary

"reconcile.py does run step 0 bookkeeping and the behind: dedupe": Feature, M6 (M6.6, M6.5), component scripts, Risk high, about 380 lines of business logic. Depends on ENG-246 and ENG-251. It adds `scripts/reconcile.py run` (0.1 rows, 0.2 merged and un-drafted rows, `openPRs` removal, 0.3 archive, 0.4 `lastBaseSha` written last with the `UNKNOWN` hold-back, 0.5 `behind` and `refresh` selection with the failed-at-tip dedupe) and `reconcile.py behind`. It rewrites `run` step 0, Mode merge step 1, Open-PR pass steps 1 to 2, the Rebases reconcile Cases list, and the `behind:` log-line paragraph of Rebases (ENG-251 leaves that paragraph alone). It also adds `test_reconcile.py`. Twelve criteria, each on a case the base cannot show because the script is new.

Diagram: one (read, act, record flowchart; `run` step 0 is a core control loop).

## Decisions folded in (DQ2, DQ4)

- `rebase-above` carries children bottom-up and `none` for an unknown old tip.
- `reconcile.py run` is called after each `merge.sh run` exit 0, and its `rebase-above` line is ignored then. The call sites in Auto-merge and Open-PR pass step 4 belong to ENG-252 and ENG-256. Scope rewrites the 0.2 sentence saying Auto-merge's reconcile makes no call.
- Sub-step labels 0.1 to 0.5 are kept, because other sections and the `merge.sh` header cite them.

## Judgment calls and deviations (check these)

- Archive: the script archives only `integrated` rows nothing live depends on. "`superseded`/`discarded` whose successor is closed" is not defined anywhere in the repo, so that judgment stays with the manager.
- 0.1 rows: ticket headers do not hold criteria. The script takes `<milestone>.<n>` tokens from `Source` (the ticket template's use of Source), and `none` for a standalone ticket. A milestone ticket with no such token gets no row and a stderr line. An id in `ARCHIVE.md` is never re-added.
- Un-draft check with `humanReviewSignal` `approve` or `label:<name>`: the base field list has only `isDraft`, so the read adds `reviewDecision` or `labels` only for those settings. This is an addition to the plan's "unchanged field list".
- Batched read uses `baseRefName` in every form, including `--always-read` (needed for `rebase-above`), with an explicit `--limit`, since `gh pr list` defaults to 30.
- The `behind:` log-line paragraph in Rebases is edited here. The plan's ownership table gives Rebases to ENG-251 except the Cases list, but ENG-251 keeps that paragraph and this ticket depends on it, so there is no conflict.

## Open questions

- designer: `plugin-changed #<pr>` is in the design's line list, but the script has no input for which directories are plugin directories (prose in REPO.md Conventions) or what a merged PR changed. The ticket omits the line and leaves the `pull-main.sh` and `bot/` restart handoffs in manager prose.

## Lint

`ticket-lint.py --graph --spec` exits 0 with no errors, after I fixed the `invariants` error and a missing-path error. Warnings that stand:

- `sibling-overlap` with ENG-247 to ENG-255: they name `commands/manage.md` (a `hubFiles` entry; the factory adds no dependsOn for it, and each ticket owns different sections). The other shared names (`declines.py`, graph script, checkpoint, `test_load_budget.py`, `templates/REPO.md`, `scripts/allow.sh`) are mentioned as read or unchanged, not edited. Only `manage.md` is edited by both.
- `review-only` on the `manage.md` criterion: it covers prose no test can run, and the decisions live in the script and the tests above.
- `open-question`: the `plugin-changed` question above does not decide main-path behavior.

No scratch checkout was made.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-257-reconcile-py-run-step-0-and-behind-dedupe.md
risk: high
questions: 1

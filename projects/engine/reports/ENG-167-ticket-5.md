# ENG-167 ticket 5 (Re-spec 2)

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-167-rebased-pr-restarts-babysitting.md`

## Summary

"Restart babysitting on each PR a Rebases push moves" (Bug, commands, risk high, about 220 LOC, depends on ENG-166). I read the code at `origin/main`. The re-spec folds in every gap and note from `reports/ENG-167-spec-gate-4.md`:

- **Gap 1 (untested order).** `scripts/babysit-start.sh` now decides the start for `update-push` and `fixed` too, not only `direct`.
  - It takes the whole walk list, bottom-up, built from the tips Rebases recorded: the pushed PRs or the FIXED PR first, then the rebased children.
  - It checks every entry's recorded `openPRs.<PR>.headSha` against its tip (exit 3 on any mismatch) and starts at the first entry.
  - Batch gate step 4 makes no start of its own for a stack whose update push runs Rebases. Mode `babysit` FIXED with PRs above it restarts only through the script.
  - New criteria name the test rows: a stale entry at any position exits 3 (it fails if only the first entry is checked), and `update-push` and `fixed` start at the first entry, not at a child.
- **Gap 2 (denied calls on skip callers).** The Auto-merge caller no longer calls the script, so every denied call is a start the walk needed. `merge` is gone from the caller enum. The CHANGELOG and `upgrade.md` cost wording now say what is denied until `allow.sh` is re-run.
- **Gap 3 (read order).** The script runs its checks in this order: usage, then REPO.md `babysit`, then the skip rules, and only then the graph and checkpoint. A skip reads neither file. Criterion rows cover two skip cases: `babysit` false with a missing graph row and with no graph at all, and `direct` plus `--in-flight` with a missing row. The same missing row on the start path is exit 1.
- **Notes.**
  - `--in-flight` is defined as a PR of the same stack whose walk has not ended. The rule is "any in-flight PR skips". Reason: the top child is the stack top (rebase.sh stack check), and outside a drive pass `ci-wait.sh` follows the PR, which Auto-merge already treats as judging its current head.
  - On a partial abort, children are passed only up to the first child that was not rebased. `direct` with no recorded child makes no call.
  - The `rebase #41-#43` phase label is a Rebases run the user asks for, so it is `direct`. It is in the caller table.
  - `fixed` ignores `babysit: false`, because Mode `babysit` runs by name even then.

Criteria cover: the `direct` start, `update-push`/`fixed` starts, the head check on every entry, `babysit` false per caller, the read order, in-flight, usage and read errors, allow coverage, the Rebases prose, two scenarios (owner-directed rebase, including abort; update push plus FIXED order), doc agreement, and CHANGELOG.

## Searches (re-run at origin/main)

- Statements of babysitting starts, "start the wait again", and "launch no agent" across `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, and `README.md`. The only hits are in `commands/manage.md`: lines 247, 1046, 1074, 1425, 1433, 1661, 1668, 1726, and 1729. Every site is in Scope.
- `tests/`: only `test_checks_evidence.py` and `test_pass_context.py` mention babysit. Neither tests a babysitting start or pins the allow set. `test_allow_coverage.py` checks the new call.

## Diagrams

One Mermaid flowchart in read, record, and act phases: the walk list, the script's decision, start/skip/exit 3/denied, Auto-merge with Head pin, and the Auto-merge caller drawn as making no call. Below it, one line on the Batch gate step 4 and FIXED order.

## Open questions

- owner (unchanged, follow-up): should reconcile reconsider `in_review` milestone PRs that are never rebased (a design change to the open-PR pass's `milestone=none` rule)?

## Overlap

- ENG-166 also changes the `docs/guide.md` PR row (`pr.sh` description) and `agents/rebase.md`. ENG-167 reads the row at ENG-166's end state, and `Depends on` is set. Nothing else overlaps.

## Lint

`ticket-lint.py --spec` has no errors. One warning stands: `open-question: Open questions is not none`. It is a follow-up about PRs that are never rebased and does not decide main-path behavior.

Self-check items 1-15 and 17 were skipped: the risk is high, so spec-gate runs them.

## Checkouts

None created.

# ENG-287 spec-gate report (4)

Read at `origin/main` after `git fetch`. ENG-286 (`locate` port) is not integrated, so `locate.sh` is what the base holds. The ticket states the ENG-286 end state as its base, so I judged against that.

## Checked

- **Lint.** `ticket-lint` errors are all "path does not exist" for new or not-yet-landed files (`locate.py`, `run-command.py`, `scripts/run-command.py`), and the ticket says each is new or comes from ENG-286. The two earlier gaps are fixed: the stale `allow.sh` bullet is gone, and criterion 62 no longer searches `tests/`.
- **Item 2, review-only warning on criterion 62.** The criterion is a doc and prompt wording search, with the call-line half run by `test_allow_coverage.py`. A reviewer reading the prose is allowed there.
- **Item 11, docs and callers.** I grepped `scripts agents commands references pipelines docs templates README.md CLAUDE.md hooks bot` at the base for `run.sh`. Every hit is in Scope:
  - `agents/acceptance-test.md` 70-71
  - `agents/implementer.md` 35, 89, 92
  - `agents/review.md` 55
  - `agents/suite.md` 20, 23-24
  - `commands/init.md` 181
  - `commands/manage.md` 65
  - `references/common.md` 78, 129, 144-145, 234, 236
  - `scripts/serve.sh` 6 and 44
- **Item 2, tests.**
  - `test_fixture.py`, `test_checkout.py`, `test_allow.py:116` and `test_task_clones_migration.py` are in Scope.
  - `test_plugin.py:58-60` is a resolver fixture in a temp dir and stays valid.
  - `test_ticket_lint_invariants.py:21,147` uses `run.sh` as a glob or token example and needs no change.
  - No other test depends on the name.
- **Item 13.** The `run.sh` behavior the ticket quotes matches the base:
  - usage line and exit 2;
  - `cd` under `set -e`;
  - the heredoc regex;
  - `eval ... >/dev/null 2>&1`;
  - the failure message;
  - `exec bash -c "$*"`;
  - a `locate` failure exits through `set -e` with `locate`'s code.

  `plugin.RENAMES` maps `run` to `run-command`.
- **Items 3, 4, 5, 8, 9, 10, 12, 14, 15, 17.** No problems.
  - Risk `standard` holds: `run.sh` is not on `criticalPaths`.
  - Open questions: none.
  - On merge: `none`.
  - `sibling-overlap` warnings are other M7 port tickets editing different lines of the same prompt files. The edits are disjoint and are rebase work, not throwaway work.
- **Item 16.** Not applicable at `standard`.

## Notes

- Criterion 1's "before `run-command.py` exists" clause describes an order inside the PR, set by the design's port rule. Review checks `origin.commit` against the PR base.
- The `locate`-failure case may be a model transition, a `test_run_command.py` test, or an `impossible` entry. The implementer picks one and keeps it consistent with the model's totality.

## Verdict
verdict: READY

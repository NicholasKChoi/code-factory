# ENG-287 spec-gate report (2)

Read at `origin/main`. ENG-286 (`locate` port) is draft with no branch, so `locate.sh` is what exists at the base. The ticket already states the ENG-286 end state. `ticket-lint` errors are all "path does not exist" for new files (`run-command.py`, `locate.py`) plus the stale `scripts/allow.sh` (gap 1). Its warnings are the `sibling-overlap` set and `review-only` on criterion 62.

## Checked and fine

- **Items 1, 5, 6, 9, 10, 12, 14, 15, 17.** No problems.
  - `run.sh` is not on `criticalPaths`, so `standard` risk holds.
  - The `sibling-overlap` warnings come from later draft M7 port tickets. They name the same prompt files and READMEs, and each depends on ENG-264, ENG-266 and ENG-268. The overlap is an edit-different-lines conflict that `hubFiles` and rebase handle. It is not throwaway work.
  - Unverified assumptions list the nvm environment and exec pid retention.
- **Item 13.**
  - The `.sh` behavior the ticket quotes matches the base. That covers the usage line, `cd` under `set -e`, the regex, the `eval ... >/dev/null 2>&1`, the failure message, and `exec bash -c "$*"`.
  - `plugin.RENAMES = {"run": "run-command"}` exists.
  - `modelcheck.py` already lists `run`.
  - `allow.py` already has `WITH_RUN = (("run"," *"), ("serve"," start *"))` and prints the `bash` rule only while the `.sh` is a file. So `test_allow.py::test_every_archived_rule_has_its_counterparts...` and `test_python_allow_rules_migration.py` need no change. The latter builds temp script dirs.
- **Item 2, test dependencies.**
  - The tests that name the script, `test_fixture.py` (lines 20, 40, 109, 114, 116, 121) and `test_checkout.py:332`, are in Scope.
  - `test_allow.py:116` and `test_task_clones_migration.py:714-734` are also in Scope. The latter's `rule("run.sh")` helper builds a `bash` rule, so the current-path assertion at 734 must change, as Scope says.
  - `test_plugin.py:58-60` uses `run.sh` as a resolver fixture in a temp dir and stays valid.
- **Item 11.** I grepped the base for `run.sh`. Every prompt site is in Scope: `common.md` lines 78, 129, 144-145, 234, 236; `acceptance-test.md` 70-71; `implementer.md` 35, 89, 92; `review.md` 55; `suite.md` 20, 23-24; `init.md` 181; `manage.md` 65; `serve.sh` 6 and 44. No `docs/`, `README.md`, `templates/`, `hooks/` or `bot/` site exists.

## Notes

- Criterion 1's first clause ("passes for the `sh` impl before `run-command.py` exists") describes an order inside the PR, so it is not an end-state check. It is acceptable because the design's "port of `<name>`" rule sets that order. A reviewer checks `origin.commit` against the PR base.
- The `locate`-failure case is offered both as a model transition and as a `test_run_command.py` test, or as an `impossible` entry. Either is fine. The implementer should pick one and keep it consistent with the model's totality.

## Spec gaps

- Scope 3, allow script header - Scope says "the allow script's header comment that names `run.sh` under `--with-run` (`scripts/allow.sh` at the base; its `.py` form once ENG-267 lands)". ENG-267 is integrated: `scripts/allow.sh` does not exist at `origin/main`, and the `scripts/allow.py` header names no `run.sh`. It only says `run` is `run-command.py`. An implementer would hunt for a header to edit or invent a change. Fix: delete this bullet. Say instead that `scripts/allow.py`'s header already names `run-command.py` and needs no edit; the `ticket-lint` path error then goes away. [mechanical]
- Acceptance criterion 62 - The search scope includes `scripts/` and `tests/`, and the only exclusions are `migrations/` and the old-path strings fed to migration 005. At the end state, tests legitimately still name `run.sh`. These are `test_plugin.py:58-60` (resolver fixture rows), `test_python_allow_rules_migration.py:167,182` (old-path rule rows), `test_task_clones_migration.py:714,785,814` (old-path rules), and `test_ticket_lint_invariants.py:21,147` (glob and token examples), plus the `run.sh` rule rows the `test_allow.py` model comparisons still produce. The criterion as written fails on those, so an implementer would either rewrite tests Scope says to keep or ignore the criterion. Fix: restrict the doc and comment search to `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `templates/`, `README.md`, `CLAUDE.md`, and script headers and messages under `scripts/`. Drop `tests/` from it. The test side is covered by the existing rule that tests of the changed name get the new value and others keep their assertions, together with the `Scratch.run("scripts/run.sh", ...)` criterion. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 2 owner=0 mechanical=2

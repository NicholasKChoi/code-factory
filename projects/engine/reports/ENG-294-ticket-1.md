# ENG-294 ticket report 1

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-294-port-upgrade-plan.md`

## Summary

Port `upgrade-plan.sh` to `upgrade-plan.py` (Feature, M7, component scripts). Size is about 65 lines of logic. Risk is `standard`. It depends on ENG-264, 266, 268, 269, 272 and 289.

- **Behavior.** The ticket pins every outcome of the `.sh`. The usage error is exit 2. `state-version` exit 0 prints nothing and skips the guard. Exit 1 continues. Any other exit is exit 2. `code-repo` and `lock status` failures are exit 2. The repo guard prints `held ...` and exits 4. The listing stops at the first `unattended: no` found by a substring test over the first five lines, read as bytes split on `\n`. It reads `.md`, `.sh` and `.py` migrations alike.
- **Callees.** They run as subprocesses through `plugin.script_cmd`. Their stderr passes through.
- **Callers.** There is no shell, Python, bot or hook caller. The prompt edits are the `commands/manage.md` call line and Fallback sentence, and the `commands/upgrade.md` "Writing a migration" path. `upgrade.md`'s allow-rule check list has no upgrade-plan entry.
- **Tests.** `test_upgrade_plan.py` is switched. Its head-shim case tests a shell pipe the `.py` does not have, so the ticket tells the implementer to replace it or keep it only if it can fail.
- **Messages.** The own-name prefix changes to `upgrade-plan.py:`. The callee names in its messages are already `.py` after ENG-272, 269 and 289. No parser of these lines exists. The ticket tells the implementer to repeat the search and make any reader found accept both forms, as Q1 requires.

Criteria cover:
- the model on both impls;
- the listing rule, including `.py` migrations;
- nothing pending skips the guard;
- guard cases, including a symlinked project path;
- every error exit, with a message that names the callee's `.py` name;
- the two `.sh` quirks, pinned by running the `.sh` (a non-object JSON status line and an unreadable listed file);
- callees through `script_cmd` with no `.sh`;
- the test edits;
- the shebang, docstring and prompt text;
- lint and suite.

## Risk

`standard`, confirming the planner. No `criticalPaths` entry matches `upgrade-plan`. INVARIANTS "State upgrades are never skipped" has Paths `scripts/*state*.sh|py`, which do not match `upgrade-plan.py`, but the ticket names the invariant in `Invariants` because the script decides which migrations auto-run. No `strongModelTriggers` item applies: the port changes no behavior, and 65 lines is under 250.

## Diagrams

None. The ticket carries the "no diagram required" sentence.

## Open questions

None. Q1 is applied as the owner answered it.

## Lint

`ticket-lint.py --graph ... --spec` exits 0 on the final file. These findings remain:
- One `review-only` warning stands. It is on the criterion about the docstring and prompt text, which no test can run.
- Many `sibling-overlap` warnings stand, for ENG-270, 271, 273, 274, 276, 277 and others up to ENG-307. They name only `commands/manage.md`, `commands/upgrade.md`, `test_allow_coverage.py`, `CLAUDE.md`, `README.md`, `plugin.py`, `REPO.md` and `origin/main`. The first three are hub files, which the plan leaves to the rebase agent. The rest are shared reference tokens. No other open ticket edits `upgrade-plan` code or the same sections.
- The `path` errors for `.py` files that dependencies add were cleared by marking them new in the Scope lines.

## Checkouts

None created.

## Overlaps

None needing a merge or a reorder. ENG-272, 269 and 289 each edit `upgrade-plan.sh` lines and `test_upgrade_plan.py`. All are dependencies, and the ticket describes their end state.

## Proposed docs item

Not applicable (Feature).

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-294-port-upgrade-plan.md
risk: standard
questions: 0

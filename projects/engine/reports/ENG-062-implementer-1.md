# ENG-062 implementer report 1

- Ticket: ENG-062 (Bug, prose only, risk high)
- Branch: eng-062-load-state-version-denied
- Tip: 939304eef1979245764dd1d24fca1fa7ebf4e55e (base origin/main a62eb1fb0a961ae52c68a678eb512a0e3152a07d)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-062-load-state-version-denied
- Checkout created fresh (no pre-call record or own-commit check needed).

## Files touched

- commands/manage.md: Load state first-call failure rule; Fallback denied-call bullet reworded; New project missing-REPO.md rule covers an existing `$PROJECT_DIR`; Handoffs lists the first-call failure item.
- CHANGELOG.md: Unreleased entry.

## Prose-only Bug record

Scenario: drive pass (`claude -p`, `questionBoard` true) on a repo whose allow rules lack `state-version.sh`; the Load state `state-version.sh` call is denied.

Base prose (commands/manage.md at a62eb1f, lines 23-28), the only text after the call:

> When `state-version.sh` exits 1, the state is older than the plugin. `status` only reports it. In
> every other mode, when `REPO.md` `upgrade.auto` is true and `$PROJECT_DIR` exists, run the
> auto-upgrade below first; otherwise, or when it leaves migrations pending, follow the fallback.

It covers exit 1 only (and implicitly 0); a denied call has no instruction, so the pass may read the empty result as current. Base New project (lines 79-81): "When `$PROJECT_DIR` does not exist: with `$FACTORY_DIR/REPO.md` missing, tell the user to run `/code-factory:init` and stop. Under `claude -p`, end with `blocked: new project needs an interactive session`." -- says nothing for exit 2 with an existing `$PROJECT_DIR`. Base Fallback bullet: "a denied `upgrade-plan.sh` or `state-version.sh` call: plain `allow.sh`, ..."

Changed prose (Load state, inserted before the exit-1 paragraph):

> When that first call is denied or exits other than 0 or 1, the state version is unknown and the pass
> fails closed; a denied call or an empty result never reads as current. `status` reports the outcome
> below in place of a version and goes on with the rest of its read-only report. Every other mode runs
> no auto-upgrade, no mode work, and no New project pipeline, and takes no lock; no lock is held yet,
> so there is nothing to release. The outcome:
>
> - a denied call: the item is plain `allow.sh`, the command the Fallback's denied-call bullet gives;
> - exit 2 (`no REPO.md in <dir>`): New project's missing-`REPO.md` rule decides, whether or not
>   `$PROJECT_DIR` exists;
> - any other nonzero exit: the item names the script's printed message.
>
> For a denied call or another nonzero exit, under `claude -p`, file the item as a handoff when
> `questionBoard` is true (Mode: `drive`, Handoffs), then end with `blocked: state version check failed`;
> with `questionBoard` false, file nothing, end with the same line, and put the item in the final
> output. In an interactive session, tell the user the item and stop.

Fallback bullet: "a denied `upgrade-plan.sh` or `state-version.sh` call, Load state's first `state-version.sh` call included: plain `allow.sh`, ..." (command kept; intro and lock-release sentence unchanged).

New project: "With `$FACTORY_DIR/REPO.md` missing (Load state's `state-version.sh` exit 2), whether or not `$PROJECT_DIR` exists, every mode but `status` tells the user to run `/code-factory:init` and stops. Under `claude -p`, end with `blocked: new project needs an interactive session`. Otherwise, when `$PROJECT_DIR` does not exist, ignore any mode word, and run ..." (exit 2 precedence: Load state defers; the rule is stated once).

Handoffs: "or, for a required upgrade left pending or a failed first `state-version.sh` call while loading state, at once before the pass stops (Load state): ..., a failed first `state-version.sh` call (plain `allow.sh` or the script's message, Load state), ..."

Per acceptance criterion: AC1 (no auto-upgrade, no mode work, handoff naming allow.sh, `blocked: state version check failed`, never current), AC2 (questionBoard false: no item filed, same line, item in output), AC3 (exit 2 -> New project init rule regardless of `$PROJECT_DIR`, one statement), AC4 (other nonzero names script message), AC5 ("no lock is held yet, so there is nothing to release" covers every path in the paragraph), AC6 (status reports in place of version and continues), AC7 (Fallback bullet + Handoffs).

## Doc claims

- "`blocked: state version check failed`" distinct from `blocked: state upgrade required`: grep of agents/commands/pipelines/references/scripts/tests at base shows only three `blocked:` lines (manage.md Fallback, New project, Manager lock) plus line 591 (task-level gate log, unrelated); no parser.
- "takes no lock; no lock is held yet": manage.md Manager lock takes the lock after Load state, or at Auto-upgrade step 1, which this path skips.
- "exit 2 (`no REPO.md in <dir>`)": scripts/state-version.sh line 9 prints `no REPO.md in $dir` and exits 2.
- CHANGELOG entry restates the manage.md text above.

## Checks

- lint (bash -n, py_compile): pass. shellcheck not run (no script changed).
- unit `python3 -m unittest discover -s bot/tests`: 71 run, OK (18 skipped, discord.py absent).
- codegen/build: not set. No tests written (prose only); no mutation checks apply; no pre-existing tests edited.
- commands/init.md line 22-25 (exit 1 only, interactive) agrees; no change.
- pipelines/milestone.md:37 (project stage only for a slug with no project) agrees: exit 2 stops before the pipeline.

## Invariant check

- Rules agree across agents: Fallback, New project, Handoffs, and Load state all updated; Manager lock ("at Load state when an auto-upgrade runs") still holds since a failed first call runs no auto-upgrade. Upheld.
- State upgrades are never skipped: no template/migration change; the change makes an unknown version stop instead of proceeding. Upheld.

## Unverified assumptions added

None.

## Out-of-scope findings

None.

## Status

needs_review

# ENG-195: Decide "retro due" and retro-handoff clearing by a script that compares the state branch, not dates

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: high
- **Risk**: high
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: `git log -p` on the state dir's `projects/<slug>/TASK-GRAPH.md` shows the commit in which a row's status cell became `integrated`; `git merge-base --is-ancestor` orders two state-branch commits (the tests run real git in a scratch state repo, so both are exercised for real)
- **LOC estimate**: 140 (`scripts/retro-gather.sh`: a `due` subcommand and the `stateSha` alias in the checkpoint reader and `record` ~110; `commands/manage.md` next step 2 retro branches and handoff clearing ~20; header and docs ~10)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #259

## Context

A drive cleared the milestone-close retro handoff while the retro was still due, then picked the next milestone, so a milestone closed with no retro covering it. `commands/manage.md` Mode `next` step 2 triggers `retro` when `retro.lastRun` "predates" the last row reaching `integrated`, and the Handoffs paragraph clears a handoff "once its condition clears (the retro ran ...)"; neither is checkable, so two passes on one unchanged state disagreed.

### Cause

- Handoff clearing in `commands/manage.md` (Handoffs, last sentence): "the retro ran" is tied to nothing, and a pass read an older retro's `retro.lastRun` as proof, deleting the handoff for a retro that had not run.
- Both retro triggers in `commands/manage.md` step 2 (the no-graph-row-for-the-active-milestone branch and the every-criterion-`done` branch) compare `retro.lastRun`, a date, with the date the last row reached `integrated`. A retro and a close on the same day never trigger, and the pass has no deterministic answer to defer to; the pinned window end `retro.sha` (written by `scripts/retro-gather.sh record`) gives an exact test and is unused.
- Separately, `scripts/retro-gather.sh` (`checkpoint_window`) accepts only `lastRun` and `sha` in `retro`, so a checkpoint written earlier as `{lastRun, stateSha}` makes every `gather` exit 1.
- No test caught it: the retro-gather tests cover the window and `record` only; the trigger and clearing are prose.

Docs: `commands/manage.md` Mode `next` step 2 and Handoffs, `pipelines/retro.md` step 4, `docs/guide.md` Learning

## Scope

The decision moves into a script that both the trigger and the clearing call, so the two cannot disagree.

- `scripts/retro-gather.sh`: add subcommand `due <PROJECT_DIR> <milestone id>`, with the contract in the header and USAGE. It reads the project's `checkpoint.json` `retro` (same reader as `gather`) and the state repo's history of `projects/<slug>/TASK-GRAPH.md` (the git root of `<PROJECT_DIR>`, `git log -p`, so rows later archived still count). It finds the newest state-branch commit that set a row with `milestone=<id>` to `integrated`, and prints exactly one line, exit 0:
  - `due: yes ...` when `retro.sha` resolves and that commit is not an ancestor of `retro.sha` or equal to it (reason after the colon);
  - `due: no ...` when that commit is an ancestor of, or equal to, `retro.sha`, and when the milestone has no row that reached `integrated` in the history;
  - with no `retro.sha` (missing checkpoint, missing or empty `retro`) the fallback is the date rule: `yes` when `retro.lastRun` is absent or earlier than that commit's date, else `no`; the reason says the date fallback was used.
  - Exit 1 with a stderr reason for a `retro` the reader rejects, or a `retro.sha` that does not resolve in the state repo; exit 2 for usage errors. The manager treats a non-zero exit as "not decided", never as `no`.
- `scripts/retro-gather.sh` legacy key: `checkpoint_window` (and so `gather` and `due`) accepts `stateSha` as an alias of `sha`; when both are present `sha` wins. Any other unknown key is still rejected. `record` writes `sha` and removes `stateSha`, keeping every other key. This is a reader alias, not a format change, so no migration. Update the header's accepted-forms text.
- `commands/manage.md`, Mode `next` step 2: both retro branches (the one with no graph row for the active milestone while the previous milestone's retro is due, and the one where every criterion is `done`) replace the "`retro.lastRun` predates ..." wording with a call to `retro-gather.sh due` for the relevant milestone (the previous one for the first branch, the active one for the second) and pick `retro` on `due: yes`; a non-zero exit stops the pass with the script's message under Needs you instead of falling through to "Next milestone". The call follows the Plugin script calls shape.
- `commands/manage.md`, Handoffs: the retro handoff names its milestone id, and is cleared only when `retro-gather.sh due` for that milestone prints `due: no` (or on an owner answer). The retro having run, or a `retro.lastRun` existing, is never the test. The `stateVersion`-is-current example is unchanged. A non-zero exit keeps the handoff.
- Docs made untrue: search `commands/`, `agents/`, `pipelines/`, `references/`, `docs/`, `README.md` for `lastRun`, "retro ran", "predates", and the retro trigger. `commands/manage.md` has the two trigger sentences and the clearing sentence; `pipelines/milestone.md` (the close paragraph) and `commands/manage.md` Mode `drive` (the "milestone does not start before the retro" statements) must still agree with the new trigger; `pipelines/retro.md` step 4 and `docs/guide.md` state what `record` writes and the window, and mention `stateSha` nowhere. Scope names the statements; the implementer rewrites them.
- Tests: new cases in `tests/acceptance/test_retro_gather.py` on its scratch state repo. Existing tests that pin the checkpoint reader's rejected keys (examples: the "unknown key" row, which uses `at`) keep their assertions; any test of `record`'s written keys gets the removal of `stateSha` as a new case, not a changed assertion.

**Out of scope:** changing the retro window or `gather` collectors; the retro agent; migrating checkpoints (the alias covers old ones); any other pick in `next`; `scripts/next.sh` (its picks stay file-decidable without git history; the manager calls `due`).

## Diagrams

```mermaid
flowchart LR
  G[TASK-GRAPH.md history in state repo] -->|commit where milestone's last row became integrated| D[retro-gather.sh due]
  C[checkpoint.json retro.sha / lastRun / stateSha] -->|window end| D
  D -->|due: yes / no, exit 0| N[manage.md next step 2: retro trigger]
  D -->|due: yes / no, exit 0| H[manage.md Handoffs: clear retro handoff]
  R[retro-gather.sh record] -->|advances retro.sha| C
```

## Acceptance criteria

- [ ] `due` prints `due: yes` when the milestone's last row became `integrated` in a state commit after `retro.sha`, with the retro recorded on the same calendar date as that integration (a test with both commits dated the same day fails on the base's date comparison; it must not depend on today's date).
- [ ] After `record` advances `retro.sha` to a pin at or after that commit, `due` prints `due: no`; a test fails if the check compares dates instead of the commit order, and one case has `retro.sha` equal to the integration commit.
- [ ] A milestone with several rows uses its newest `integrated` transition: a test with one row integrated before `retro.sha` and a later row after it prints `yes`.
- [ ] Rows archived out of the current `TASK-GRAPH.md` still count (history is read, not the working file); a milestone with no row that ever reached `integrated` prints `due: no`.
- [ ] With no `retro.sha` the date fallback applies and the line says so; a missing checkpoint and an empty `retro` are covered.
- [ ] `retro: {lastRun, stateSha}` no longer makes `gather` or `due` exit 1 and is used as the window start; with both `sha` and `stateSha` present `sha` wins; another unknown key still exits 1 naming it; after `record` the checkpoint holds `sha` and no `stateSha`, with other keys kept.
- [ ] A `retro.sha` that does not resolve exits 1 with the reason on stderr and no `due:` line on stdout.
- [ ] Prose, scenario: a drive pass with every criterion `done`, the last row integrated after `retro.sha`, and an open retro handoff. The corrected `next` step 2 and Handoffs prose keep the handoff and pick `retro`, never "Next milestone"; after `record` moves `retro.sha` past the integration the same prose deletes the handoff and reaches "Next milestone". The base prose deletes the handoff whenever any `retro.lastRun` exists. The implementer's report quotes the base prose (file and base SHA) and the changed prose; review treats a missing record as a `test` finding.
- [ ] Every statement of the retro trigger and of when the handoff clears (manage.md step 2 both branches, Handoffs, the milestone-close statements in `commands/manage.md` Mode `drive` and `pipelines/milestone.md`, `pipelines/retro.md` step 4, `docs/guide.md`) gives the same rule, so a reader loading one reaches the same outcome.
- [ ] Pre-existing retro-gather tests keep their assertions.
- [ ] No INVARIANTS.md regressions

## Open questions

none

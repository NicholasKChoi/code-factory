# ENG-195: Decide "retro due" and retro-handoff clearing by a script that compares the state branch, not dates

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: high
- **Risk**: high
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: `git log` over `projects/<slug>/TASK-GRAPH.md` in the state repo lists every commit reachable from `HEAD` that changed the file, and `git show <commit>:<path>` / `<commit>^1` give its version and its first parent's; `git merge-base --is-ancestor` orders two state-branch commits (the tests run real git in a scratch state repo, so all are exercised for real)
- **LOC estimate**: 190 (`scripts/retro-gather.sh`: the `due` subcommand with the per-commit graph-table compare ~110, the `handoff` subcommand ~25, the `stateSha` alias in `checkpoint_window` and `record` ~10; `commands/manage.md` step 2, Handoffs, Mode `drive`, and Mode `status` ~30; header and docs ~15)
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

Docs: `commands/manage.md` Mode `next`, Mode `drive` (Handoffs), Mode `status`; `pipelines/milestone.md` delivery and close; `pipelines/retro.md` step 4; `pipelines/discovery.md`; `docs/guide.md` Pipelines, Answering questions from Discord

## Scope

The decision, and the keep-or-clear mapping for the retro handoff, move into a script that the trigger, the clearing, and `status` call, so they cannot disagree. No date is compared anywhere in the decision.

- `scripts/retro-gather.sh`: add subcommand `due <PROJECT_DIR> <milestone id>`, with the contract in the header and USAGE. It reads the project's `checkpoint.json` `retro` (same reader as `gather`, `checkpoint_window`) and the history of `projects/<slug>/TASK-GRAPH.md` in the state repo (the git root of `<PROJECT_DIR>`, `<slug>` its directory name), so rows later archived out of the file still count.
  - **Rows**: a version of the file is parsed by its table's header row, locating the `id`, `milestone`, and `status` cells by header name, never by column index (separator rows skipped; a version with no table holding those three headers has no rows). Reformatting, realigning, or reordering rows changes nothing.
  - **Transition**: a commit reachable from the state repo's `HEAD` that changed the file, at which a row with `milestone=<id>` has status `integrated` while at the commit's first parent the row with that `id` is absent or has another status (a root commit, or a parent without the file, has no rows). A row that leaves `integrated` and returns makes a new transition. The working-tree file counts as one more version after `HEAD`: a row integrated there and not at `HEAD` is a transition that no `retro.sha` covers.
  - **Answer**, one stdout line, exit 0, the reason after the token:
    - `due: yes ...` when `retro.sha` resolves and any transition of the milestone is neither equal to `retro.sha` nor an ancestor of it (so "newest" needs no ordering rule: every transition must be covered);
    - `due: no ...` when every transition is equal to or an ancestor of `retro.sha`, and when the milestone has no transition at all;
    - with no `retro.sha` (a missing checkpoint, a missing or empty `retro`; the reader rejects every other form, including `lastRun` without `sha`): `due: yes` when the milestone has a transition, else `due: no`, the reason saying no retro was recorded.
  - Exit 1 with a stderr reason and no `due:` line for a `retro` the reader rejects, a `retro.sha` that does not resolve to a commit in the state repo, or a state repo that cannot be read; exit 2 for usage errors (wrong argument count, a `PROJECT_DIR` that is not a directory). Its callers treat any non-zero exit as "not decided", never as `no`.
- `scripts/retro-gather.sh`: add subcommand `handoff <PROJECT_DIR> <blocks value>`, contract in the header and USAGE, which maps `due` onto the retro handoff. `<blocks value>` is the item's `blocks` field verbatim (the `blocks` column `board.py list` prints, which `board.py` glosses to `<id> (<title>)`; may be empty). It prints one stdout line, exit 0:
  - `handoff: clear ...` only when the value names exactly one milestone id (bare or glossed) and `due` for it answers `no`;
  - `handoff: keep ...` when `due` answers `yes`, when the `due` decision would exit 1 (its reason in the line), and when the value names no milestone id or more than one (a handoff filed before this change; the reason says the owner answers it).
  - Exit 2 for usage errors. Both subcommands are already covered by the `allow.sh` rule `Bash(bash $scripts/retro-gather.sh *)`, so no allow change.
- `scripts/retro-gather.sh` legacy key: `checkpoint_window` (and so `gather`, `due`, and `handoff`) accepts `stateSha` as an alias of `sha`; when both are present `sha` wins. Any other unknown key is still rejected, and `lastRun` without `sha` or `stateSha` still exits 1 naming `retro.sha`. `record` writes `sha` and removes `stateSha`, keeping every other key. This is a reader alias, not a format change, so no migration. Update the header's accepted-forms text.
- `commands/manage.md`, Mode `next` step 2: both retro branches (no graph row for the active milestone while the previous milestone's retro is due; every criterion `done`) replace the "`retro.lastRun` predates ..." wording with a call to `retro-gather.sh due` for the relevant milestone (the previous one for the first branch, the active one for the second) and pick `retro` on `due: yes`; a non-zero exit (or a denied call) stops the pass with the script's message under Needs you instead of falling through to "Next milestone". The call follows the Plugin script calls shape and states the line forms and exits.
- `commands/manage.md`, Mode `drive` Handoffs: the retro handoff (a terminal `retro` pick) is filed with `blocks=<milestone id>`, the milestone whose `due` answered `yes`. Its clearing runs `retro-gather.sh handoff` with the item's `blocks` value and deletes the item only on a `handoff: clear` line (or on an owner answer); any other line, a non-zero exit, or a denied call keeps it. The retro having run, or a `retro.lastRun` existing, is never the test. The `stateVersion`-is-current example is unchanged.
- `commands/manage.md`, Mode `status`: "retro due" reports the `due` line for the active milestone (for the previous milestone when the active one has no graph row), and on a non-zero exit says the answer is unknown with the script's reason. Status stays read-only (`due` writes nothing).
- Docs made untrue: each statement below says or implies "the retro has run" or "the retro is due" without the `due` rule, and is rewritten to agree with it; Scope names the statements, the implementer rewrites them:
  - `commands/manage.md` Mode `next` step 2, both retro branches, and the Handoffs clearing sentence ("the retro ran");
  - `commands/manage.md` Mode `drive`: the terminal-picks table row for `retro` ("the previous one's retro is due"), the paragraph after the table ("the next milestone does not start before the retro"), and Open-PR pass step 7 ("The next milestone still does not start before the retro");
  - `commands/manage.md` Mode `status`: "retro due" in the listing;
  - `pipelines/milestone.md` delivery and close: "Once the retro has run, `next` starts the next milestone";
  - `pipelines/discovery.md`: a `(milestone)` item starts the next milestone "once the last one has closed and its retro has run";
  - `docs/guide.md` Pipelines ("once the last one has closed and its retro has run") and Answering questions from Discord ("When the last milestone has closed and its retro has run");
  - `pipelines/retro.md` step 4: what `record` writes and the window it advances; it and `docs/guide.md` mention `stateSha` nowhere (only the script header names the alias).
- Tests: new cases in `tests/acceptance/test_retro_gather.py` on its scratch state repo (`RetroCase`). Existing tests keep their assertions: the reader's rejected-forms rows (examples: the "unknown key" row with `at`, the "lastRun without sha" row) stay valid; `test_record_writes_the_gather_pin_after_a_later_state_commit` pins the whole checkpoint, so the `stateSha` removal is a new case, not a changed assertion; the usage-error rows keep exit 2. `tests/acceptance/test_run_pass.py` writes a `{lastRun, sha}` checkpoint and is unaffected.

**Out of scope:** changing the retro window or `gather` collectors; the retro agent; migrating checkpoints (the alias covers old ones); any other pick in `next`; `scripts/next.sh` (its picks stay file-decidable without git history; the manager calls `due`); identifying which board item is the retro handoff (the manager filed it).

## Diagrams

```mermaid
flowchart LR
  G[TASK-GRAPH.md history and working file in state repo] -->|commits where a milestone row became integrated| D[retro-gather.sh due]
  C[checkpoint.json retro.sha / stateSha] -->|window end| D
  D -->|due: yes / no, exit 0; exit 1 undecided| N[manage.md next step 2: retro trigger]
  D -->|due: yes / no| S[manage.md status: retro due]
  B[QUESTIONS.md retro handoff blocks value] -->|milestone id| H[retro-gather.sh handoff]
  D -->|yes, no, or undecided| H
  H -->|handoff: keep / clear| M[manage.md Handoffs: delete only on clear]
  R[retro-gather.sh record] -->|advances retro.sha, drops stateSha| C
```

## Acceptance criteria

- [ ] `due` prints `due: yes` when the milestone's row became `integrated` in a state commit after `retro.sha`, with the retro recorded on the same calendar date as that integration (a test with both commits dated the same day fails on the base's date comparison; it must not depend on today's date).
- [ ] After `record` advances `retro.sha` to a pin at or after that commit, `due` prints `due: no`; a test fails if the check compares dates instead of the commit order, and one case has `retro.sha` equal to the integration commit.
- [ ] (respec 1) A milestone with several rows is due while any of its transitions is not covered by `retro.sha`: a test with one row integrated before `retro.sha` and a later row after it prints `yes`, and a test with a row integrated before `retro.sha`, reopened, and re-integrated after it prints `yes`.
- [ ] (respec 1) A commit that only reformats the graph (realigned cells, reordered rows, a moved column) after `retro.sha` is not a transition: a test with an integrated row covered by `retro.sha` and a later reformat-only commit prints `no`, and fails if the cells are located by column index or added `integrated` diff lines are counted.
- [ ] (respec 1) A row integrated in the working-tree graph but not at `HEAD` makes `due` print `yes` even when `retro.sha` is `HEAD`.
- [ ] Rows archived out of the current `TASK-GRAPH.md` still count (history is read, not the working file alone); a milestone with no row that ever reached `integrated` prints `due: no`.
- [ ] (respec 1) With no `retro.sha` (a missing checkpoint, an empty `retro`), `due` prints `yes` when the milestone has a transition and `no` when it has none, and the line says no retro was recorded; a `retro` of `lastRun` alone still exits 1 naming `retro.sha`.
- [ ] `retro: {lastRun, stateSha}` no longer makes `gather` or `due` exit 1 and is used as the window start; with both `sha` and `stateSha` present `sha` wins; another unknown key still exits 1 naming it; after `record` the checkpoint holds `sha` and no `stateSha`, with other keys kept.
- [ ] A `retro.sha` that does not resolve exits 1 with the reason on stderr and no `due:` line on stdout.
- [ ] (respec 1) `handoff` maps the decision onto the handoff, tested on the script: `due` `yes` gives `handoff: keep`; `due` `no` gives `handoff: clear`, also for a glossed `<id> (<title>)` value; a `retro.sha` that does not resolve gives `handoff: keep` with exit 0 (a test fails if an undecided `due` clears); an empty value, or one naming no milestone id, gives `handoff: keep` without reading the graph's answer (a test with a `due: no` state fails if it clears).
- [ ] (respec 1) Prose, scenario: a drive pass with every criterion `done`, the last row integrated after `retro.sha`, and an open retro handoff with `blocks` naming that milestone. The corrected `next` step 2 picks `retro`, never "Next milestone", and the Handoffs prose runs `handoff` and keeps the item; after `record` moves `retro.sha` past the integration, `handoff` prints `clear`, the item is deleted, and `next` reaches "Next milestone". A `due` or `handoff` call that exits non-zero or is denied keeps the handoff and stops the pass under Needs you. The base prose deletes the handoff whenever any `retro.lastRun` exists. The implementer's report quotes the base prose (file and base SHA) and the changed prose; review treats a missing record as a `test` finding.
- [ ] (respec 1) Every statement Scope "Docs made untrue" lists (`commands/manage.md` Mode `next` step 2 both branches, Handoffs, the Mode `drive` table row, paragraph, and Open-PR pass step 7, Mode `status`; `pipelines/milestone.md` delivery and close; `pipelines/discovery.md`; `pipelines/retro.md` step 4; `docs/guide.md` Pipelines and Answering questions from Discord) gives the `due` rule, so a reader loading any one of them reaches the same outcome as the script.
- [ ] Pre-existing retro-gather tests keep their assertions.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-29

- Underspecified: the no-`sha` date fallback was unreachable (the reader rejects `lastRun` alone); "set a row to `integrated`" and "newest" were undefined against reformat and reopen commits; the handoff keep/clear wiring was prose only; five doc statements of the rule were not listed.
- Changed: the no-`sha` rule is transition-or-not with no date; a transition is defined per commit by header-named cells against the first parent, plus the working-tree file, and `yes` holds while any transition is uncovered; a new `handoff` subcommand owns keep/clear (keep on any undecided or legacy handoff) with tested cases; the retro handoff carries its milestone in `blocks`; Mode `status`, Mode `drive` sites, `pipelines/discovery.md`, and both `docs/guide.md` sites joined Scope and the same-rule criterion.
- Branch work: none exists yet (the ticket was in `needs_spec` before implementation).

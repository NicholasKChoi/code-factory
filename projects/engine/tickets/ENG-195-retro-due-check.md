# ENG-195: Decide "retro due" and retro-handoff clearing by a script that compares the state branch, not dates

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: high
- **Risk**: high
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable; State upgrades are never skipped; No owner answer is lost
- **Unverified assumptions**: `git log` over `projects/<slug>/TASK-GRAPH.md` in the state repo lists every commit reachable from `HEAD` that changed the file, and `git show <commit>:<path>` / `<commit>^1` give its version and its first parent's; `git merge-base --is-ancestor` orders two state-branch commits (the tests run real git in a scratch state repo, so all are exercised for real)
- **LOC estimate**: 315 (`scripts/retro-gather.sh`: the `due` subcommand with the per-commit graph-table compare ~110, the `trigger` subcommand (active and previous milestone, criteria and graph rows by header name) ~60, the `handoff` subcommand reading the board item ~30, the `stateSha` alias in `checkpoint_window` and `record` ~10; `commands/manage.md` step 2, Handoffs, Mode `drive`, and Mode `status` ~35; the board migration ~45; header, template line, and docs ~25)
- **Depends on**: ENG-180
- **On merge**: none
- **Source**: GitHub issue #259

## Context

A drive cleared the milestone-close retro handoff while the retro was still due, then picked the next milestone, so a milestone closed with no retro covering it. `commands/manage.md` Mode `next` step 2 triggers `retro` when `retro.lastRun` "predates" the last row reaching `integrated`, and the Handoffs paragraph clears a handoff "once its condition clears (the retro ran ...)"; neither is checkable, so two passes on one unchanged state disagreed.

### Cause

- Handoff clearing in `commands/manage.md` (Handoffs, last sentence): "the retro ran" is tied to nothing, and a pass read an older retro's `retro.lastRun` as proof, deleting the handoff for a retro that had not run. Nothing marks which board item is the retro handoff, so the rule cannot be applied to the right item either.
- Both retro triggers in `commands/manage.md` step 2 (the no-graph-row-for-the-active-milestone branch and the every-criterion-`done` branch) compare `retro.lastRun`, a date, with the date the last row reached `integrated`, and leave to the reader which milestone each branch checks. A retro and a close on the same day never trigger, and the pass has no deterministic answer to defer to; the pinned window end `retro.sha` (written by `scripts/retro-gather.sh record`) gives an exact test and is unused.
- Separately, `scripts/retro-gather.sh` (`checkpoint_window`) accepts only `lastRun` and `sha` in `retro`, so a checkpoint written earlier as `{lastRun, stateSha}` makes every `gather` exit 1.
- No test caught it: the retro-gather tests cover the window and `record` only; the trigger and clearing are prose.

Docs: `commands/manage.md` Mode `next`, Mode `drive` (Handoffs), Mode `status`; `pipelines/milestone.md` delivery and close; `pipelines/retro.md` step 4; `pipelines/discovery.md`; `docs/guide.md` Pipelines, Answering questions from Discord

## Scope

Every decision (which milestone a retro covers, whether it is due, which board item is the retro handoff, keep or clear) moves into `scripts/retro-gather.sh` subcommands that the trigger, the clearing, and `status` call; the prose only calls them and acts on their line. No date is compared anywhere in the decision.

- `scripts/retro-gather.sh`: add subcommand `due <PROJECT_DIR> <milestone id>`, with the contract in the header and USAGE. It reads the project's `checkpoint.json` `retro` (same reader as `gather`, `checkpoint_window`) and the history of `projects/<slug>/TASK-GRAPH.md` in the state repo (the git root of `<PROJECT_DIR>`, `<slug>` its directory name), so rows later archived out of the file still count.
  - **Rows**: a version of the file is parsed by its table's header row, locating the `id`, `milestone`, and `status` cells by header name, never by column index (separator rows skipped; a version with no table holding those three headers has no rows). Reformatting, realigning, or reordering rows changes nothing.
  - **Transition**: a commit reachable from the state repo's `HEAD` that changed the file, at which a row with `milestone=<id>` has status `integrated` while at the commit's first parent the row with that `id` is absent or has another status (a root commit, or a parent without the file, has no rows). A row that leaves `integrated` and returns makes a new transition. The working-tree file counts as one more version after `HEAD`: a row integrated there and not at `HEAD` is a transition that no `retro.sha` covers.
  - **Answer**, one stdout line, exit 0, the reason after the token:
    - `due: yes ...` when `retro.sha` resolves and any transition of the milestone is neither equal to `retro.sha` nor an ancestor of it (every transition must be covered, so no ordering of transitions is needed);
    - `due: no ...` when every transition is equal to or an ancestor of `retro.sha`, and when the milestone has no transition at all; the reason tells these two apart (the `handoff` subcommand below relies on the difference);
    - with no `retro.sha` (a missing checkpoint, a missing or empty `retro`; the reader rejects every other form, including `lastRun` without `sha`): `due: yes` when the milestone has a transition, else `due: no`, the reason saying no retro was recorded.
  - Exit 1 with a stderr reason and no `due:` line for a `retro` the reader rejects, a `retro.sha` that does not resolve to a commit in the state repo, or a state repo that cannot be read; exit 2 for usage errors (wrong argument count, a `PROJECT_DIR` that is not a directory). Its callers treat any non-zero exit as "not decided", never as `no`.
- (respec 2) `scripts/retro-gather.sh`: add subcommand `trigger <PROJECT_DIR>`, contract in the header and USAGE, which decides the two retro branches of `commands/manage.md` Mode `next` step 2 from the state files, including which milestone each checks:
  - **Active milestone**: the rule of Mode `next` step 1 (`checkpoint.json` `milestone.id` when it is a string; otherwise the first `MILESTONES.md` section with a criterion not `done`, a section with no filled criterion row counting as not done; otherwise the last section). Sections are the `## <id>: <title>` headings in the id form `board.py` `load_names` reads (`M` and digits). The **previous milestone** is the section just above the active one in `MILESTONES.md`.
  - **Criteria**: a section's exit-criteria table is the table in that section whose header row holds `id` and `status` cells, located by header name; a filled row has a non-empty `id` cell. "Every criterion `done`" means at least one filled row and every filled row's `status` is `done`.
  - **Cases**: `opening` when no row of the working `TASK-GRAPH.md` (header-named `milestone` cell) names the active milestone and the active milestone has a criterion not `done`: it checks the previous milestone, which must exist and have every criterion `done`. `closing` when every criterion of the active milestone is `done`: it checks the active milestone. The checked milestone's answer comes from the `due` rule above.
  - **Answer**, one stdout line, exit 0: `retro: yes <id> <opening|closing> <reason>` when the case holds and `due` for `<id>` answers `yes`; `retro: no <reason>` otherwise (no milestone section, neither case, no previous milestone, a previous milestone with a criterion not `done`, or `due` answering `no`), the reason naming the milestone it checked when there was one.
  - Exit 1 with a stderr reason and no `retro:` line when `due` for the checked milestone would exit 1, or a state file it reads (`checkpoint.json`, `MILESTONES.md`, `TASK-GRAPH.md`) cannot be read, or `milestone.id` names no section; exit 2 for usage errors. Callers treat a non-zero exit as "not decided", never as `no`.
- (respec 2) `scripts/retro-gather.sh`: add subcommand `handoff <PROJECT_DIR> <board item id>`, contract in the header and USAGE. It reads the item from `<PROJECT_DIR>/QUESTIONS.md` with the parser in `bot/board.py` (found from the scripts dir, as the pick script beside it finds it). The retro handoff is marked by an item field `retro: <milestone id>`, a bare id that `board.py` never glosses (it glosses only `blocks`); the `blocks` value is never parsed. (respec 3) It also performs the deletion: on a `clear` decision it deletes the item through `board.py <QUESTIONS.md> delete <id>` itself, and only then. It prints one stdout line, exit 0:
  - `handoff: clear ... deleted` (the line says the item was deleted, printed only after `board.py delete` succeeded) only when the item's `kind` is `handoff`, its `retro` value is exactly one id in the section id form above, and that milestone has at least one transition and every transition is covered by `retro.sha` (a `due: no` from "no transition" does not clear: a wrong id must not delete the item);
  - `handoff: keep ...` otherwise: no `retro` field (any other handoff, including one whose `blocks` names the same milestone, and a retro handoff filed before this change: the reason says the owner answers it), a `kind` other than `handoff`, a `retro` value that is not one milestone id, `due` answering `yes`, a milestone with no transition, and a `due` decision that would exit 1 (its reason in the line).
  - (respec 3) Every `keep` line and every non-zero exit leaves `QUESTIONS.md` byte-identical; `board.py` is called for `delete` on the `clear` path only. Exit 1 with a stderr reason and no `handoff:` line when the board or the item cannot be read (nothing to delete), or when `board.py delete` fails (the board is unchanged); exit 2 for usage errors. Every subcommand is already covered by the existing allow rule `Bash(bash $scripts/retro-gather.sh *)`, so no allow change.
- (respec 2) `templates/QUESTIONS.md` item shape: add the optional `retro: <milestone id>` field line, saying the manager sets it only on the milestone-close retro handoff and it is not glossed. `bot/board.py` is not changed: it already keeps a field it does not list in `FIELD_ORDER`, and the bot does not render it. The board format gains a field, so, as for the board's `followup` field in the ticket this one depends on:
  - a new migration in `migrations/` (`required: no`, `unattended: yes`, header contract per the upgrade command's Writing a migration section), numbered one above the highest in `migrations/` at the implementer's base (respec 3: this ticket depends on ENG-180, whose branch adds migration 013 while origin/main already holds 013 and 014; ENG-180 renumbers when it rebases, so number from whatever is on main at implement time, 015 or later, never 013), with `templates/REPO.md` `stateVersion` set to that number: for each `projects/*/QUESTIONS.md` whose item-shape block lacks a `retro:` line, insert the template's line at the template's position in the block; a board without the shape block, or with the line, is left byte-identical; idempotent; exits 0 and says what it did per project. Existing items and the `next:` line are never touched. Re-check the number at every rebase and renumber the file, `stateVersion`, and the test that names the migration path together.
  - a new `tests/acceptance/test_<slug>_migration.py` on the pattern of the existing migration tests there (example: `test_required_checks_migration.py`).
- `scripts/retro-gather.sh` legacy key: `checkpoint_window` (and so `gather`, `due`, `trigger`, and `handoff`) accepts `stateSha` as an alias of `sha`; when both are present `sha` wins. Any other unknown key is still rejected, and `lastRun` without `sha` or `stateSha` still exits 1 naming `retro.sha`. `record` writes `sha` and removes `stateSha`, keeping every other key. This is a reader alias, not a format change, so no migration. Update the header's accepted-forms text.
- (respec 2) `commands/manage.md`, Mode `next` step 2: the step calls `retro-gather.sh trigger` once, after the "No active milestone" rule, and both retro branches act on its line instead of the "`retro.lastRun` predates ..." wording: the no-graph-row branch picks `retro` on `retro: yes <id> opening`, else `milestone <id>` from stage 0; the every-criterion-`done` branch picks `retro` on `retro: yes <id> closing`. The prose names no milestone for either branch (the line carries it). (respec 3) The prose relies on this tested script contract: `trigger` exits non-zero and prints no `retro:` line when undecided. The prose says only "a non-zero exit stops the pass" (a denied call counts), with the script's message under Needs you, never falling to "Next milestone". The call follows the Plugin script calls shape and states the line forms and exits.
- (respec 2) `commands/manage.md`, Mode `drive` Handoffs: the retro handoff (a terminal `retro` pick) is filed with `blocks=<id>` and `retro=<id>`, `<id>` the milestone token of the `retro: yes` line. (respec 3) For each handoff item with a `retro` field the manager calls `retro-gather.sh handoff` and acts on nothing else: the script deletes the item itself, so the prose has no delete rule and never runs `board.py delete` for a retro handoff (an owner answer still routes as before). A non-zero exit stops the pass. The retro having run, or a `retro.lastRun` existing, is never the test. The `stateVersion`-is-current example is unchanged.
- (respec 2) `commands/manage.md`, Mode `status`: "retro due" reports the `trigger` line, and on a non-zero exit says the answer is unknown with the script's reason. Status stays read-only (`trigger` and `due` write nothing).
- Docs made untrue: each statement below says or implies "the retro has run" or "the retro is due" without the script's rule, and is rewritten to agree with it; Scope names the statements, the implementer rewrites them:
  - `commands/manage.md` Mode `next` step 2, both retro branches, and the Handoffs clearing sentence ("the retro ran");
  - `commands/manage.md` Mode `drive`: the terminal-picks table row for `retro` ("the previous one's retro is due"), the paragraph after the table ("the next milestone does not start before the retro"), and Open-PR pass step 7 ("The next milestone still does not start before the retro");
  - `commands/manage.md` Mode `status`: "retro due" in the listing;
  - `pipelines/milestone.md` delivery and close: "Once the retro has run, `next` starts the next milestone";
  - `pipelines/discovery.md`: a `(milestone)` item starts the next milestone "once the last one has closed and its retro has run";
  - `docs/guide.md` Pipelines ("once the last one has closed and its retro has run") and Answering questions from Discord ("When the last milestone has closed and its retro has run");
  - `pipelines/retro.md` step 4: what `record` writes and the window it advances; no doc outside the script header names the `stateSha` alias.
  - `templates/QUESTIONS.md` Handoffs rule: it says a `handoff` item asks for a retro without the `retro` field the clearing reads.
  - (respec 2) `docs/guide.md` Files behind the boxes, the `NEXT` row: it lists `next.sh` as the only script Mode `next` calls, and no row names the manager's `retro-gather.sh` `trigger` and `handoff` calls.
- Tests: new cases in `tests/acceptance/test_retro_gather.py` on its scratch state repo (`RetroCase`), with a `MILESTONES.md` and a `QUESTIONS.md` in the scratch project where a case needs them. Existing tests keep their assertions: the reader's rejected-forms rows (examples: the "unknown key" row with `at`, the "lastRun without sha" row) stay valid; `test_record_writes_the_gather_pin_after_a_later_state_commit` pins the whole checkpoint, so the `stateSha` removal is a new case, not a changed assertion; the usage-error rows keep exit 2. `tests/acceptance/test_run_pass.py` writes a `{lastRun, sha}` checkpoint and is unaffected. The bot unit tests that load `templates/QUESTIONS.md` parse it as a board with no items and compare its re-render; the new line sits in the indented shape block, which holds no `## Q<n>:` heading, so they keep their assertions.

**Out of scope:** changing the retro window or `gather` collectors; the retro agent; migrating checkpoints (the alias covers old ones); any other pick in `next`; `scripts/next.sh` (its picks stay file-decidable without git history; the manager calls `trigger`); `bot/board.py` (read only; it already keeps the `retro` field); the order of the step 2 rules around the two retro branches.

## Diagrams

```mermaid
flowchart LR
  G[TASK-GRAPH.md history and working file in state repo] -->|commits where a milestone row became integrated| D[retro-gather.sh due]
  C[checkpoint.json retro.sha / stateSha] -->|window end| D
  MS[MILESTONES.md sections and criteria, checkpoint milestone.id] -->|active and previous milestone| T[retro-gather.sh trigger]
  G -->|working rows of the active milestone| T
  D -->|yes / no / undecided for the checked id| T
  T -->|retro: yes id opening or closing / no, exit 0; exit 1 undecided| N[manage.md next step 2: retro pick]
  T -->|retro line| S[manage.md status: retro due]
  N -->|file handoff with blocks=id and retro=id| B[QUESTIONS.md retro handoff]
  B -->|item kind and retro field| H[retro-gather.sh handoff]
  D -->|transitions all covered, none, or undecided| H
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
- [ ] (respec 2) `trigger` checks the previous milestone in the `opening` case and the active one in the `closing` case, tested on the script: with the active milestone having no graph row and a criterion not `done`, and the previous milestone (every criterion `done`) having an uncovered transition, it prints `retro: yes` naming the previous milestone and `opening` (a test fails if it checks the active milestone); with every criterion of the active milestone `done`, an uncovered transition of the active milestone, and every transition of the previous milestone covered, it prints `retro: yes` naming the active milestone and `closing` (a test fails if it checks the previous one).
- [ ] (respec 2) `trigger` takes the active milestone from `checkpoint.json` `milestone.id` over the first-section-not-`done` rule: a test where they differ fails if the section rule wins. A previous milestone with a criterion not `done`, and an active milestone with no previous section, give `retro: no` in the `opening` case.
- [ ] (respec 2) An undecided `trigger` never says `no`: with a `retro.sha` that does not resolve and a state where a case holds, `trigger` exits 1 with the reason on stderr and stdout holds no `retro:` line (a test fails if it prints `retro: no`).
- [ ] (respec 2) `handoff` keys on the item's `retro` field, tested on the script with a `QUESTIONS.md`: a retro handoff (`kind: handoff`, `retro: <id>`) gives `handoff: keep` while `due` for that id is `yes` and `handoff: clear` once every transition is covered; a handoff with no `retro` field whose `blocks` names the same milestone gives `keep` in that same covered state (a test fails if it clears); a retro handoff whose `blocks` gloss holds a comma (`<id> (<title with a comma>)`) or names a second milestone id (`<id> (<title naming another M<n>>)`) still gives `clear` in the covered state; a `retro` field naming a milestone with no transition gives `keep`; a `retro.sha` that does not resolve gives `handoff: keep` with exit 0 (a test fails if an undecided `due` clears); an item id not on the board exits 1 with no `handoff:` line.
- [ ] (respec 3) `handoff` deletes only on `clear`, tested on the board file: after `clear` the item is absent from `QUESTIONS.md` and every other item and the `next:` line are unchanged, and the line says it was deleted; `QUESTIONS.md` is byte-identical after each `keep` case (no `retro` field with the same `blocks`, a `kind` other than `handoff`, a `retro` value that is not one id, `due` answering `yes`, a milestone with no transition, an unresolvable `retro.sha`) and after each exit 1 (item not on the board, unreadable board, a failing `board.py delete`). A test fails if any `keep` or error path deletes or rewrites the board.
- [ ] (respec 3) `trigger` exits non-zero with no `retro:` line when undecided (the contract the prose's stop relies on); this is the undecided-`trigger` criterion above and the prose adds no stop rule beyond a non-zero exit.
- [ ] (respec 2) Prose, scenario: a drive pass with every criterion `done`, the last row integrated after `retro.sha`, and an open retro handoff for that milestone. The corrected `next` step 2 runs `trigger` and picks `retro` on its `closing` line, never "Next milestone"; Handoffs files the retro handoff with the `retro` field from that line, runs `handoff` for it, and keeps it; after `record` moves `retro.sha` past the integration, `handoff` prints `clear`, the item is deleted, and `trigger` no longer picks `retro`. (respec 3) A non-zero exit or denied call of `trigger` or `handoff` stops the pass under Needs you; the deletion itself is covered by the `handoff` board-file criterion above, not by this prose. The changed prose calls the scripts and acts on their lines, choosing no milestone id and no keep-or-clear itself, and contains no delete rule for the retro handoff. The base prose deletes the handoff whenever any `retro.lastRun` exists. The implementer's report quotes the base prose (file and base SHA) and the changed prose; review treats a missing record as a `test` finding.
- [ ] (respec 2) Every statement Scope "Docs made untrue" lists (`commands/manage.md` Mode `next` step 2 both branches, Handoffs, the Mode `drive` table row, paragraph, and Open-PR pass step 7, Mode `status`; `pipelines/milestone.md` delivery and close; `pipelines/discovery.md`; `pipelines/retro.md` step 4; `docs/guide.md` Pipelines and Answering questions from Discord; `templates/QUESTIONS.md` item shape and Handoffs rule; the `docs/guide.md` `NEXT` row) gives the script's rule, so a reader loading any one of them reaches the same outcome as the script.
- [ ] (respec 2) The board migration inserts the template's `retro:` line into a board's item-shape block that lacks it, leaves a board that has it, and a board with no shape block, byte-identical, and a second run changes nothing; a test covers each case, and `templates/REPO.md` `stateVersion` equals the migration's number.
- [ ] Pre-existing retro-gather and bot unit tests keep their assertions.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-29

- Underspecified: the no-`sha` date fallback was unreachable (the reader rejects `lastRun` alone); "set a row to `integrated`" and "newest" were undefined against reformat and reopen commits; the handoff keep/clear wiring was prose only; five doc statements of the rule were not listed.
- Changed: the no-`sha` rule is transition-or-not with no date; a transition is defined per commit by header-named cells against the first parent, plus the working-tree file, and `yes` holds while any transition is uncovered; a new `handoff` subcommand owns keep/clear (keep on any undecided or legacy handoff) with tested cases; the retro handoff carries its milestone in `blocks`; Mode `status`, Mode `drive` sites, `pipelines/discovery.md`, and both `docs/guide.md` sites joined Scope and the same-rule criterion.
- Branch work: none exists yet (the ticket was in `needs_spec` before implementation).

## Re-spec 2 - 2026-11-29

- Underspecified: `handoff` took any `blocks` value, so a non-retro handoff naming the milestone would be deleted, and its milestone-id extraction from a glossed value was undefined; which milestone each `next` branch checks, and the stop on an undecided answer, stayed prose with a review-only criterion.
- Changed: the retro handoff is marked by a bare `retro: <id>` item field (template line plus a board migration, after the board-field ticket it now depends on) that `handoff <PROJECT_DIR> <item id>` reads, never parsing `blocks`, and it clears only with at least one covered transition; a new `trigger` subcommand computes the active and previous milestone and the `opening`/`closing` case and prints the id it checked, with tests for the previous-vs-active choice and an undecided exit; the prose criterion reduces to calling the scripts.
- Branch work: none exists yet (the ticket was in `needs_spec` before implementation).

## Re-spec 3 - 2026-11-29

- Underspecified: the board-item deletion and the stop on a non-zero `trigger` were prose only, untested at a high-risk hotspot; the migration number was left open against ENG-180's stale 013.
- Changed: `retro-gather.sh handoff` deletes the item via `board.py delete` itself, only on `clear`, with tests on the board file after `clear`, every `keep`, and exit 1; the prose only calls it and stops on a non-zero exit, relying on the tested `trigger` contract; the migration number follows main at implement time (015+).
- Existing branch work: none (not started).

## Rework 1 - 2026-11-30 (review)

### Findings
- commands/manage.md:1369-1370: says an answered retro handoff is not deleted, contradicting manage.md:1384 and Question board (every answered item is deleted after routing).
- commands/manage.md:1382-1384: "the script is the only deleter" conflicts with the answer-route delete the paragraph keeps.
- tests/acceptance/test_board_retro_migration.py:85: asserts template stateVersion equals 16; breaks at the next bump.

### Required fixes
- [x] commands/manage.md:1369 - (text) replace "On an answer, or once its condition clears (`stateVersion` is current), delete it; the retro handoff is the exception below." with: "On an answer, or once its condition clears (`stateVersion` is current), delete it; for a retro handoff the condition is the exception below."
- [x] commands/manage.md:1382 - (text) replace "The script is the only deleter of a retro handoff: never `$B delete` it from this paragraph, and never take the retro having run, or a `retro.lastRun` existing, as its condition clearing. An owner answer on it still routes as any answer does (Question board)." with: "Until the owner answers it, the script is the only deleter of a retro handoff: never `$B delete` it from this paragraph or as an item that no longer applies (Question board), and never take the retro having run, or a `retro.lastRun` existing, as its condition clearing. An owner answer on it still routes, and the answered item is then deleted, as any answer is (Question board)."
- [x] tests/acceptance/test_board_retro_migration.py:85 - assert `assertGreaterEqual(<template stateVersion>, number)` as test_required_checks_migration.py:110 does, rename the test to `test_template_is_at_least_this_migration_and_it_is_listed_pending_one_below`, and update the Mutation checks row for :85. The `templates/REPO.md:9` `stateVersion: 15` break must still fail it (15 < 16).

## Rework 2 - 2026-11-30 (review, text)

### Findings
- templates/QUESTIONS.md:31-34: Handoffs rule says the manager keeps or clears the retro handoff only by `retro-gather.sh handoff`, contradicting lines 3-5 (every answered item is deleted after routing) and the corrected commands/manage.md.

### Required fixes
- [x] templates/QUESTIONS.md:31 - (text) replace "The handoff that asks for the milestone-close retro also carries `retro: <milestone id>`; the manager keeps or clears it only by `retro-gather.sh handoff`, which deletes it once every integration of that milestone is covered by the recorded retro." with: "The handoff that asks for the milestone-close retro also carries `retro: <milestone id>`; until the owner answers it, the manager keeps or clears it only by `retro-gather.sh handoff`, which deletes it once every integration of that milestone is covered by the recorded retro. An answer on it is routed and the item then deleted, as any answered item is."

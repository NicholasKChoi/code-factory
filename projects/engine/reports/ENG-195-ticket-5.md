# ENG-195 ticket report 5 (Re-spec 2)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-195-retro-due-check.md
Base: origin/main 691e43088038d38c81c72fc74ef5099cf7b87e2f (fetched). No scratch checkout made; read from origin/main by `git show`.

## Summary

"Decide 'retro due' and retro-handoff clearing by a script that compares the state branch, not dates". Bug, component scripts, Milestone none, Risk high, LOC 315 (was 190). Depends on ENG-180 (new). This re-spec folds in all three gaps from spec-gate report 4:

1. **Which item is the retro handoff.** The retro handoff now carries a bare `retro: <milestone id>` item field. `board.py` glosses only `blocks`, so this field stays a bare id. `handoff` now takes `<PROJECT_DIR> <board item id>`, reads the item from `QUESTIONS.md` with `bot/board.py`'s parser, and never parses `blocks`. It clears only when all of these hold: the item is `kind: handoff`, it has a valid `retro` id, and that milestone has at least one transition, all covered by `retro.sha`. A `due: no` that comes from "no transition" therefore cannot delete an item filed under a wrong id. A non-retro handoff whose `blocks` names the same milestone gives `keep`. The Out-of-scope line about identifying the item is gone.
2. **Untested hotspot in step 2.** A new `trigger <PROJECT_DIR>` subcommand decides the whole retro rule from the state files:
   - It finds the active milestone by the Mode `next` step 1 rule and the previous milestone from `MILESTONES.md` sections.
   - It reads criteria from header-named table cells and the active milestone's graph rows by header name.
   - It decides between the `opening` case (checks the previous milestone) and the `closing` case (checks the active one).
   - It prints `retro: yes <id> <opening|closing> ...` or `retro: no ...`. It exits 1 with no `retro:` line when undecided.

   Tests cover the previous-vs-active choice, `milestone.id` taking precedence, and that an undecided run never prints `retro: no`. The prose criterion now only asks that the prose call the scripts and act on their lines.
3. **Extracting the milestone id from a glossed value.** The rule for this is gone, because no id is parsed from `blocks` any more. As spec-gate asked, test rows check that a gloss holding a comma, or naming a second `M<n>`, still gives `clear`.

**Knock-on changes:**
- Adding a board field triggers the "State upgrades are never skipped" invariant. ENG-180 added its `followup` field with a migration, so this ticket follows the same pattern:
  - the template line;
  - a `required: no` / `unattended: yes` migration that inserts the line into each board's item-shape block;
  - the `stateVersion` bump;
  - a migration acceptance test, with a new criterion.
- `Depends on: ENG-180`, because both tickets edit the `templates/QUESTIONS.md` item shape and take the next migration number and `stateVersion`.
- The Invariants field gains "State upgrades are never skipped" and "No owner answer is lost". The second was suggested by spec-gate, since `handoff` deletes a board item.
- New doc site: the `docs/guide.md` `NEXT` row, which lists `next.sh` as Mode `next`'s only script.

Criteria: 18 total. Unchanged from Re-spec 1: the `due` cases, the alias, the unresolved sha. New or changed `(respec 2)`:
- `trigger` previous vs. active;
- `trigger` active milestone from `milestone.id`, plus the "no previous" and "previous not done" cases;
- `trigger` undecided means exit 1;
- `handoff` keyed on the `retro` field, covering non-retro keep, gloss rows, no-transition keep, unresolved keep, and missing-item exit 1;
- the reduced prose scenario;
- the docs-agree list;
- the migration;
- pre-existing tests keep their assertions.

Diagrams: one Mermaid flowchart across components (state files -> `due`/`trigger`/`handoff` -> manage.md next, status, Handoffs), updated for `trigger` and the `retro` field.

Open questions: none.

## Overlap and lint

ticket-lint `--graph --spec`: exit 0, no errors. These sibling-overlap warnings remain:
- `commands/manage.md` and `docs/guide.md` against ENG-184, 185, 186, 187, 193, 198 (also ENG-183 on guide.md). Both files are REPO.md `hubFiles`, whose conflicts the rebase agent resolves, so no dependency is added.
- `TASK-GRAPH.md` against ENG-185. This ticket only reads that state file (and its history); it is not a code-repo file either ticket edits.
- `templates/REPO.md` against ENG-197 and ENG-193. ENG-197 reads `stateVersion` in its new check script and edits nothing there. ENG-193 only names a bare `REPO.md`, so this is a match on the base name. This ticket bumps `stateVersion` after ENG-180 lands. If ENG-197's check merges first, it validates this ticket's numbering, which is intended.

I removed the earlier non-hub overlaps from Scope wording: `scripts/allow.sh`, `scripts/next.sh`, the bot test files, and `commands/upgrade.md`, which were named only as unchanged or as pointers. The `commands/upgrade.md` allow-rule entry ("without the retro-gather.sh rule the retro agent's gather call and the retro pipeline's record call each stop") stays true after this change, though incomplete. It is not in Scope, to avoid waiting on ENG-180/183/184/197/198/202.

Searches done (items 2, 11, 17): the `retro`/`handoff`/`retro-gather` statements in agents/, commands/, pipelines/, references/, docs/, README.md, and templates; the tests that load `templates/QUESTIONS.md` (bot `test_board.py`, `test_sync.py`, `test_discord.py`: they parse the template as an itemless board, so an indented shape line does not affect them); the `test_retro_gather.py` usage and reader rows; `bot/discord_transport.py` `render` (it does not show unknown fields); `board.py` `ordered` (it keeps unknown fields). Every site found is in Scope.

## Notes for the gate

- One prose copy remains: the manager copies `<id>` from the `retro: yes` line into `retro=<id>` when it files the handoff. `handoff`'s "at least one covered transition" rule limits the damage from a wrong copy to `keep`.
- During this run I wrote one ticket edit with a Python heredoc instead of Edit; the result is in the ticket as intended.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-195-retro-due-check.md
risk: high
questions: 0

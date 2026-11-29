# ENG-195 ticket report 3 (re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-195-retro-due-check.md
Base: origin/main 87de979. ticket-lint (`--graph`, `--spec /home/choin/git/code-factory origin/main`): no errors, no warnings.

## Summary

"Decide retro due and retro-handoff clearing by a script that compares the state branch, not dates". Bug, component scripts, Risk high, Milestone none, no dependencies, about 190 LOC (was 140). I folded in all four spec-gate-2 gaps:

1. **Date fallback (gap 1)**: the `lastRun` comparison is gone. With no `retro.sha` (missing checkpoint, missing or empty `retro`), `due` prints `yes` when the milestone has a transition and `no` when it has none, and the line says no retro was recorded. `lastRun` alone still exits 1 naming `retro.sha`, so the existing rejected-forms rows stand.
2. **Transition definition (gap 2)**:
   - Each version of the file is parsed by its header names `id`, `milestone` and `status`.
   - A transition is a commit at which a row of the milestone is `integrated` while at the commit's first parent that row is absent or has another status. A reopen followed by a re-integration makes a new transition.
   - The working-tree graph counts as one more version after HEAD. This is fail-safe for a row integrated but not yet committed.
   - Instead of a "newest" order, `yes` holds while any transition is not equal to `retro.sha` or an ancestor of it.
   - New criteria cover a reformat-only commit, a reopened and re-integrated row, and an integrated row that is not yet committed.
3. **Handoff wiring (gap 3, untested hotspot)**:
   - New subcommand `retro-gather.sh handoff <PROJECT_DIR> <blocks value>`. It prints `handoff: clear` only when the value names exactly one milestone id (bare or glossed) and `due` answers `no`.
   - It prints `handoff: keep` on `yes`, on an undecided `due` (exit 0 with the reason), and on a value naming no milestone id (a legacy handoff, which the owner answers). Exit 2 is for usage errors.
   - The retro handoff is now filed with `blocks=<milestone id>`. The Handoffs prose deletes the item only on `handoff: clear`; any other line, a non-zero exit, or a denied call keeps it.
   - A new criterion is backed by tests on the script for each outcome, including the rejected alternative (an undecided result or an unnamed milestone that clears).
   - The existing `allow.sh` rule `retro-gather.sh *` already covers the call.
4. **Docs (gap 4)**: Scope now lists every site and the same-rule criterion names them:
   - `commands/manage.md` in Mode `drive`: the table row, the paragraph after the table, and Open-PR pass step 7.
   - `commands/manage.md` Mode `status`: it now reports `due`'s line, read-only.
   - `pipelines/milestone.md` delivery and close.
   - `pipelines/discovery.md`. My own search found this one; spec-gate did not list it.
   - `docs/guide.md`: the Pipelines and Answering questions from Discord sites.

   The `Docs:` line is updated to match. I dropped `docs/guide.md` Learning from it because that section does not state the trigger.

The criteria cover: the same-day `yes`; `no` after `record`, including `sha` equal to the integration commit; several rows and a reopened row; a reformat-only commit; a row that is integrated but not yet committed; archived rows and no transition; no `sha`; the `stateSha` alias and `record` dropping it; a `sha` that does not resolve; the `handoff` mapping; the prose scenario; the docs agreeing on one rule; existing tests unchanged; no invariant regressions.

Searches run at the base:
- **Tests**: `test_retro_gather.py`. The rejected-forms rows, the record test and the usage rows all keep their assertions. `test_run_pass.py` uses `{lastRun, sha}` and is unaffected.
- **Docs and rule statements**: I searched `commands/`, `agents/`, `pipelines/`, `references/`, `docs/`, `README.md`, `scripts/next.sh` and `scripts/run-pass.py` for retro-due, retro-has-run, `lastRun` and predates. Every site found is in Scope. `agents/retro.md` states no window form and is unaffected; README has no match.

## Diagrams

I extended the flowchart:
- graph history and the working file, plus the checkpoint, feed `due`;
- `due` feeds `next` step 2 and `status`;
- the handoff's `blocks` value and `due` feed `handoff`, which tells Handoffs to keep or clear;
- `record` advances `retro.sha`.

## Open questions

none

## Overlap

None found with open tickets.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-195-retro-due-check.md
risk: high
questions: 0

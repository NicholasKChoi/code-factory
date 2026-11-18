# ENG-082: graph.sh refuses status=rework without a fresh Rework section

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Merging stays gated (Paths `scripts/**`; the change adds no gh call, so it only needs to leave that untouched)
- **Unverified assumptions**: none
- **LOC estimate**: 40 (`scripts/graph.sh` set path: ticket lookup and history-section check)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #75; discovery report `.claude/code-factory/discovery/standalone-2026-11-17-3.md` (the launch prompt's `reports/discovery/` path does not exist)

## Context

`commands/manage.md` "Rework in place" appends a `## Rework N` section to the ticket and only then sets the row to `rework`, but nothing enforces the order; the issue reports six skips in two manager sessions. A skipped section leaves the implementer's Required-fixes checklist and the rework history without data. Chore: no behavior the owner sees changes; the manager's own correct sequence is unchanged, and `scripts/graph.sh set` only gains a refusal for the wrong sequence. The guard goes in the script (`scripts/graph.sh` has no check tying `rework` to the ticket today), because a manage.md wording fix is what was already ignored.

## Scope

- `scripts/graph.sh`, `set` command: when the cells being set include `status=rework`, find the row's ticket file from its `ticket` column (path relative to the graph's directory, as TASK-GRAPH.md rows store it) and refuse (non-zero exit, message on stderr naming the id and what is missing, graph left unchanged) unless the ticket's last history section (the last `## Rework ...` or `## Re-spec ...` h2 heading) is either
  - a `## Rework N` section that still has at least one unticked Required-fix item, a line matching `^\s*- \[ \]` (the pattern `scripts/ticket-lint.py` uses for checklist items; indentation allowed) (the implementer ticks the boxes when it fixes them, so an unticked one marks a section no pass has handled), or
  - a `## Re-spec N` section (manage.md "Re-spec route" sets `rework` after a re-spec with no new Rework section, and that must keep working).
  A heading counts only outside fenced code blocks (``` or ~~~ fences): a `## Rework` or `## Re-spec` line inside a fence is not a history section, and an unticked box inside a fence is not an item. The heading match is the numbered form `## Rework N` / `## Re-spec N`; a bare `## Rework` does not count.
  Also refuse when the row has an empty `ticket` cell, the file does not exist, or the ticket has no history section at all. The check applies only to a `set` that writes `status=rework`; every other `set`, and `add`, `get`, `list`, `archive`, are unchanged, including a `set` of other columns on a row already in `rework`.
- Update the usage header of `scripts/graph.sh` to state the refusal.
- `commands/manage.md` "Rework in place" step 2 (and the babysit-mode ESCALATE sentence that says to "append a `## Rework`" bare, which conflicts with the guard's numbered heading match: reword it to the numbered form `## Rework N`; then grep `commands/` and `agents/` for any other instruction that appends a bare `## Rework`, and fix each; and the re-spec route's `set rework` sentence if it reads as unconditional): state that `graph.sh` refuses `rework` until the Rework section is appended, so step 1 must come first. Name the statement, not new wording.
- `tests/acceptance/test_graph.py`: cases for the guard (see criteria). Existing graph tests that set `status=rework` on a row with no ticket file (search found none today; check again) keep their assertions and add the ticket file in setup.
- `CHANGELOG.md` `## Unreleased`: one entry. No `REPO.md` field or state format changes, so no migration and no `stateVersion` bump.

**Out of scope:** `scripts/ticket-lint.py` (sibling ENG-083); validating the section's content or its N; counting `reworkCount`; guarding other statuses; any change to how the manager appends the section.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `graph.sh set <id> status=rework` succeeds and writes the row when the ticket's last history section is a Rework section with an unticked `- [ ]` item.
- [ ] It exits non-zero, names the id on stderr, and leaves TASK-GRAPH.md byte-identical when: the ticket has no Rework or Re-spec section; the last Rework section has every box ticked (the stale-section case: a skipped new section after an earlier rework); the `ticket` cell is empty; the ticket file is missing. A test fails if the stale-section case is accepted.
- [ ] It succeeds when the last history section is a Re-spec section, even when an earlier Rework section has every box ticked. A test fails if that sequence is refused.
- [ ] (respec 1) A `## Rework N` or `## Re-spec N` heading, or an unticked box, inside a fenced code block is ignored: a ticket whose only Rework section sits in a fence is refused, and a fenced `## Rework N` after a real ticked-out one does not make the ticket pass. An indented `  - [ ]` item counts as unticked. A test fails if a fenced heading is treated as a section.
- [ ] (respec 1) No instruction in `commands/` or `agents/` tells the manager to append a bare `## Rework` heading; each names the numbered form (doc wording scope only).
- [ ] Only the last history section decides: a ticked-out earlier Rework followed by an unticked later one passes, and an unticked earlier one followed by a ticked later one is refused.
- [ ] `set` of other columns on a row already `rework`, `set` to any other status, `add`, `list`, `get`, and `archive` behave as before with no ticket file present.
- [ ] The usage header and manage.md "Rework in place" no longer imply that setting `rework` works without the section.
- [ ] `commands.lint` and `commands.acceptance` pass; pre-existing tests keep their assertions.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-17

- Underspecified: unticked pattern, fenced headings, and manage.md babysit ESCALATE sentence appending a bare `## Rework`.
- Changed: Scope defines unticked as ticket-lint's `\s*- \[ \]` form, ignores fenced headings, rewords the bare-heading sentence; two criteria added.
- Nothing implemented yet; no branch work to keep.

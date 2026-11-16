# ENG-035 review 1

- Branch: eng-035-close-issue-discarded-sibling, tip 27aa2e9 (one commit over origin/main)
- Diff: `git diff origin/main...HEAD` - agents/tech-lead.md (Issue line), CHANGELOG.md
- Mode: full review (first review)

**Verdict: REQUEST CHANGES** (one text-only blocking finding)

## Blocking findings

1. agents/tech-lead.md:142-143 - invariant / checklist(Plugin files are referenced as ${CLAUDE_PLUGIN_ROOT}/...) - (text)
   - What: the new sentence names the script as a bare relative path with an unfilled placeholder:
     `` (`scripts/graph.sh <graph> get <id>`) ``. Every other agent/command invocation of a plugin
     script uses `${CLAUDE_PLUGIN_ROOT}/scripts/...` (the only other graph.sh caller,
     commands/manage.md:388, is `bash ${CLAUDE_PLUGIN_ROOT}/scripts/graph.sh $PROJECT_DIR/TASK-GRAPH.md`).
   - Why it matters: INVARIANTS.md "Plugin paths stay portable" (Paths: agents/**). tech-lead works in
     the code repo's task checkout, where `scripts/graph.sh` does not exist for any repo other than
     code-factory itself, and `<graph>` is never resolved to `$PROJECT_DIR/TASK-GRAPH.md`. The ticket's
     Scope wrote the same shorthand, but the invariant binds the shipped text.
   - Direction: replace the sentence
     "Read a status from the ticket's row in `TASK-GRAPH.md` (`scripts/graph.sh <graph> get <id>`), else from its row in the `ARCHIVE.md` beside the graph (`get` does not read it; read the file directly)."
     with, verbatim:
     "Read a status from the ticket's row in `$PROJECT_DIR/TASK-GRAPH.md` (`bash ${CLAUDE_PLUGIN_ROOT}/scripts/graph.sh $PROJECT_DIR/TASK-GRAPH.md get <id>`), else from its row in the `ARCHIVE.md` beside the graph (`get` does not read it; read the file directly)."
     Re-wrap the paragraph to its ~100-column width. Facts that must survive: the graph row is read
     first; it is read with graph.sh `get <id>`; the fallback is the `ARCHIVE.md` beside the graph;
     `get` does not read ARCHIVE.md; ARCHIVE.md is read directly. Checked against scripts/graph.sh:
     `get` reads only the file given (exits 1 "no row: <id>" when missing), and `archive` writes
     `$(dirname <graph>)/ARCHIVE.md` (graph.sh:115).

## Spec gaps

None.

## Acceptance criteria

| # | Criterion | Verdict | Evidence |
|---|-----------|---------|----------|
| 1 | (respec 1) discarded/superseded left out; status source named (graph row, then ARCHIVE.md) | fail (until finding 1 lands) | tech-lead.md:140-144 states the rule and the order; the command it names is not runnable as written (finding 1). Behavior otherwise correct. |
| 2 | (respec 1) no-row ticket counts as live | pass | tech-lead.md:144-145 "A ticket with a row in neither is live and stays in the set"; with the unchanged dependency rule a live dependent yields `Refs`. |
| 3 | (respec 1) transitive chain through a dropped ticket; D gets no line | pass | tech-lead.md:145-150 "carries no line", "follow a chain through a ticket that names no issue or is dropped, so a live B depending on a dropped D depending on A still makes A carry `Refs`". |
| 4 | bug case: dropped B depends on shipping A -> A carries `Fixes` | pass | B is outside the set (141-142) and "its own dependence on a ticket does not stop that ticket from carrying `Fixes`" (147-148). |
| 5 | live sibling -> `Refs`; highest-id tiebreak kept | pass | tech-lead.md:148-151 keep both rules unchanged. |
| 6 | (respec 1) no `whatever` in a statement about which tickets count | pass | grep of agents/ commands/ pipelines/ references/: only agents/ticket.md:87 and commands/manage.md:493, both unrelated. |
| 7 | no ticket-id/process wording in PR-body text | pass | the line itself is still `Fixes #<n>`/`Refs #<n>` only; "carries no ticket id" kept (154). |
| 8 | CHANGELOG `## Unreleased` entry | pass | CHANGELOG.md:5. |
| 9 | No INVARIANTS.md regressions | fail | "Plugin paths stay portable" (finding 1). |

## Invariants touched

- Rules agree across agents: holds. grep for `Fixes #`, `Refs #`, `GitHub issue #`, and issue/close
  wording across agents/, commands/, pipelines/, references/, docs/ finds the rule stated only in
  agents/tech-lead.md (105 template, 137-154 rule); agents/ticket.md:54 only says how `Source` carries
  the issue, consistent. Statuses `discarded`/`superseded` match those manage.md sets and archives
  (manage.md:652; graph.sh archive treats integrated|superseded|discarded as retired).
- Merging stays gated: holds; no gh pr create/ready/merge added.
- Plugin paths stay portable: violated (finding 1).
- State upgrades: not touched (no REPO.md field or state format change).

## Contract / type checks

- Bug type: the implementer report records no failing-at-base regression test. The ticket is
  prompt text only (LOC estimate "no code"; Context: "read by no script or test"), so there is no
  harness for one. Not filed as a `test` finding; noted for the manager.
- Out of scope respected: graph.sh and ticket-lint.py unchanged; no other projects scanned; no
  rewrite of merged PR bodies.
- No open question answered with an invented constant.
- Doc claims: "`get` does not read ARCHIVE.md" (implementer flagged unverified) - verified true
  against scripts/graph.sh (awk reads only `$file`). "A ticket with a row in neither is live" - a
  rule, consistent with ticket Scope.

## Linter

`commands.lint` via run.sh: exit 0 (no scripts changed; shellcheck present or skipped silently with
no output beyond rc=0).

## Review bot

Skipped: REPO.md has no `reviewBot` block.

## Conventions

- Compared against the surrounding bullets in agents/tech-lead.md "PR body" and commands/manage.md:388
  (graph.sh invocation style) - departure is finding 1.
- CHANGELOG entry matches sibling entries' shape (CHANGELOG.md:6).

## Review checklist (REPO.md)

- Every diff: no REPO.md field/format change; plugin path rule violated (finding 1); rule-agreement
  grep done (above); CHANGELOG entry present.
- Engine prompts: new step traced - tech-lead reads `$PROJECT_DIR/TASK-GRAPH.md` and
  `$PROJECT_DIR/ARCHIVE.md`; both are written by the manager via graph.sh (add/set/archive), and
  tech-lead's launch carries PROJECT_DIR (common.md). Read-only; works headless; no writes outside
  the repo.

## Bot reconciliation

None (no bot configured).

## Non-blocking notes

- agents/tech-lead.md:151 runs to ~125 columns while the rest of the paragraph wraps near 100; the
  re-wrap in finding 1 should fix it.
- "dropped" is introduced without a definition; it reads clearly from context ("leave out each
  ticket whose status is `discarded` or `superseded`"), so no change required.

## Coverage

Reviewed: agents/tech-lead.md (full PR body section), CHANGELOG.md, scripts/graph.sh (get/archive
behavior), commands/manage.md graph usage, and repo-wide greps listed above. UI inspection: not
applicable (no UI; `commands.preview` empty). No tests or acceptance runs.

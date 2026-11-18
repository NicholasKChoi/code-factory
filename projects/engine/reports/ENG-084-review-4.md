# ENG-084 review 4

Verdict: **APPROVE**

Branch eng-084-designer-target-occupants, tip 47f5e13, base origin/main (full review, not delta mode;
no earlier review of this ticket). Type: Chore (prompt prose only).

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

1. Designer enumerates occupants per name-addressed target - **pass**. `agents/designer.md:38-44`
   names nothing, same kind (empty or non-empty), different kind (file where a directory is expected,
   symlink, legacy or foreign-tagged layout), stale leftover from an interrupted run, a concurrent
   creator/holder, and a two-form name; each kind is a Behavior rules row or a stated reason.
2. Matching "Check before reporting" line - **pass**. `agents/designer.md:89-91` lists the same six
   kinds with the same row-or-reason rule.
3. Every other restatement names the same set - **pass**. Grep of `agents/ commands/ pipelines/
   references/ templates/ docs/` for the list wording (pause/cancel, no target, repeats, conflict,
   "behavior rule") finds only `agents/planner.md:37-39` and `templates/DESIGN.md:37-39`, both
   updated to add the occupant case; `templates/DESIGN.md` lists the same six kinds. spec-gate.md,
   ticket.md and common.md do not restate the list.
4. Generic wording, no repo script named - **pass**. No script name appears in the added prose.
5. Pre-existing tests unchanged; lint and unit pass - **pass**. Diff touches no test file; no test
   reads designer.md, planner.md or DESIGN.md (grep of `tests/`, `bot/tests/`). `commands.lint`
   exit 0 (shellcheck ran); `commands.unit` 83 tests OK, 21 skipped (discord.py absent).
6. CHANGELOG entry - **pass**. `CHANGELOG.md:5-7`; reread against the whole diff, every clause holds.
7. No INVARIANTS.md regressions - **pass** (below).

Chore check: no owner-visible behavior changes, no test assertion changes.

## Invariants touched

- Rules agree across agents (agents/**): holds; designer Write rule, designer check, planner list and
  DESIGN.md template comment state the same six cases.
- State upgrades are never skipped (templates/**): holds; `templates/DESIGN.md` change is inside an
  HTML comment, no field, table column or state format changes, so no migration is needed.
- Merging stays gated, Plugin paths stay portable (agents/**): unaffected; no gh calls or paths added.

spec-checklist: Contracts, Scope, Naming, Engine invariants items all hold (no Key surfaces names,
no Out of scope work, no open question answered).

## Bot reconciliation

REPO.md has no `reviewBot` block; section skipped. No REVIEW.md at repo root.

## Non-blocking notes

- `templates/DESIGN.md:39` is now 155 characters; the rest of that comment block wraps near 100
  (longest elsewhere 116). Rewrapping would match the file's style. Cosmetic only.

## Coverage

Reviewed: `CHANGELOG.md`, `agents/designer.md`, `agents/planner.md`, `templates/DESIGN.md` (full
diff), plus a grep of agents/, commands/, pipelines/, references/, templates/, docs/ for other
statements of the Behavior rules list. REPO.md Review checklist: Every diff and Engine prompts
sections applied (no new steps, readers or launch inputs; no REPO.md field changed). UI inspection
not applicable (`commands.preview` empty; no UI). Acceptance tests not run (review does not run them).

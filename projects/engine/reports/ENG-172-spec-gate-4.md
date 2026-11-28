# ENG-172 spec-gate report 4

Verdict: NEEDS_SPEC

ticket-lint (--spec, origin/main): no errors. One warning, review-only, on the criterion covering
`agents/retro.md`, `pipelines/retro.md`, and `docs/guide.md` prose. That text has no test, so the
warning is acceptable.

The gaps from report 2 are closed. `retro.lastRun` and `retro.sha` both exist in the real
`checkpoint.json` (`"2026-11-21"` and `"ea11c29"`). Every source is read at the pin and tested as a
table. `record` is a tested script. The `FakePluginCase` mechanism and `AllowRuleTest` exist as cited. The
claims about the tests that pin `allow.sh` hold: `test_allow.py`, `test_checkout.py`, and
`test_task_clones_migration.py` only assert `added 0 rule(s)`.

## Gaps

1. Docs (item 11) - mechanical. The ticket adds an always-allowed `allow.sh` rule but leaves out three other
   statements of that list. Grep at origin/main over `commands/`, `agents/`, `pipelines/`, `references/`,
   `docs/`, and `README.md` finds them:
   - `commands/init.md` line 178, the "base, always" rule group list, which names `drive-cost.py` and
     `verdict.py`.
   - `commands/upgrade.md` line 38, the Permissions check "Always look up" list. An install that lacks the new
     rule is never told to rerun `allow.sh`, so the retro agent's `gather` call stops for approval.
   - `commands/upgrade.md` line 47, the list of scripts `allow.sh` grants without a flag.
   - `commands/upgrade.md` line 66, the "What each missing rule costs" sentence. It needs a clause for
     `retro-gather.sh`: the retro `gather` call and the pipeline's `record` call are denied.
   Fix: add these four sites to Scope's docs list and edit each to name `retro-gather.sh`.

2. Contracts / Correct as written - the effective window start is not handed to the agent. `gather` resolves
   it from the checkpoint plus `--since-sha` and `--since-date` overrides. Scope keeps the previous-window
   `drive-cost.py --since ... --until ...` call in the agent, and it needs the `retro.lastRun` date. Scope
   also drops the agent's own statement of the `retro.lastRun` shape. The agent would have to re-read
   `checkpoint.json` itself. With an override flag that value differs from the window `gather` used, so the
   Previous column and the retro heading's window could disagree with the bundle. An implementer would guess
   where the agent gets it. Fix: the manifest (and the stdout pin line) also carries the effective since-date
   and since-sha, with "none" when absent. The agent takes the window start from there. Add a criterion
   that a test reads them back for a checkpoint-derived window and for an overridden one.

3. Untested hotspot (item 16), and ambiguity - pipeline step 4 failure path. The ticket says "On a non-zero
   `record` exit, nothing is committed for the window". The Apply stage's own edits (BACKLOG items, state-dir
   edits) are also pending at step 4. The ticket does not say whether a failed `record` blocks committing
   those, or only the checkpoint. A wrong guess either strands the apply edits or commits them with a
   stale window. The `record` unit behavior is tested, but this branch lives in prose. Fix: state that
   Apply edits are still committed and only `checkpoint.json` is left unchanged, and the owner is told the
   window was not advanced. Alternatively move the commit into `record`'s caller contract in the script
   header. A prose-only pipeline step may stay reviewer-confirmed once that rule is a single stated sentence.

## Notes

- `drive-cost.py` reads the working-tree drive logs, not the pin. The "every state-branch read at the pin"
  rule excludes it, and the ticket's cost bullet is date-based. This is acceptable. Saying so in the
  header avoids a reviewer flagging it.
- Between pipeline step 1 and step 4, a manager session restart or compaction can lose the bundle dir. The
  documented `record` failure path covers it. A line telling the owner to rerun the retro would help.
- No other open ticket in TASK-GRAPH.md or the BACKLOG overlaps `agents/retro.md`, `pipelines/retro.md`, or
  `scripts/allow.sh`.
- Item 17 (rule exceptions): the ticket adds no exception clause against a rule stated elsewhere.

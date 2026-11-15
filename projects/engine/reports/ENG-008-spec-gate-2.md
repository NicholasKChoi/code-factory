# ENG-008 spec gate 2

Verdict: READY

Read at origin/main (fetched): commands/managers.md, commands/manage.md (Manager lock), hooks/register.ts, scripts/lock.sh, README.md and docs/guide.md (Quick start, headings, Developing), CHANGELOG.md, INVARIANTS.md, REPO.md, PROJECT.md, TASK-GRAPH.md. ENG-007 is not integrated; it only changes lint for Type Docs, so the ticket reads no code from it.

All six gaps from gate 1 are closed:
- manage.md prose edits are allowed. The diff criterion is now "only `.md` files, command changes prose only".
- Invariants are listed and a cross-doc agreement criterion exists.
- The durations rule is limited to text the ticket adds.
- The CHANGELOG line is in Scope.
- The host-rendering assumption is listed and "dim" is dropped.
- The truth criterion is the (a)-(h) checklist, and the six subcommand names are named without arguments.

Claims checked against the code, all true:
- manage.md line 61 says "the Claude Code status line and `/code-factory:managers` show it", so the fix target exists.
- The lock is taken in every mode but `status`, and drive-loop holds it.
- `managers.md` lists slug, repo, kind, mode, phase, started, and time since update; lapsed locks are omitted; an idle session keeps its lock; takeover goes through `--force`.
- The hook:
  - shows the footer only after `locate()` finds a state dir, and retries on each poll;
  - filters to this repo's locks;
  - shows `mode ?? kind` and a clipped phase;
  - renews on each poll and ends locks at `session.end`.
- `lock.sh` warns on a lapsed interactive lock in `acquire` and `phase`.
- Neither README.md nor docs/guide.md has a statement the new text contradicts. The guide's Developing section does not mention the hook or locks.
- No unit or acceptance test reads README.md, docs/guide.md, or commands/*.md.
- No search criterion targets code; the durations search is over doc wording, which is allowed.
- Risk low is right: docs only, and `scripts/lock.sh` is not touched.
- Open questions, diagrams, On merge (`none`), and input validation are fine.

## Notes (non-blocking)

- Invariants field: `commands/manage.md` also matches the Paths of "Merging stays gated" (`commands/manage.md`, `scripts/**`). The edit is a display-sentence fix and cannot change merge behavior, so it breaks nothing. Add that entry to the field so it names every entry whose Paths it touches.
- TASK-GRAPH.md `dependsOn` for ENG-008 is empty while the ticket says `Depends on: ENG-007`. The manager should record it so the task does not start before ENG-007 merges.
- Criterion "each true of the code at the branch tip" is reviewable only through the (a)-(h) list. This is acceptable as written.
- Expect a docs/guide.md conflict with ENG-006; the ticket already says to rebase.

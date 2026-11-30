# ENG-198 implementer report

- Branch eng-198-standalone-behind-conflict-resolve, tip 949e5ad55a9a4744fcba631e98139bc80b458fe2 (base 587b5b3, main; ENG-184 is in it).
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-198-standalone-behind-conflict-resolve

## Files touched
- commands/manage.md: Rebases base-behind exit bullets (exit 3 launches the rebase agent; outcomes pushed, aborted, failed; `behind:` line note), the "launches no agent on any exit" sentence, the last paragraph, the Rework in place Rebase kind, and the drive-merge Retry "(none)" wording.
- agents/rebase.md: description, new base-behind conflict input, mechanical-only rule, report-back wording.
- agents/implementer.md: merge step in the corrective pass for a `(rebase)` Rework from a base-behind conflict.
- agents/docs.md: same merge step for a Docs ticket, with the `needs_spec` rule.
- docs/guide.md: `PR` row and agents-table `rebase` row.
- README.md: elided-agents sentence.

## Tests
- `python3 -m unittest discover -s tests/acceptance -p test_rebase.py`: 24 run, OK, no assertion changed.
- No unit or acceptance tests added: prose only. No mutation items (nothing test-side changed). `bash -n` and `py_compile` of the lint command passed. shellcheck, codegen, and build were not run (prose only; codegen and build are unset).
- Not run: the full `commands.unit` suite (prose only).

## Prose-only Bug record (base SHA 587b5b3)
- Base, commands/manage.md Rebases: "The base-behind caller handles its exits on its own and launches no rebase agent on any exit" and "1, 3, 4, or any other exit: put the script's output under Needs you ... A conflict (3) stays with the owner." Rework in place Rebase kind: "A branch with an open PR that only fell behind the base or a sibling goes through Rebases, never to an implementer." These give the wrong behavior (Needs you) for scenarios A, B and the Docs variant.
- Changed: manage.md "launches the rebase agent only on exit 3"; the exit 3 bullet (launch `code-factory:rebase`, record the reported tip as `headSha` and handle as exit 0 when pushed, `(rebase)` rework when aborted, Needs you when failed or no outcome). The rework launches the Gate order `ready, rework` agent, so docs for a Docs ticket. `reworkCount` is unchanged, the cap and escalation reach Needs you. agents/rebase.md "base-behind conflict" input and mechanical-only rule; agents/implementer.md and agents/docs.md merge steps (never rebase or force-push).

## Doc claims
- manage.md exit 3 bullet: all from the same file's Rework in place and Cap sections (third `(rebase)` rework is the human-stop; `reworkCount` unchanged for the Rebase kind).
- manage.md Rebase kind: "They never rebase or force-push a branch with an open PR": agents/implementer.md and agents/docs.md merge step state it.
- docs/guide.md and README.md sentences describe the above.

## Invariant check
Rules agree across agents: I grepped manage.md, agents, docs, and README for "stays with the owner" and "never to an implementer" and found no remaining hits. Merging stays gated: no new PR create, ready, or merge step. Plugin paths: only `${CLAUDE_PLUGIN_ROOT}` used.

## Unverified assumptions added
none

## Out-of-scope findings
- commands/manage.md line ~1064 (lean mode): "reconcile and Auto-merge launch no model agent" is now untrue for a base-behind conflict, which launches the rebase agent (sonnet). A `--lean` merge pass may need to skip or defer that launch. Not changed, as the ticket did not name it.
- Mutation checks: none (no tests added or changed).

## Verdict
verdict: needs_review
tip: 949e5ad55a9a4744fcba631e98139bc80b458fe2

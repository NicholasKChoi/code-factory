# ENG-039 implementer 2 (Rework 1)

- Ticket: ENG-039 (Bug), Rework 1
- Branch: eng-039-stale-body-head-and-pass-change
- Tip: f3e0d777da987d0edce1eeda2dc5d478283a763c
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-039-stale-body-head-and-pass-change
- Base: origin/main 59930c4

## Required fixes

- [x] Rebased onto origin/main (59930c4, after PR 82). The rebase applied cleanly with no conflicts. The original commit is now 2934e49 (rebased from d10ead4), followed by one new commit f3e0d77.
- [x] commands/manage.md Stale PR body: the check-point sentence now reads "each time you enter the Batch gate, before step 1, whether or not any such file is present (the checks below run for every file present, and the run-log sweep below runs either way)". No other rule in the section changed.

## Files touched (this pass)

- commands/manage.md: Stale PR body check-point sentence reworded (2 insertions, 1 deletion).

Branch total against origin/main: CHANGELOG.md, agents/tech-lead.md, commands/manage.md, scripts/drive-loop.sh, tests/acceptance/test_drive_loop.py.

## Tests

- commands.lint: pass. shellcheck at /usr/bin/shellcheck ran.
- commands.unit: 71 tests, OK (18 skipped because discord.py is missing).
- tests/acceptance/test_drive_loop.py: 3 tests, OK. test_stale_body_file_counts_as_change runs create-only, delete-only, and unchanged subtests.
- No tests added or edited in this pass, so no mutation checks were needed. Mutation checks from pass 1 still stand (implementer-1 report).

## Pre-existing tests edited

None.

## Doc claims

- manage.md Stale PR body: "whether or not any such file is present (the checks below run for every file present, and the run-log sweep below runs either way)". The "run-log sweep below" is the paragraph that begins "At each check point, also read every run log of the project for stale-body `needs-you:` lines that are still open", and it does not depend on a file being present. The per-file checks are the state/head read and the PATCH or keep rules in the same section.

## Codegen / build

Not set in REPO.md.

## Invariant check

- Merging stays gated: unchanged. The PR stays blocked while the file remains.
- Rules agree across agents: the change is local to manage.md. tech-lead.md does not state check points.

## Unverified assumptions added

None.

## Out-of-scope findings

None.

## Status

needs_review

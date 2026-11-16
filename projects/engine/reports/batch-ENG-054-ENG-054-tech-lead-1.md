# Tech-lead: batch ENG-054-ENG-054

## Decision

PASS. No blockers and no untested hotspots, so I opened 1 draft PR.

## PRs (bottom to top)

- ENG-054: https://github.com/NicholasKChoi/code-factory/pull/105
  - base: main
  - status: new
  - head pushed: 429bf228df604153d6859f9fa9079cba55964dff
  - body set with `gh api` PATCH; it succeeded

### Merge risk (verbatim)
**medium** - changes how Auto-merge reads `needs-you:` run-log lines, the record that decides whether a PR may merge. The change is backward-compatible: older free-form lines still read as open, which fails safe. A revert undoes it.

### Review focus (verbatim)
No hotspots: the change edits prose only and leaves the Auto-merge conditions unchanged. The one relaxation, decline lines no longer blocking, applies only to the `not auto-merged:` form, which no human-stop, stale-body, or owner-decision line uses, and every later consideration re-checks the full conditions.

## What I reviewed

- Commit range: origin/main (b1028c1) to 429bf22, 4 commits (df1eec0, 5c35a1b, 658bad1, 429bf22).
- Files: `commands/manage.md` (+63/-13) and `CHANGELOG.md` (+10). The total is +73/-13 LoC, all prose.
- Stack check: this is a single standalone member based on main, and its diff holds only this task. Before the push, no PR existed for the branch.
- Issue line: the ticket's Source is a BACKLOG item and names no `GitHub issue #<n>`, so the body has no Fixes or Refs line.
- What I checked:
  - **Invariants.** "Merging stays gated": no new step calls `gh pr create`, `ready`, or `merge`. Babysit On GREEN still merges only through Auto-merge. "Rules agree across agents": I searched `agents/`, `pipelines/`, `references/`, `templates/`, and `docs/` for decline-line, "does not qualify", "stays draft", and `needs-you:` statements. I found no contradicting statement. The Graph rules chore budget and `pipelines/retro.md:12` are consistent with the change.
  - **Correctness.** The cause classes match the exit codes and output lines of `scripts/checks-evidence.sh`. Exit 1 splits into `no-head` and `checks-failed` by its output line.
  - **Irreversibility.** None: no state format, `REPO.md` field, or migration changes.

## Non-blocking notes

- Free-form decline lines already in existing run logs (for example `needs-you: #69 ... not merged (requireChecks)`) are not in the `not auto-merged:` form. They still read as open stops that nothing closes, so those PRs keep waiting on the owner until someone clears the line by hand. This fails safe, and the ticket's scope leaves it as is.
- `resolved: PR #<n> <file> (merged|closed)` lines are only written for stale-body files. For most PRs, the only "not open" record in the Final summary is therefore the `integrated` row. As a result, a decline for a PR that was closed unmerged stays listed. The ticket accepts this explicitly.

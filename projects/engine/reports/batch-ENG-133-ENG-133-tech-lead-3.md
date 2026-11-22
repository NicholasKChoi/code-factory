# Tech-lead: batch ENG-133-ENG-133

## Decision
No blockers and no untested hotspots, so the draft PR is open.

## PRs (bottom to top)
- https://github.com/NicholasKChoi/code-factory/pull/197, base `main`, new, head 68774bd1ea3f4c39259a227bafe23bac2d0101fe

### Merge risk
**medium** - adds a new config surface (`CODE_FACTORY_DRIVE_CONTEXT_CAP`) and changes every drive session's launch flags and the loop's stop rule. It stays backward-compatible (the new pass-line field is appended after `turns=`, and the only log reader, `control.py`, counts pass lines only), and a revert undoes it.

### Review focus
- [`scripts/drive-loop.sh:360-379`](https://github.com/NicholasKChoi/code-factory/pull/197/files#diff-74e2e74b61842c325f69552f9d030669504fffbd94f9269ad89c1950658d3229R360-R379) and [`414-425`](https://github.com/NicholasKChoi/code-factory/pull/197/files#diff-74e2e74b61842c325f69552f9d030669504fffbd94f9269ad89c1950658d3229R414-R425) - the cap rule forces `changed=yes`, so if `capped` read `changed` instead of `moved`, or if it were not reset by a non-cap ok pass, an unattended loop would either spin to the 20-pass cap at full cost or stop while work remains - check that `moved` is taken before both overrides and that only an ok pass reaches the counter - pinned by [`tests/acceptance/test_drive_loop.py`: ContextCapTest.test_capped_count](https://github.com/NicholasKChoi/code-factory/pull/197/files#diff-b6f350ce2ffc0a3cca972871ad37207c689321b22d372728b7bd29d59f000d2aR630-R648)
- [`scripts/drive-loop.sh:156-185`](https://github.com/NicholasKChoi/code-factory/pull/197/files#diff-74e2e74b61842c325f69552f9d030669504fffbd94f9269ad89c1950658d3229R156-R185) - a stale marker that is not removed before the session would count every later pass as capped, and a followed symlink would read or delete a file outside the state dir - check the `-L` test comes before `rm -f`, and that `cap_hit` ignores the marker when `marker_unread` is set - pinned by [`tests/acceptance/test_drive_loop.py`: ContextCapTest.test_marker_paths](https://github.com/NicholasKChoi/code-factory/pull/197/files#diff-b6f350ce2ffc0a3cca972871ad37207c689321b22d372728b7bd29d59f000d2aR683-R715)

## Reviewed
- Range: origin/main (merge base)...68774bd (commits bd8404f, bac6a33, 68774bd).
- Files: scripts/drive-loop.sh (+132/-24), tests/acceptance/test_drive_loop.py (+339/-8), commands/manage.md (+10/-3), docs/guide.md (+9/-2), CHANGELOG.md (+10/-2). Reviewable change, tests excluded: +161/-31.
- Invariants checked:
  - Merging stays gated: the diff adds no gh call.
  - Rules agree across agents: the manage.md Fresh-session loop, the Context cap checkpoints, the terminal condition, and guide.md all agree with the script.
  - Plugin paths stay portable: OK.
  - State upgrades: no REPO.md or state format change.
- Checked against `scripts/pass-context.sh`: the marker path and format (`<stream>.cap`, `<tokens> <cap>`) and that cap `0` prints `off`.
- Pass-line consumers: `control.py` only counts `HH:MM pass <n>: ` lines, and `drive-cost.py` does not exist yet.
- Stack check: one member on main, and the diff holds only this task.
- Issue line: `Fixes #153`. ENG-131 (integrated) and ENG-133 both name #153, and ENG-133 depends on ENG-131.
- Stack footer: only #197. ENG-131's PR is merged, and ENG-135 has no PR.

## Non-blocking notes
- The default cap is on (120000). Merging it turns on the manager's existing checkpoints for every drive loop. That is intended, but the first live loop after merge is the real check of the Preview items, especially that `claude` accepts `--mcp-config '{"mcpServers":{}}'`. If it does not, every pass fails and the loop stops after the retry with exit 1, so nothing loops silently.
- If a malformed `usage` field had an absurdly large integer, the bash comparison `(( peak >= cap ))` in the issue-line check would overflow. No real producer emits such a value; this only affects logging.

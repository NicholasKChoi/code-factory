# Tech-lead gate: batch ENG-103

**Decision**: no blockers and no untested hotspots. Opened the stacked draft.

## PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/160, base `main`, **new**, head `b14f3eb1c58815bea5fc849a316878f0d6549f23`

  ## Merge risk
  **medium** - adds two new user-facing slash commands (CLI surface); additive and backward-compatible, and a revert removes them cleanly.

  ## Review focus
  No hotspots: prompt and doc text only, with no executable code. Every decision (lock check, duplicate rule, request write, whether a bot serves the project) stays in `control.py`, which its own tests pin; the commands' script calls are checked against `allow.sh` by the existing allow-coverage acceptance test.

## Reviewed

- Range `11d56aa..b14f3eb` (3 commits: eb72565, 5062ac0, b14f3eb), branch `eng-103-session-file-and-drive-commands` on `main`.
- Files: `commands/file.md` (+51), `commands/drive.md` (+44), `commands/manage.md` (+2/-2), `docs/guide.md` (+9), `README.md` (+2), `CHANGELOG.md` (+7). Total +115/-2; reviewable +113/-2 excluding nothing (no code or tests).
- Invariants checked: Plugin paths stay portable (only `${CLAUDE_PLUGIN_ROOT}/scripts/...`); Rules agree across agents (exit table matches the `control.py` header, exits 0-5; `manage.md` Backlog intake updated); Merging stays gated (no `gh`, `drive-loop.sh`, lock, or commit). No `criticalPaths` file touched. No REPO.md field or state-format change, so no migration needed.
- `allow.sh` on main already has `bash $scripts/locate.sh`, `bash $scripts/question-bot.sh start *`, and `python3 $scripts/control.py *` rules for the new calls.
- Verified that the `--` separator `file.md` passes reaches `control.py` correctly: under Python 3.12, `control.parser()` parses `file bug -- -x can't --source y` to summary `['-x', "can't", '--source', 'y']` with source `session`.
- No issue line: the ticket's `Source` names no `GitHub issue #<n>`.
- Preview checks: one per ticket Unverified assumptions entry (question-bot.sh start exit behavior, sandbox permission, locate.sh message outside a repo).

## Non-blocking notes

- argparse (Python 3.12) also drops a second, literal `--` inside the summary words (`a -- b` is filed as `a b`). No owner is likely to type that, and it changes only the filed text. If it ever matters, fix it in `control.py`.
- I put the attribution line above the `<!-- cf-stack -->` marker so the footer stays the last section of the body.

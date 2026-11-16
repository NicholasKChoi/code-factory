# ENG-052 review 1

Verdict: REQUEST CHANGES

Branch eng-052-state-commit-after-final-summary-writes, tip 086a44d5d671b597656c46ef7ba628a07587af99, base origin/main (f774eaf). Full review (not delta). Scratch: worktrees/review-eng-052-state-commit-after-final-summary-writes.

## Blocking findings

1. commands/manage.md:64-65 - invariant (Rules agree across agents) / contract - (text) The base sentence "Before the final summary, do the closing board check (Question board), then `$L release $PROJECT_DIR` as the mode's last command." applied to every mode that takes the lock (manage.md:43: "Every mode except `status` takes the lock"). The rewrite scopes it to "A `run`, `drive`, or `babysit`" only, and no other text in commands/ or pipelines/ tells `milestone <id>`, `debug`, `retro`, `discover`, or `next` to release the lock (grep of `release` in commands/manage.md, pipelines/, scripts/drive-loop.sh: only lines 65, 234, 820, 837, all run/drive/babysit). It also drops the closing board check for those modes from this paragraph. Why it matters: docs/guide.md:241 says "An idle session still holds its lock until the session ends", so an interactive `retro` or `milestone` session left open now holds the lock and every other manager gets `HELD`. Spec-gate 3 asked the implementer to word the order for run/drive/babysit "and leave the others alone"; the ticket's Out of scope does not cover dropping the other modes' release. Direction: replace lines 64-65's last sentence with, verbatim:
   "A `run`, `drive`, or `babysit` ends in the order Final summary gives, and `$L release $PROJECT_DIR` is its last command before the message returns. Every other mode that takes the lock does the closing board check (Question board) before its final summary, then `$L release $PROJECT_DIR` as the mode's last command."
   Facts kept: the run/drive/babysit order pointer; release is the last command before the message returns; for other modes, closing board check before the final summary and release as the mode's last command (restored from base).

## Spec gaps

None.

## Acceptance criteria

- (respec 1) Order stated: pass. manage.md:226-235 lists board check, sweep, build message, `ended`, commit+push, `$L release`, return; the sweep (step 2) writes `resolved:` before the commit (step 5).
- Base reading: pass. Implementer report quotes base f774eaf Run log "append `ended <HH:MM> <terminal condition>` and commit the log with the state" and Commits "After each wave or mode, commit the state dir"; verified against `git show origin/main:commands/manage.md`. Changed prose quoted (steps 2-5).
- (respec 1) Every commands/ statement agrees: pass. grep of `commit`, `ended`, `final summary`, `closing board`, `release` in commands/: manage.md:65, 222, 261, 356, 739, 820, 1032, 1044 all defer to or agree with the Final summary order; none places the commit before the board check or sweep, or `ended` before the sweep. (The defect above is about release for other modes, not this order.)
- (respec 2) Commit-failure path: pass. manage.md:237-239 says the built message gets a Needs you item and a Factory issues bullet, and the `issue:` line is the one allowed exception to `ended` being last.
- Read-only-file-system rule and no-PR-number rule unchanged: pass (manage.md:262 sentence and 264-268 byte-identical to base).
- CHANGELOG Unreleased entry: pass; its claims match the code.
- No INVARIANTS regressions: fail - Rules agree across agents (finding 1).

## Invariants touched

- Rules agree across agents: does not hold (finding 1). Otherwise the `ended` readers agree: manage.md:201 resume check keys on "no `ended` line", consistent with `ended` as last line; scripts/drive-loop.sh:239 writes `ended` to the drive log, a separate file.
- Merging stays gated: holds (no gh calls added).
- Plugin paths stay portable: holds (no paths added).

## Doc claims checked

- Phase paragraph (65): true for run/drive/babysit (steps 6-7); its narrowing is finding 1.
- Run log (222): "at the step Final summary gives" - step 4. True.
- Final summary 1-7 and failure paragraph: agree with Commits (261-268) and Stale PR body sweep (1044-1048: sweep after board check, before Needs you is built). True.
- Commits (261): true.
- Closing board check (356): "as the first step of the Final summary order" - step 1. True for run/drive/babysit; the parenthetical keeps `drive once` and `milestone` step coverage.
- Drive (739) and milestone close End (820): true.

## Lint

commands.lint: bash -n, py_compile, shellcheck -S warning all clean (no scripts changed).

## Review bot

REPO.md has no `reviewBot` block; skipped.

## Conventions

- Non-blocking: manage.md:241, 261, 356, 739, 820 run past the ~100-column wrap the rest of the file keeps (e.g. 226-239). Rewrap when editing.

## Non-blocking notes

- Handoffs (manage.md:755-764): in a drive pass with `questionBoard` true, Needs you items are filed as `kind=handoff` board items, a state write. The Final summary order does not place that filing; it belongs between step 3 (message built) and step 5 (commit) to stay inside the commit. Pre-existing and outside this ticket's named statements; consider a BACKLOG item.

## UI inspection

Not run: prose-only diff, `commands.preview` empty.

## Coverage

Reviewed: commands/manage.md (diff plus lines 1-280, 355-360, 730-840, 1026-1050), CHANGELOG.md, grep across agents/, commands/, pipelines/, references/, scripts/, docs/guide.md for `ended`, `final summary`, `release`, `commit`. REPO.md Review checklist: Every diff and Engine prompts sections applied; Scripts/Bot/Hook not touched. No tests to judge (prose-only Bug).

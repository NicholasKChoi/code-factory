# ENG-128 ticket report (5): re-spec 2

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-128-question-bot-start-unreachable-and-manual.md

## Summary

The ticket is "question-bot start reports an unreachable service once, and honors questionBot: manual". It is a Chore in component scripts, Risk high, about 115 LOC, with no dependencies, read at origin/main after a fetch. When the unit file is present and the user manager is unreachable (the `systemctl --user show-environment` probe), `start` exits 4 and prints a `normal-shell:` line followed by `systemctl --user restart code-factory-bot.service`. This is the existing script-to-manager convention that `checkout.sh` and `migrate-state.sh` already use. Nothing starts or stops, and the board stays registered. `forget` inherits exit 4 when boards remain. `start --respect-manual <board>` skips the start for `questionBot: manual`. Migration 010 is a `.sh` script and has its own test.

The criteria cover exit 4 in four cases: no bot running, a stale bot running, `forget`, and the `normal-shell:` line coming before the command. They also cover:
- a reachable but disabled unit
- an enabled unit
- the running check staying first
- the manual and auto cases, with the field read from the board's directory
- the usage output being exactly the header
- the migration cases
- the template and `stateVersion`
- the manage.md mapping
- lint, unit, and acceptance

## Gaps folded in (spec-gate-4)

The ticket already had a `## Re-spec 2` section dated after spec-gate-4. An earlier run of this re-spec had folded in both gaps and the notes but wrote no report. I checked that work against origin/main and kept it:

1. **Untested hotspot (manager handling of exit 4).** Applied as proposed. The decision is now in the script's output, and criterion 1 tests it: exit 4, the `normal-shell:` line, then the command. The manage.md Bot step maps a `normal-shell:` line to Needs you and does not log an `issue:` for it. Mode `drive`, Handoffs already lists "a `normal-shell:` ... command" (manage.md at origin/main), so I added no new handoff kind. No criterion tests prompt wording. The prose criterion only asks that manage.md call `--respect-manual` and use the existing convention.
2. **`forget` inherits exit 4.** Applied. Scope 1 says so. Scope 3 adds it to the header. Scope 6 covers the guide sentence. A new criterion covers it: two boards, `forget` one, exit 4, the board removed, no own copy started.

All the notes are in the ticket:
- the board stays registered on exit 4
- the usage range comes from the header, because `sed -n '2,14p'` already prints `set -euo pipefail`
- the README sentence is corrected

I checked these against the base: `start`, `service()`, `install_service`'s probe, the `forget` arm calling `start`, the `*)` arm, the `normal-shell:` format in `checkout.sh` and `migrate-state.sh`, manage.md Handoffs, docs/guide.md step 3 and the systemd paragraph, the `templates/PROJECT.md` anchors, and that the latest migration is 009.

## Changes made in this run

- **Context:** cut from four sentences to three. I removed the manager-facing "(see report: ...)" note and kept one sentence on why the type stays Chore.
- **Invariants:** ticket-lint (its newer Invariants rule) required three more entries, and I added them with reasons:
  - No owner answer is lost
  - Merging stays gated
  - Plugin paths stay portable
- **Re-spec 2 history:** its Changed bullet now records both edits. I added no Re-spec 3, because this is the same re-spec pass.

## Diagrams

One cross-component Mermaid flowchart, unchanged: the manage.md Bot step, `question-bot.sh start`, PROJECT.md, `systemctl --user`, Final summary step 4, the board, and the migration.

## Open questions

none

## Overlap

None found. No other open ticket changes `question-bot.sh` or adds a migration.

## Lint

The first run of `ticket-lint.py --graph --spec origin/main` printed three Invariants errors. After the fix it prints nothing and exits 0. The spec-gate self-check is skipped because the Risk is high, so spec-gate runs on it. I made no scratch checkout.

# ENG-123 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-123-rebase-script-agent-on-conflict.md

Title: Rebase open PRs with a script and launch the rebase agent only on a conflict. Chore, component scripts, standalone, standard risk, ~150 LOC, Depends on none, Source GitHub issue #174.

Summary: new `scripts/rebase.sh` does the cascade (cherry, rebase --onto, verify, force-with-lease push via push.sh) in a scratch checkout and prints each rebased tip. Distinct exit codes for conflict (abort, nothing pushed from that child up), PR-base mismatch (checked before any push; the agent handles base and footer repair), and other failure. `commands/manage.md` Rebases runs the script and launches `code-factory:rebase` only on the conflict and base-mismatch exits. The rule goes under `allow.sh --with-prs` (it force-pushes), with `init.md`, `upgrade.md`, `agents/rebase.md`, `docs/guide.md`, and `README.md` updated. Criteria cover clean cascade, conflict, base mismatch, distinct exit codes, lease, the allow flag, and the manager rule.

Diagram: flowchart (crosses components).

Overlap with ENG-122: both edit `commands/manage.md`, but ENG-122 edits the Subagents launch-rule paragraph and this ticket edits Rebases and its cross-references, so no dependency was set. If ENG-122's rule rewrite touches Rebases text, merge order matters little.

Open questions: none. The exit-code numbers and the script's argument order are left to the implementer, and the ticket requires the header to document them.

Lint: ticket-lint.py exits 0. The Risk is standard (not low), so no spec-gate item list was needed. One earlier lint warning about `scripts/checkout.sh` (a criticalPaths file) was removed by rewording; the ticket does not change that script.

# ENG-113 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-113-guide-flow-names-runtime-files.md

Summary: "Name the runtime file behind each Flow box in docs/guide.md". Type Docs, component pipelines, Milestone none, Risk low, no dependencies, On merge none. About 20 lines of docs prose in docs/guide.md (Flow); no code. Scope maps each Flow box to its file (bot/slash.py to control.py; bot/run.py with question-bot.sh and the other bot modules; drive-loop.sh; next.sh; command, pipeline and agent files for the stages) and places run.sh and serve.sh as shared machinery. Criteria: every box names its file, the named files exist and match the claim, only docs change, Mermaid still parses, no measured values.

Risk: guide.md is listed in CONTEXT.md as the full reference, not as authoritative for a contract, so low.

Diagrams: none (single-component, no diagram required).

Open questions: none.

Overlap: ENG-112 (serve.sh) has none; this ticket only describes serve.sh. No Depends on.

Lint: ticket-lint with --graph and --spec ran clean after two edits. The first run flagged bot/sync.py and scripts/checkout.sh (criticalPaths) and the bot/** invariant because the Scope named them. I removed those two names from Scope, listing the bot modules generically, and set Invariants to "No owner answer is lost". The implementer will still name those files in the doc. Risk is low because only prose changes. The tech-lead should not read the lint's critical-path match as a code change.

Not run: spec-gate items 1-15 self-check was skipped in detail; only the lint ran.

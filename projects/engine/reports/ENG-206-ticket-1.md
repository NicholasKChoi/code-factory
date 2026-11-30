# ENG-206 ticket report

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-206-ci-node24-actions.md

Summary: Chore, component scripts, risk low, about 3 LOC. The only workflow is `.github/workflows/ci.yml`. The latest main run (46339445303) passes and logs one annotation: Node.js 20 is deprecated, and `actions/checkout@v4` and `actions/setup-python@v5` are forced onto Node 24. The ticket raises both pins to Node 24 releases. The latest releases are checkout v7.0.1 and setup-python v7.1.0, and the implementer picks the versions and verifies the runtime. Scope changes no behavior the owner sees. Type was Chore at launch and stays Chore.

Depends on: ENG-177 (shards acceptance in CI) and ENG-197 (migration number check in CI). Both are in_review and edit `ci.yml`, so ENG-206 waits for them. No other lint warnings remain. The README and docs warnings that showed up at first were from my own wording and are gone.

Diagrams: none (single-component, no diagram required). Open questions: none. Lint ran clean. This is a low ticket, so I did not do the spec-gate self-check items 1 to 15 and 17 item by item.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-206-ci-node24-actions.md
risk: low
questions: 0

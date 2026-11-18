# ENG-092 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-092-fixture-clear-timeout-env.md

Summary: Chore, component scripts, Milestone none, Priority low, Risk low, about 2 lines (test code only), no dependencies. Adds CODE_FACTORY_FETCH_TIMEOUT and CODE_FACTORY_PUSH_TIMEOUT to REMOVED_VARS in tests/acceptance/fixture.py (readers: scripts/checkout.sh, scripts/push.sh), adds a CHANGELOG.md Unreleased bullet. Criteria: default-limit tests pass with the vars exported (fails at base), a test that Scratch env drops both, per-call env still works, existing assertions kept, CHANGELOG bullet.

Diagrams: none (single-component). Open questions: none. Overlap: none found. Lint passed. Branch eng-092-fixture-clear-timeout-env, base main. No scratch checkout made; no criteria ran commands.

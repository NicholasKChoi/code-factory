# ENG-094 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-094-simplify-proof-kinds-presence-only.md

Decision: leave `skill` and `no-change` as presence checks; tighten only content-free values.
Reason: the script sees only report text, branch, and checkout, so real vs invented skill output cannot be told apart, and any text rule is met by the agent that skipped the skill, while a false "missing" costs a relaunch. A real check (commit SHA newer than the pre-simplify tip) needs a new script argument and a commands/manage.md edit, which is a design choice and collides with in-flight ENG-093; raised as an owner question.

Found at base: a value of only punctuation (for example a lone backtick) passes as a `skill` proof, and no test covers an empty or content-free value.

Ticket: Chore, scripts, Milestone none, Priority low, Risk standard (Merging stays gated is adjacent via scripts/**; lint requires it), about 15 lines, no dependencies. Scope: require an alphanumeric character in any proof value, state the presence-only limit in the usage header, add table rows to tests/acceptance/test_simplify_proof.py, CHANGELOG bullet. No manage.md/init.md/upgrade.md edits, so no overlap with ENG-092, 093, 095.

Diagrams: none (one-line statement). Open questions: one `owner:` (whether to go beyond presence for skill/no-change). Lint passed (rc 0). Criteria are test and doc based; no search criteria. No scratch checkout made. I ran only a regex check of the parse at the base to confirm the lone-backtick case.

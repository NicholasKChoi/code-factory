# ENG-065 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-065-allow-coverage-acceptance-test.md
Lint: clean.

Chore, component scripts, ~90 LOC (one new test file), no dependencies, Risk low. The test runs allow.sh
with every flag in a scratch repo, collects script call sites from commands/agents/pipelines/references
(quoted, unquoted, and shell-variable forms), asserts each called script has a rule and that no
`timeout`/env prefix precedes the call, and keeps an exemption table with reasons (stale entries fail).
Gaps it finds are listed in the table and reported, not fixed (allow.sh is out of scope).

Diagrams: none (single-component). Open questions: none.
Overlap: none. Probable exemptions seen at base: state-version.sh, next.sh, push.sh, init-state.sh,
question-bot.sh, fold-knowledge.sh, discovery.sh, allow.sh; implementer decides which are real gaps.
No scratch checkout made.

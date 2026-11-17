# ENG-065 spec gate 1

Verdict: READY

Checked at origin/main: scripts/allow.sh, the call sites in commands/, agents/, pipelines/ and references/, tests/acceptance/, TASK-GRAPH.md, BACKLOG.md.

## Gaps

none

## Notes (non-blocking)

- The Scope example list of scripts that "must stay unallowed" includes `state-version.sh`. allow.sh
  already allows it (and `upgrade-plan.sh`). The stale-entry criterion would fail if the implementer
  listed it. The ticket says "examples to check against the code", so this is not a gap. Never-allowed
  today: `next.sh`, `push.sh`, `init-state.sh`, `allow.sh`, `question-bot.sh`, `fold-knowledge.sh`,
  `discovery.sh`.
- Call forms with no `bash` in front exist beyond the tech-lead wrapped line:
  `serve.sh stop <port>` (agents/review.md:62, references/common.md:122), `graph.sh` (agents/tech-lead.md:173),
  and `upgrade-plan.sh` (commands/upgrade.md:77). Scope already leaves these to the implementer
  ("parsed or asserted absent"). The `serve.sh start` call is `bash`-prefixed, so it is matched.
- The `locate.sh` rule has no trailing ` *`, so `bash locate.sh <args>` would not match. Every current
  call site I saw is argument-free, so the test should pass. If it finds one, it goes in the exempt table
  as an out-of-scope finding, as Scope already says.
- CLAUDE.md does require a `## Unreleased` line in CHANGELOG.md for each change. The ticket's "only if
  the rule asks" is ambiguous. Treat it as required.
- No prompt today puts `timeout` or an env assignment before `bash`/`python3` on a plugin script call (grep
  found none). The two failure-case criteria therefore need synthetic prompt text. The ticket allows that.
- No open ticket overlaps. No other ticket in TASK-GRAPH changes allow.sh or those prompts.

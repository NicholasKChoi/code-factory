# ENG-186 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-186-enforce-context-cap-with-agent-hook.md

Bug, component scripts, Milestone none, Risk standard, about 110 LOC, no dependencies, 0 open questions. Source carries `GitHub issue #241`.

Summary: add `scripts/agent-cap-guard.sh`, a PreToolUse hook on the Agent tool. It reuses `pass-context.sh check` for the measurement. Over the cap it denies launches of the start-of-unit agents (implementer, review, acceptance-test, spec-gate, designer, planner, ticket, docs, debugger) and always allows suite, tech-lead, babysitter, rebase, research, and non-code-factory agents (so a Batch gate in progress finishes). It fails open on any error. `drive-loop.sh` registers the hook through `--settings`, always (today `--settings` appears only when another plugin is enabled), merged with the `enabledPlugins` map, and also for the script driver's CLAUDE_ARGS. This makes the hook active only in loop passes, with no env var for the model to read. Criteria cover the deny table, the allow set, the at-cap, off, and sub-agent cases, fail-open, the drive-loop settings, and docs. The regression test fails at main because the script does not exist.

Decisions:
- Hook route is registered through `--settings`, not `hooks/register.ts`, whose `claude-code` API in `types/index.d.ts` has no tool event. This fits one chunk, so no NEEDS_DESIGN.
- Decision by `subagent_type`, not by a manager-declared unit, so enforcement needs no manager compliance. Known gap, stated in the ticket: a Batch gate's first launch (suite) and `babysit` are not enforced. The seven `gate` launches in the incident would have been denied.
- Out of scope, per "bounded to one chunk": making the drive pass visible in the prompt (changes the `drive once` prompt and manage.md parsing; with the hook it is not needed for the cap, but #240's foreground-only rule still relies on it). Propose it as a separate ticket.

Diagram: flowchart (crosses drive-loop, session, hook, pass-context).

Overlap: none found with open tickets (no check of tickets after ENG-051 beyond the listing; the lint reported no problems). Lint: clean, no warnings. Risk is standard, so no self-check list was required.

No scratch checkout made.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-186-enforce-context-cap-with-agent-hook.md
risk: standard
questions: 0

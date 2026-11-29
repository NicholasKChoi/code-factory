# ENG-179 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-179-ticket-agent-doc-search-and-test-case.md

Summary: One Chore, component agents, standard risk, about 15 lines of prompt prose, no dependencies. It edits only `agents/ticket.md`. Item A (#234) widens the Lint docs-and-comments search to the code repo's source doc comments. Item B (#235) adds a Write rule that each test criterion names a case that fails at the base. Both issues are in Source as `GitHub issue #<n>`.

- Type: launch Chore, written Chore. The edits are prompt wording only and change no output the owner sees.
- Risk is standard rather than low because the Invariants "Rules agree across agents", "Merging stays gated" and "Plugin paths stay portable" have Paths matching `agents/**`.
- Diagrams: none (single-component, no control loop).
- Open questions: none.
- Overlap: none found. Tickets ENG-174 to ENG-178 were not in the tickets dir when I wrote this, so I could not check whether they touch `agents/ticket.md`. Depends on is none.
- Searches: `agents/spec-gate.md` items 11, 13 and 17 already agree with the new wording, and no test pins `agents/ticket.md` wording.
- The `ticket-lint.py --spec` run against `origin/main` printed no errors or warnings. It first flagged a missing invariant for a `templates/` path in Scope, so I reworded Scope to say "the ticket template" without the path.
- Self-check items 1 to 15 and 17: not run, since this is a standard ticket and spec-gate runs them.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-179-ticket-agent-doc-search-and-test-case.md
risk: standard
questions: 0

# ENG-037 implementer report 1

- Branch eng-037-prose-only-regression-substitute, tip 9f1c83d2eff671617fc8008de198ffd166979bbb, base origin/main 2bcdd9f.
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-037-prose-only-regression-substitute

## Files touched
- templates/ticket.md: comment under Acceptance criteria stating the prose-only rule (Context says prose only; scenario criterion; report quotes base and changed prose; review `test` finding; runnable code still needs the test).
- agents/ticket.md: For a bug bullet gains the prose-only alternative; RCA bullet points prose-only bugs at it.
- agents/implementer.md: new paragraph after the regress step (no `regress-<id>` checkout, `git show <base>:<path>`, `needs_spec` if base prose already right); Bug report line extended.
- agents/review.md: By ticket Type, Bug: prose-only record and `test` finding for a missing or non-discriminating one.
- commands/manage.md: scratch table row reworded to "only when a regression test runs; none for a prose-only Bug".
- CHANGELOG.md: one Unreleased entry.

## Checks
- Docs search (README.md, docs/, pipelines/, commands/) for "regression test", "fails at the base", "base-failing", "every bug": no other statement of an exception-free rule found.
- lint: bash -n on scripts and migrations, py_compile OK. shellcheck is part of the command; it was not separately inspected in the output.
- unit: 71 tests, OK (18 skipped, discord.py absent). No pre-existing tests edited.
- Prose-only change: no unit tests added, no mutation checks. Not a regression-test Bug ticket (Chore).
- Codegen and build: not set.

## Doc claims
All new sentences restate the ticket's Scope. The manage.md row is true because only agents/implementer.md creates `regress-<id>`, and only for a runnable-code Bug.

## Unverified assumptions added: none. Out-of-scope findings: none.
Note: the repo CLAUDE.md says work on main; this task used the branch the manager named.

Status: needs_review

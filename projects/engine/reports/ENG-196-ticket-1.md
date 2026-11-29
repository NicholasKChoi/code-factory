# ENG-196 ticket report 1

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-196-chore-tag-follows-chore-test.md`

Summary: "Tag a backlog item `(standalone chore)` only under the ticket agent's Chore test". Component commands, Type Chore (unchanged), Milestone none, Priority medium, Risk standard (adjacent invariant "Rules agree across agents"), about 12 lines of prose, no dependencies. Scope: the Triage paragraph in `commands/manage.md`, the recommended-pipeline sentence in `agents/discovery.md`, and the backlog-pairing sentence in `agents/retro.md` Propose. Each gets the ticket agent's chore test (nothing the owner or a user sees changes, no pre-existing test assertion edited). New visible behavior, however small, is a milestone. A fix for visible wrong behavior is a bug. Criteria are review-checked prose, plus tests and lint unchanged. Source carries `GitHub issue #261`.

Chore test: the change is prompt prose only and alters no behavior of a product the factory builds, so it stays a Chore. No retype.

Diagrams: none (single-component, outside the control loop).

Open questions: none. Overlap: no open ticket edits the Triage, discovery recommended-pipeline, or retro Propose text (ENG-165, the source of the Chore test, is already integrated). No Depends-on set.

Lint: `ticket-lint.py` shows no errors. It has two `review-only` warnings on the prose-text criteria, which stand because no test can run prompt text (and CLAUDE.md forbids wording tests).

Notes: `CHANGELOG.md` does not exist at origin/main, so no entry is scoped. `gh issue view 261` without `--json` failed on a Projects-classic deprecation error; the issue body was read with `--json`.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-196-chore-tag-follows-chore-test.md
risk: standard
questions: 0

# ENG-026: Add .gitattributes so CHANGELOG.md merges as union

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: none
- **Unverified assumptions**: git's built-in `union` merge driver keeps both sides' added lines without a conflict marker during `git rebase` and `git merge`, for two branches that each add a different bullet under `## Unreleased`
- **LOC estimate**: 1 (one line in a new `.gitattributes`; no business logic)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md standalone chore (retro 2026-11-15, pattern 5: three CHANGELOG-only rebases and an ENG-005 rework)

## Context

CLAUDE.md requires every change to add a bullet to `## Unreleased` in `CHANGELOG.md`, so parallel branches
all edit the same hunk and each later rebase stops on a text conflict that has no real resolution. The
`union` merge driver resolves this by keeping the lines from both sides. `origin/main` has no
`.gitattributes` today.

## Scope

- Add `.gitattributes` at the repo root with a rule that sets `CHANGELOG.md merge=union`.
- No behavior the owner sees changes: no script, command, agent, or template is edited.
- If a doc describes how CHANGELOG conflicts are resolved (grep README.md, docs/, CLAUDE.md, `pipelines/`,
  `agents/rebase*` for "CHANGELOG"), fix any statement the rule makes untrue; the implementer reports the
  grep result.
- Add a bullet to `## Unreleased` in `CHANGELOG.md`.

**Out of scope:** other files under union merge; reordering or deduplicating CHANGELOG entries; changing
the rebase agent.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `git check-attr merge -- CHANGELOG.md` reports `union` in a checkout of the branch, and reports `unspecified` for other files such as `README.md`.
- [ ] Two scratch branches off one base that each add a different bullet under `## Unreleased` in `CHANGELOG.md` rebase onto each other with no conflict, and the result keeps both bullets (the implementer runs this in a scratch repo and records it in the report; the check fails without `.gitattributes`).
- [ ] Pre-existing tests keep their assertions; `commands.lint` and `commands.unit` pass unchanged.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Rework 1 - 2026-11-15 (babysit, text)

### Findings
- CHANGELOG.md line 3 (text): the new bullet contains the literal "## Unreleased", so the acceptance tests (test_checkout.py:1548, :1577), which split on "## Unreleased", cut the section short and CI fails (PR #57, run 43773629253).

### Required fixes
- [ ] (text) Reword the CHANGELOG bullet so it does not contain the string "## Unreleased" (say "the Unreleased section" instead). Change nothing else.

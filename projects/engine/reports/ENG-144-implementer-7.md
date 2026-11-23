# ENG-144 implementer report 7

- Ticket ENG-144, branch eng-144-fold-mechanical-spec-gaps, tip f0539d22f4bdb387a6b82002b9de17c200c2ed3d, base origin/main 3af2768.
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-144-fold-mechanical-spec-gaps

## Files touched
- agents/ticket.md: Lint skip sentence reworded; new every-risk listing paragraph (searches behind spec-gate items 2, 11, 17, list sites in Scope, whole-pattern search in Re-spec); Re-spec step 2 `mechanical` path.
- agents/spec-gate.md: items 2, 11, 17 name every missing site in one report; Report back Gaps defines `mechanical`.
- commands/manage.md: Risk and model choice `ticket` row holds the one re-spec condition; Owner answers (both model statements) and Re-spec route defer to it.
- CHANGELOG.md: one Unreleased entry.

## Tests
- `python3 -m unittest discover -s tests/acceptance`: 653 tests, OK. No tests added or edited (prose only, per ticket). bot unit suite not run separately (no code touched).
- Lint: `bash -n` on scripts and migrations, `py_compile` on all python: clean. `shellcheck` produced no output (clean or absent). Full `ticket-lint.py` on the ticket produced no output. Codegen/build: not set.

## Doc claims
- ticket.md: "For a `low` ticket this listing is how items 2, 11 and 17 of the self-check are met." (ticket Scope text.)
- manage.md `ticket` row: sonnet iff every finding is a decided answer, design change, tech-lead test case, or `mechanical` gap.
- manage.md Owner answers: "an answer plus only `mechanical` gaps runs on `sonnet`" follows from that row.

## Bug/mutation/pinned
Not applicable (Chore, prose only, no tests).

## Invariant check
Rules agree across agents: the `mechanical` mark and the model condition appear in spec-gate, ticket, and manage consistently; grep found no other statement of the gap format, skip sentence, or re-spec model in agents/commands/pipelines/references/docs. Merging gating and plugin paths untouched.

## Unverified assumptions added
None.

## Out-of-scope findings
None. Note: local `main` (7e40174) was behind origin/main (3af2768); the branch is based on origin/main.

## Status
needs_review

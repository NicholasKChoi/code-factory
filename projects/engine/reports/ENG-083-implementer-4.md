# ENG-083 implementer report 4

- Branch eng-083-ticket-lint-invariants-none, tip 25e0e27c1b10fa90b1c0fe2606ed12f97a69de7f, base a5d6e8e (origin/main).
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-083-ticket-lint-invariants-none

## Files
- scripts/ticket-lint.py: `invariants` check (glob_regex, read_invariants, scope_paths, find_invariants), `--invariants` arg, docstring.
- agents/ticket.md: Lint section names the new check.
- CHANGELOG.md: Unreleased entry.
- tests/acceptance/test_ticket_lint_invariants.py: 7 tests (new).

## Tests
- New file 7/7 pass; full acceptance 374 pass; bot unit 74 pass (21 skipped, no discord.py); py_compile passes (lint command's bash -n/shellcheck parts cover no changed .sh file). templates/ticket.md lints clean (exit 0).
- Invariants encoded: glob semantics (table of 14 paths), non-matches (no glob, no Paths line, after Out of scope, space token, comment example), unchanged mention still fires, file:symbol, explicit file vs state dir vs none.
- No pre-existing tests edited. No pinned engine outputs.

## Mutation checks (all undone)
- `*` -> `[^/]*.*` (glob_regex): fails rows scripts/sub/x.sh, scripts/sub/state.sh.
- `?` -> `.`: fails row q//.py.
- re.escape(c) -> c: initially survived (rows had no slash-less path); added x/a.sh vs x/absh; now fails x/absh.
- drop Out-of-scope split: fails "only after the out-of-scope marker" case.
- drop `:symbol` strip: fails file:symbol test.
- drop space-token exclusion: initially survived; added `**/run.sh` glob and `bash scripts/run.sh` token; now fails "token with a space".
- fullmatch -> match: initially survived; added x/a.sh.bak row; now fails it.
- skip Paths-line entries: fails explicit-file, symbol, dir/** rows.
- explicit file ignored: fails explicit-file test.
- drop comment blanking: fails "only the comment example glob" case.
- The `not template` guard: no break fails a test, because the template's Invariants value is not exactly `none`; kept per the ticket's "skipped for the template" and harmless.
- Unchanged-mention test and the listing-passes assertion rely on the same path; the unchanged test was not separately mutated.

## Doc claims
- agents/ticket.md: "It also errors on `Invariants: none` when a backticked path in Scope (before `**Out of scope:**`) matches the `Paths:` globs of an INVARIANTS.md entry." True per scripts/ticket-lint.py lint().
- Module docstring and CHANGELOG state the same, plus the "skipped when neither exists" fallback (find_invariants returns None, entries empty).

## Invariants
- Merging stays gated: no gh calls added. Rules agree: grep shows only agents/ticket.md describes lint checks (manage.md lines only say to run the script).
- No migration needed (no REPO.md field or state format change).

## Unverified assumptions added: none. Out-of-scope findings: none.

Status: needs_review

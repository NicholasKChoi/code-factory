# ENG-083: ticket-lint errors on `Invariants: none` when a Scope path matches an invariant's Paths

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Merging stays gated (`scripts/**` covers `scripts/ticket-lint.py`; the change adds no gh call); Rules agree across agents (`agents/ticket.md` describes what the lint checks)
- **Unverified assumptions**: none
- **LOC estimate**: 60 (scripts/ticket-lint.py: INVARIANTS.md parser, glob matcher, Scope path extractor, one check; tests and docs excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #74; discovery report reports/discovery/standalone-2026-11-17-3.md

## Context

`templates/ticket.md` and `agents/ticket.md` require the `Invariants` field to list every INVARIANTS.md entry whose `Paths:` match the files the ticket touches, but a ticket author can write `none` while Scope names a guarded file, and nothing catches it until a later gate. `scripts/ticket-lint.py` already runs as the author's last step (agents/ticket.md Lint) and reads only the ticket and an optional graph, so it cannot see INVARIANTS.md. This is a Chore: it adds a lint check and changes no behavior the owner sees in a product.

## Scope

- `scripts/ticket-lint.py`: add a check, rule name `invariants`, reported as an error (not a warning) by the existing `Report`, on the `Invariants` header line:
  - It fires when the `Invariants` value is exactly `none` and at least one path named in the ticket's `## Scope` section matches the `Paths:` globs of at least one INVARIANTS.md entry. The message names the Scope path and the invariant's title.
  - Any other `Invariants` value passes; the check does not judge whether the listed entries are the right ones.
  - INVARIANTS.md source: an optional `--invariants <INVARIANTS.md>` argument. When absent, the script uses `INVARIANTS.md` in the state dir inferred from the ticket path (`<state>/projects/<slug>/tickets/<file>`, so three directories above the tickets dir) when that file exists; when none is found the check is skipped silently. This keeps the blank `templates/ticket.md` and tickets linted outside a state dir (the existing ticket-lint unit tests under bot/tests) unaffected.
  - Parse entries as the `##` blocks of INVARIANTS.md with HTML comments blanked first (the file's own `Example:` comment holds a `Paths:` line that must not count). An entry's `Paths:` line is a comma-separated list of globs. An entry with no `Paths:` line applies everywhere and is not a path match.
  - Glob rule: `**` matches any characters including `/`; `*` and `?` do not cross `/`; anything else is literal. Python's `fnmatch` treats `*` as crossing `/`, so a small translator to a regex is needed.
  - Scope paths: backtick-quoted tokens in the `## Scope` body that look like a repo path (contain `/`, or end in a file extension); a trailing `:<symbol>` is dropped. Any such token counts, including one the Scope mentions as unchanged; only text after the `**Out of scope:**` marker is excluded. A token containing a space (for example a backticked `bash scripts/x.sh` command) is not a path and never matches a glob.
  - Older tickets with `Invariants: none` that name guarded paths are not retro-fixed; the check runs when a ticket is authored or re-specced, and no migration or sweep edits existing tickets.
  - Skipped for the template (`# <ID>:` title), like the other value checks.
  - Update the module docstring's usage line and description for the new argument and check.
- `agents/ticket.md` (Lint section, where the script's checks are described): the statement of what the lint checks becomes incomplete; add the `Invariants: none` check. Scope names no replacement wording.
- `CHANGELOG.md`: an entry under `## Unreleased`.
- Tests: new `tests/acceptance/test_ticket_lint_invariants.py` on `fixture.py` `ScratchCase`, running the script as a subprocess against a ticket and an INVARIANTS.md written in the scratch state dir. A test of the changed behavior gets the new expectation; the existing ticket-lint unit tests under bot/tests keep their assertions (a search found none that depend on the change, since they lint tickets in a temp dir with no INVARIANTS.md).

**Out of scope:** judging that a non-`none` `Invariants` value names the right entries; `Paths:` handling for LESSONS.md or spec-checklist.md; wiring the check into `commands/manage.md` (the manager already runs the script on every ticket); changing any other lint rule.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] A ticket with `Invariants: none` whose Scope names a path matching a `Paths:` glob of an INVARIANTS.md entry exits 1 with an `invariants` error naming that path and the entry's title; the same ticket with `Invariants` listing the entry exits 0.
- [ ] Glob semantics hold (respec 1): `dir/**` matches `dir/a.py` and `dir/a/b/c.py` but not `other/a.py`; `scripts/*.sh` matches `scripts/x.sh` but not `scripts/sub/x.sh` (a test fails if `*` is translated to match slashes); `scripts/*state*.sh` matches `scripts/foo-state.sh` and `scripts/state.sh` but not `scripts/foo.sh` or `scripts/sub/state.sh`; `?` matches one non-`/` character; a regex metacharacter such as `.` in a glob is literal (`a.sh` does not match `absh`).
- [ ] A path that matches no entry's glob, an entry without a `Paths:` line, and a path named only after `**Out of scope:**` each leave `Invariants: none` passing (one case per rule; a test fails if any is counted as a match). (respec 1) A backticked path that Scope mentions as unchanged but before the Out of scope marker still fires the error, and a backticked token with a space (such as `bash scripts/x.sh`) never matches, even when a glob would match its script part.
- [ ] The `Paths:` line in INVARIANTS.md's HTML-comment `Example:` block is ignored: a Scope path matching only that example glob still passes with `none`.
- [ ] `--invariants <file>` selects the file explicitly; with no argument the state dir's INVARIANTS.md is found from the ticket path; with neither available the check is skipped and the script exits as before. `templates/ticket.md` still lints clean.
- [ ] A backticked `file:symbol` token in Scope is matched on its file part.
- [ ] The module docstring and `agents/ticket.md` describe the new check; no doc still lists the lint's checks without it.
- [ ] Existing ticket-lint tests keep their assertions and pass.
- [ ] No INVARIANTS.md regressions
- [ ] (respec 1) The change edits no existing ticket file to fix an older `Invariants: none`; older tickets are linted only when next authored or re-specced.

## Open questions

none

## Re-spec 1 - 2026-11-17

- Underspecified: glob cases ("intended names"), which Scope tokens count, retro-fix of old tickets, and space-containing tokens.
- Changed: Scope and criteria 2 and 3 now give concrete match and non-match cases and the token rules; added a no-retro-fix criterion; this ticket's own Scope no longer backticks the unchanged unit-test path, which would match `bot/**`.
- Stands: all prior scope and the READY status.

## Rework 1 - 2026-11-17 (review)

Review passed at no earlier gate; bounced tip 25e0e27.

Findings:
- `tests/acceptance/test_ticket_lint_invariants.py:21,65-66`: the `scripts/*state*.sh` rows pass whatever that glob does, because `scripts/*.sh` in the same fixture entry already matches them; the criterion's non-match `scripts/foo.sh` was replaced by `scripts/foo.py`. Changing `*` to `[^/]+` at `scripts/ticket-lint.py:73` left every row passing.

Required fixes:
- [ ] Give the `*state*` glob its own fixture entry under a directory no other fixture glob covers (`Paths: s/*state*.sh`), with rows `s/foo-state.sh` match, `s/state.sh` match, `s/foo.sh` no match, `s/sub/state.sh` no match.
- [ ] Re-run the mutation check (`*` -> `[^/]+`) and confirm a row fails.
- [ ] Optional, same commit: have `lint()` call the `blank_comments` helper instead of the duplicate inline regex at `scripts/ticket-lint.py:122`.

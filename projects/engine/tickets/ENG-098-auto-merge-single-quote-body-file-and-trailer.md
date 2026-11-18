# ENG-098: Auto-merge single-quotes the body file path and the co-author trailer

- **Type**: Chore
- **Component**: commands
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated
- **Unverified assumptions**: none
- **LOC estimate**: 12 (prose in commands/manage.md Auto-merge, three pins in tests/acceptance/test_merge_message.py, one CHANGELOG bullet)
- **Depends on**: none
- **On merge**: none
- **Source**: ENG-091 review finding 18

## Context

`commands/manage.md` `### Auto-merge` tells the manager to pass the merge subject to the shell
single-quoted (each `'` written as `'\''`), but the other two values it builds into shell commands are
not: `--body-file <path>` is unquoted, and `"<trailer>"` in the `merge-message.sh prepare` call is
double-quoted. The path comes from the script's `body-file: <path>` line and lives under the factory
directory, so a path with a space splits into two arguments; a double-quoted trailer still expands
`$`, backticks, and `"` in its text. The fix is to single-quote both like the subject. The
`PROJECT_DIR` argument in the prepare call and in the `clean` call is already double-quoted and stays.
No script changes: the script's printed lines are unchanged. Prose only.

`tests/acceptance/test_merge_message.py` pins Auto-merge prose in its `PROSE` table (and the `PREPARE`
constant, which `prose_problems` also uses for the ordering check). Three pins quote text this change
rewrites, so they change with it.

## Scope

- `commands/manage.md`, `### Auto-merge`, the paragraph that gives the `merge-message.sh prepare` call:
  the `<trailer>` argument is single-quoted, and the text says a trailer containing `'` is written
  with each `'` as `'\''`. The empty-trailer case (currently `""`) is stated as an empty single-quoted
  argument. Keep the prepare call, its placeholders, and the call order otherwise unchanged.
- Same section, the `exit 0` bullet: the `--body-file` value taken from the `body-file: <path>` line is
  passed single-quoted with each `'` in it written as `'\''`, like the subject, so a path with a space
  or a shell metacharacter reaches `gh` as one argument. The example merge line shows `--subject` and
  `--body-file` quoted that way. Keep the "exactly when the script printed" rule and the `clean` rule.
- `tests/acceptance/test_merge_message.py`: pins that change (update their expected text to the new
  prose; each stays able to fail when the phrase is dropped):
  - the `PREPARE` constant (quotes the `"<trailer>"` argument; it feeds the `prepare` `PROSE` row and
    the prepare-before-ready ordering check);
  - the `PROSE` row for the `--subject "<subject>" --body-file <path>` merge-line phrase;
  - the `PROSE` row for "taken from those lines. Pass the subject to the shell single-quoted ..." (the
    sentence now covers the body file path too).
  Pins that keep their text: the `CLEAN` pin, the clean-after-merge row, the preparation-failure rows,
  the permission-paragraph row, and `TECH_LEAD_PROSE`. Add a pin for the single-quoted body file path
  and the single-quoted trailer (a row, or inside the changed rows) so dropping either quoting fails a
  test. Any other test that quotes the rewritten phrases gets the new text; the implementer lists every
  test edited.
- `CHANGELOG.md`, `## Unreleased`: add one bullet stating that Auto-merge passes the body file path and
  the co-author trailer to the shell single-quoted, as it already does the subject.
- Grep `commands/`, `agents/`, `pipelines/`, `references/`, and `README.md` for other statements of
  the prepare call or the `--body-file` merge flag (the search found `pipelines/retro.md`'s
  `gh issue create --body-file <draft>`, unrelated to Auto-merge, and the existing CHANGELOG line);
  edit one only if it contradicts the new quoting.

**Out of scope:** `scripts/merge-message.sh` and its printed lines, the Open-PR pass step 5 wording (a
sibling ticket edits that passage), Batch gate, the tech-lead title quoting, and any behavior change in
how a merge or decline is run, logged, or listed.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Auto-merge says the co-author trailer argument of the `prepare` call is single-quoted, with each `'` in it written as `'\''`, and that no trailer is an empty single-quoted argument.
- [ ] Auto-merge says the `--body-file` value taken from the script's `body-file:` line is passed single-quoted, with each `'` written as `'\''`, so a path containing a space reaches `gh` as one argument.
- [ ] Chore: no behavior the owner sees changes. Only `commands/manage.md` (Auto-merge), `tests/acceptance/test_merge_message.py`, and `CHANGELOG.md` change; the test edits are confined to the pins named in Scope, and every other pre-existing test keeps its assertions.
- [ ] A test fails when the body-file quoting sentence is removed from the Auto-merge section, and one fails when the trailer quoting is removed (mutation: delete each phrase from the section and run `python3 -m unittest discover -s tests/acceptance`).
- [ ] No doc under `commands/`, `agents/`, `pipelines/`, `references/`, or `README.md` states the prepare call or the `--body-file` merge flag unquoted in a way that contradicts the Auto-merge section.
- [ ] `CHANGELOG.md` `## Unreleased` has a bullet for this change.
- [ ] No INVARIANTS.md regressions.
- [ ] `bash -n` and `shellcheck -S warning` pass over the scripts (unchanged) and `python3 -m unittest discover -s tests/acceptance` passes.

## Open questions

none

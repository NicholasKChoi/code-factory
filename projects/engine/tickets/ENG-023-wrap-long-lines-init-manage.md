# ENG-023: Wrap the two over-100-column lines the backlog cited in commands/init.md and commands/manage.md

- **Type**: Chore
- **Component**: commands
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: none
- **Unverified assumptions**: none
- **LOC estimate**: 0 (no business logic; line-break-only rewrap of two prose lines in two markdown files)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md standalone chore, from the ENG-006 tech-lead review (finding 2)

## Context

The ENG-006 review cited two lines over 100 columns: one in `commands/init.md` and one in
`commands/manage.md`. Locate them by content at `origin/main`:

- `commands/init.md`, the line starting `(`""`) only if they say so now. The milestone scanner waits
  for a project's interview. Commit ...` (the discovery step's "Skip a scanner" paragraph). The line
  after it is `` `pushState` is true.``.
- `commands/manage.md`, the line starting `marked new or update (an update with its PR number), and
  each task's risk. When every task is `low`, ...` (the Batch gate Tech-lead item). It ends with `No`,
  which starts a sentence continuing on the next line (`blockers → record ...`).

Other lines in both files also exceed 100 columns, including one later in the same manage.md item
(`` ...) true, and rebase the open PRs above it ...``). The owner decided they stay out of scope.
Purely cosmetic: the files are prompts that agents read, and rewrapping changes no instruction.

## Scope

- The touched region in each file is the cited line plus, only when the rewrap needs it, the
  immediately following line; the reflow cascades into later lines only as far as needed to bring
  every line it touches to 100 columns or fewer. Splitting the cited line into new lines without
  touching the following line is allowed and preferred when it fits.
- Rewrap the touched region to at most 100 columns per line, breaking at word boundaries.
- Keep the continuation indent of the neighboring lines in each paragraph (three spaces in the
  manage.md numbered item, none in init.md).
- Change no wording, no word order, and no markup. Only line breaks move.
- Do not start a line with a list marker, heading marker, or table pipe.
- Leave every line outside the touched regions unchanged, including every other over-100-column line
  in both files (for example the over-100 line later in the same manage.md item) and every other file.
- No doc becomes untrue: no `init.md:<n>` or `manage.md:<n>` line citations exist in the repo; the
  implementer re-checks with `git grep` and fixes any that point at moved lines.
- The `CHANGELOG.md` entry required by CLAUDE.md goes in `## Unreleased`.

**Out of scope:** all other over-100-column lines in `commands/init.md` and `commands/manage.md`; other
files under `commands/`, `agents/`, `pipelines/`, `references/`; adding a line-length lint; rewording.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] (respec 2) Every line in each file's touched region (the cited line plus only the following
  lines the reflow needed) is 100 columns or fewer after the change.
- [ ] (respec 2) For each file, the touched region's lines, stripped of leading and trailing whitespace
  and joined with single spaces, equal the base string (the cited line plus the same following lines at
  the base, joined the same way).
- [ ] (respec 2) No line outside the touched regions changes in either file: the diff of each file
  contains only the touched region, and every other over-100-column line, including the one later in
  the same manage.md item, is byte-identical to the base.
- [ ] The markdown structure is unchanged: the count and order of headings, list items, table rows,
  and fenced blocks match the base version in both files.
- [ ] `CHANGELOG.md` has an entry under `## Unreleased`.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-15

- Underspecified: scope covered every over-100 line (about 26 in init.md, about 124 in manage.md), far
  beyond the two lines the backlog cited.
- Changed: scope and criteria narrowed, on the owner's decision, to the two cited lines (located by
  content at `origin/main`); other long lines are explicitly out of scope.
- Existing branch work: none recorded; nothing stands.

## Re-spec 2 - 2026-11-15

- Underspecified: "paragraph" was ambiguous; the manage.md item holds another over-100 line, so
  criteria 1 and 3 contradicted each other, and the `git diff -w --word-diff` check could miss a
  reorder.
- Changed: touched region defined as the cited line plus only the following lines the reflow needs;
  criterion 2 is now a joined-string equality; line numbers and column counts dropped from Context.
- Existing branch work: none recorded; nothing stands.

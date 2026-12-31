# ENG-327 ticket: re-spec 2

Ticket: `/home/user/code-factory/.claude/code-factory/projects/engine/tickets/ENG-327-inline-hubfiles-list.md`

**Read a one-line `[a, b]` list in REPO.md `hubFiles` and `criticalPaths`.** Component scripts, Bug, standard risk, about 60 lines, no dependencies, 6 behavior criteria plus the invariants check. Read at `origin/main` 0199545. `ticket-lint.py --graph --spec` exits 0 with no output. No tests were run.

## What changed

- **Spec-gate 4 gap (lines under a key that already holds a value):** Scope now rejects any line there that is not blank or a comment, for `[]`, an empty quoted string, and a one-line list. The shipped template shape, with its commented-out entry, stays accepted.
- **Same silent drop elsewhere:** Scope now says where a field ends (the next top-level key, the closing `---`, or end of file). It also rejects a flush-left non-comment line in a block (spec-gate note 1) and a second key line for the same field, whose entries are ignored today after `[]`. The repeated-key case is my addition; no finding named it.
- **Spec-gate note 2:** a line starting `- ` is always read as an entry, never as a continuation of `why:`.
- **Criterion 4** (`respec 2`): its table now covers these forms. Scope Tests adds the accepted case of comments and blank lines under a value key.

## Diagrams

None; the change is in one component and outside the core control loop.

## Open questions

None.

## Overlap

No sibling overlap warned. ENG-328 (the guide docs for these fields) depends on this ticket. Its ticket file was not re-read in this pass.

## Verdict
verdict: WRITTEN
ticket: /home/user/code-factory/.claude/code-factory/projects/engine/tickets/ENG-327-inline-hubfiles-list.md
risk: standard
questions: 0

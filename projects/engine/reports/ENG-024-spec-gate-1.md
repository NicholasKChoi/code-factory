# ENG-024 spec-gate 1

Verdict: NEEDS_SPEC

## Gaps

1. **Scope / On merge / Acceptance criteria 1-2 (owner)**: The change is already applied. Commit 5a4f71e in the state repo ("apply state-only chores (criticalPaths, CI text, review checklist, lesson)") already put both texts in place.
   - `$FACTORY_DIR/REPO.md` `### Scripts` (lines 168-171) already holds the destructive-step bullet after the `git add -u` bullet. It names `|| true`, `grep -c` or an empty-output test, and `wait $!` after a process substitution, and ends "Report every site in one round."
   - `$FACTORY_DIR/LESSONS.md` (line 10) already holds the fails-closed entry with Why, `Paths: scripts/**, migrations/**`, and Retire when. This was the only entry I read in the file.
   - Both acceptance criteria therefore hold before anything runs. Applying On merge again would add a duplicate bullet and a duplicate lesson, and the implementer would have to guess whether to skip, replace, or append.
   - Fix: the owner closes ENG-024 as already applied and removes it from TASK-GRAPH and BACKLOG. If the live wording should differ from the retro text, rewrite the ticket as an edit of the existing bullet and entry, naming the required content. As written it would also leave the stale "when the command it reads fails" phrasing the retro proposed out of the live entry.
2. **Acceptance criterion 3 (minor)**: "Pre-existing tests keep their assertions" is vacuous for a state-file-only change. Replace it with "no file under the code repo changes except an optional CHANGELOG line".
3. **Metadata**: The TASK-GRAPH row lists no Component. The ticket says `scripts` but the change edits factory state, not `scripts/`.

## Checks with no gap

- Open questions: none.
- Invariants: none apply; no code is touched.
- Risk: low is correct.
- Diagrams: not needed.
- Dependencies: none.
- On merge: the field format is fine, but see gap 1.
- Retro source: the retro's pattern 2 matches the ticket's cited evidence.

## Notes

I read only origin-independent state files, because the change involves no code. No scratch checkout was made.

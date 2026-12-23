# ENG-316 ticket report (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-316-simplify-rebases-independent-members.md

## Summary

ENG-316 "Simplify rebases a batch member only onto the member it depends on" (Bug, component scripts, Milestone none, Risk standard, about 45 LOC, Depends on ENG-279, ENG-281, ENG-283, ENG-284; no branch exists yet). Re-specced from the spec-gate-2 gap, which said the brief line's new format was never stated. Scope now opens with a **brief line contract**: `<branch> <checkout> trim|skip|rebase`, then one trailing `base=<lower branch>` field when the member has a base in the brief. A member with no base keeps today's three fields exactly. The `gate.py` header, `agents/simplify.md` Inputs, the `prs.md` row and the tests all state this one rule.

While re-exploring I found that `simplified` stores the relaunch range as `(branch, mark)` pairs in `g.d["range"]` and passes three args per member to `simplify-proof.py`. Scope therefore says the base is computed when the brief is built and is not stored in gate state, so the state format, the migration, and the proof script's arguments all stay as they are.

The stale-doc sites are now required edits, not conditional ones:
- `agents/simplify.md`: the description line, the three Inputs bullets, and Trim step 2.
- `scripts/simplify-proof.py`: the header sentence about `rebase` lines.
- `scripts/gate.py`: the header line `action: launch simplify`.
- `references/manage/prs.md`: the Batch gate `launch simplify` row.

Criteria 1-5 are tagged `(respec 1)` and now assert the `base=` form:
- two members (dependent);
- three members (top depends on bottom, not middle);
- independent members (three fields only);
- relaunch with an out-of-range dependency;
- a prose scenario using `eng-b <checkout> trim base=eng-a`.

I added a `## Re-spec 1 - 2026-12-22` section.

Diagrams: none. The template's "no diagram required" sentence stands.

Open questions: none.

Overlap: no ticket overlaps on the files Scope changes. At first, ticket-lint warned `sibling-overlap` on `README.md` with ENG-285/287/293/294/295/302/304/305/308/309/310. `README.md` appeared only in the list of locations that were searched, never as a file to edit. I took it out of backticks and the re-run is clean.

Lint: `ticket-lint.py --graph --spec /home/choin/git/code-factory origin/main <ticket>` exits 0 with no output. The Risk is standard, so I skipped the spec-gate self-check list; spec-gate runs it.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-316-simplify-rebases-independent-members.md
risk: standard
questions: 0

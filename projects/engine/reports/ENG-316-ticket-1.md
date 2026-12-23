# ENG-316 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-316-simplify-rebases-independent-members.md

Summary: Bug, Component scripts, Milestone none, Risk standard, about 40 LOC, no dependencies. Cause: `agents/simplify.md` rebases "the next member up" with member order as its only input, and `scripts/gate.py` `launch_simplify` gives it no dependency data, so independent members get stacked (and an upper that depends on a non-adjacent lower is rebased onto the wrong member). Fix chosen at both ends: `gate.py` adds to each brief line the branch of the lower member it directly depends on (last bottom-up, as `batch.py` `Gate.base` does; none when independent or when the dependency is outside the brief, including relaunch ranges), and `simplify.md` rebases a member only onto the base its line names. Criteria: four `test_gate.py` brief cases (dependent names base, non-adjacent dependency, independent names none, relaunch out-of-range names none) plus a prose-only input scenario for `simplify.md`.

Diagrams: none (single component).

Open questions: none.

Overlaps (lint `sibling-overlap`, left standing): ENG-283 (`gate.py`, `batch.py` mention, `test_gate.py`: it only renames `checkout.sh` messages, different sections), ENG-279/281/284 (`references/manage/prs.md`: my edit there is conditional and a different row). They can run in parallel; a merge conflict is at most textual.

Docs line: `references/manage/prs.md` Batch gate actions table; no doc states the rebase rule, so no docs item proposed.

Lint: only sibling-overlap warnings remain. No scratch checkout made.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-316-simplify-rebases-independent-members.md
risk: standard
questions: 0

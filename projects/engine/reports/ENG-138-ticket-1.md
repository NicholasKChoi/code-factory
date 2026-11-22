# ENG-138 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-138-mutation-record-covers-untracked-files-and-fails-closed.md

Summary: Bug, component scripts, standard risk, about 40 LOC, Depends on ENG-129. The record command is not in the agent files. It is in `references/common.md` Tests, mutation steps 1 and 5. The agents' Report back lines only describe it ("status listing and tracked-diff hash"). The ticket adds `scripts/tree-record.sh <dir>` (status listing plus one hash over tracked diff and untracked contents, `pipefail`, `git -C`, non-zero with no hash on failure), makes common.md call it, rewords the two agent report bullets, adds an allow rule in `scripts/allow.sh`, and adds `tests/acceptance/test_tree_record.py`. Criteria: untracked-content edit changes the hash, ignored files do not, a non-git or missing dir exits non-zero with no hash, output is stable on an unchanged tree, the three prose spots agree, and the allow-coverage test passes.

Depends on ENG-129 because its tip (eng-129-mutation-record-keyed-by-break) rewrites the same Mutation checks bullets in `agents/implementer.md` and `agents/acceptance-test.md`. It does not touch `common.md`.

Diagrams: none (one-line no-diagram sentence).

Open questions: none.

Overlap: none with open tickets beyond ENG-129. ENG-129's CHANGELOG line mentions the "tracked-diff hash"; that is history and is left alone.

Lint: `ticket-lint.py` with `--graph` and `--spec` passes. I did not run a mutation check, since no criterion names an existing check.

## Proposed docs item

Title: `Document the mutation before/after record script`
Code: `scripts/tree-record.sh` (new in this ticket).
Claim to add: the record covers tracked changes and untracked file contents, and a failed run is never a match. Note that the contract header and `references/common.md` already hold this; a separate doc may be unnecessary.

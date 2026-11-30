# ENG-204 ticket report 3 (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-204-mutation-items-nested-repo-stderr.md

Folded in the 3 mechanical gaps:
- Added a criterion for the uninitialized submodule dir: exit 0, no `unreadable` line, and the unrecognized-kind line is not asserted either way.
- Criterion 2 now says the `at` hash changes when the link is repointed at a different path.
- Dropped `docs/guide.md` from the LOC estimate, and Scope now says no doc changes. The Context `Docs:` line stays because ticket-lint requires it on a Bug. Scope no longer names the path, which also cleared the sibling-overlap warnings.
- Also corrected the Context sentence about test coverage (the initialized-repo HEAD pin already exists in `test_mutation_items.py`) and noted that criterion 4's first half is a pin.

Appended `## Re-spec 1 - 2026-11-29`; tags are `(respec 1)`. No open questions, no diagrams. Lint: no errors or warnings.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-204-mutation-items-nested-repo-stderr.md
risk: standard
questions: 0

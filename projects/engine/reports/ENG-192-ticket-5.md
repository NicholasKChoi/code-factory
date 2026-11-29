# ENG-192 ticket (re-spec 2)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-192-tie-mutation-record-to-test-file-state.md

Applied the one [mechanical] gap and the note. No re-exploration, as the tag allows.

- Scope `scripts/mutation-items.sh`: the hash is now over the final state, meaning the sorted (path, final content) of every test file that differs from the merge-base. Modified, added (staged, tracked, or untracked) and deleted files count. A deleted file contributes its path with a deletion marker. The hash is equal before and after committing the same state.
- New criterion `(respec 2)`: the hash is equal across commit for an uncommitted edit, a staged edit and an untracked new file, with a test per case. A deleted test file changes the hash.
- Scope `agents/review.md`: one sentence on why the newest implementer report suffices. Each report's hash covers the whole range.
- Pattern search: the same diff-text wording appeared only in the Scope hash line and criterion 2, and criterion 2 is compatible with the new definition. Added a `## Re-spec 2` section.
- ticket-lint: exit 0, no output. No diagrams. Open questions: 0. Risk standard. No overlap found.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-192-tie-mutation-record-to-test-file-state.md
risk: standard
questions: 0

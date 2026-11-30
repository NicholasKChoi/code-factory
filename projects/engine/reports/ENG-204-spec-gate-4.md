# ENG-204 spec-gate report 4

ticket-lint: no errors or warnings. Base `origin/main`, read directly (no scratch checkout). The three gaps from report 2 are closed in the ticket (submodule criterion, repoint wording, LOC estimate).

## Notes

- Scope says "No doc changes" while Context still carries a `Docs: docs/guide.md GATES row` line. The row says nothing about skipped entries, so Scope is right. Drop the Docs line or say "none needed".
- The header comment (lines 18-21 of `scripts/mutation-items.sh`) says only "Another file under such a directory is named on stderr as skipped". It does not mention unreadable files, so the header stays true. The "update if untrue" clause is harmless.
- A test that makes a file unreadable with `chmod 000` cannot fail the read when the suite runs as root. The implementer should skip or use another way to make the read fail.
- Items 3-5, 7-12 and 14-17 are fine. Risk `standard` fits (no critical path).

## Spec gaps

- Acceptance criterion 3 - It says an untracked unreadable regular file prints `skipped <path>: unreadable` "and exits 0". I ran the base script on a scratch repo. An unreadable untracked non-test file (`notes.txt`) prints the line and exits 0. An unreadable untracked test file (`tests/test_a.py`, chmod 000) prints the line, then `cannot read tests/test_a.py` from `state_hash` and exits 1, which the header documents ("a changed regular test file cannot be read"). The criterion is false for a test file, and an implementer who picks a test file cannot satisfy it. The ticket is silent on which kind of file, so the implementer would guess. Fix: name the file kind, an untracked file that is not a recognized test file (for example `notes.txt` at the top level), as the case that prints the line and exits 0. Say that an unreadable test file keeps exiting 1 and is out of scope. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=1

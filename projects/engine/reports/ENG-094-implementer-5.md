# ENG-094 implementer report 5

- Branch eng-094-simplify-proof-kinds-presence-only, tip 8e5a683813390661c1ebf905b32b42a9f4a1fb59, base main (0186748).
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-094-simplify-proof-kinds-presence-only (new checkout, no own-commit check needed).

## Files
- scripts/simplify-proof.sh: a proof line whose value has no `str.isalnum` character is dropped for every kind; usage header states commit-only git verification and presence-only skill/no-change.
- tests/acceptance/test_simplify_proof.py: `test_content_free_value_is_no_proof_line` (table; first run relaunch and relaunch run stop), `test_skill_value_with_only_non_ascii_letters_is_a_proof`, `test_content_free_line_does_not_hide_a_commit_proof`.
- CHANGELOG.md: one Unreleased bullet.

## Tests
- Spec file run: `python3 -m unittest discover -s tests/acceptance -p test_simplify_proof.py`: 15 tests OK (12 pre-existing, unchanged, plus 3 new). `commands.unit`: 83 OK (21 skipped, discord.py absent). Lint command pieces (bash -n, py_compile, shellcheck -S warning): clean. No codegen or build set.
- Invariants: script still reads report and git refs only; no push/PR/merge.

## Doc claims
- Header: "A line whose value has no alphanumeric character (empty, or only punctuation or backticks) counts as no proof line." true at the `any(c.isalnum() ...)` parse check.
- Header: "Only the `commit` kind is verified against git ... `skill` and `no-change` are checked for presence only (a `no-change` value must also contain `/simplify`)" matches `verified`.
- Header: "the manager's brief, not the script, is what asks for real output" is a design statement from the ticket (script takes no such input).
- CHANGELOG bullet matches the same behavior.

## Mutation checks (all undone; tree clean)
- scripts/simplify-proof.sh parse check -> `if value:` (base behavior): fails rows "skill punctuation only", "skill doubled backtick" (ran 2 failures). The no-change and empty/whitespace/single-backtick rows are guards that pass at base, as the ticket says, so no break fails them.
- check narrowed to ASCII: fails the non-ASCII test only.
- check made to count `_`: fails row "skill underscores are not alphanumeric" (row added for this after the first run found the underscore unguarded).
- parse stops at a content-free line (`break`): fails `test_content_free_line_does_not_hide_a_commit_proof`.
- The "does not hide" test cannot fail from removing the check alone (a skill line passes either way); it guards against the content-free line dropping later lines.

## Other
- Not a Bug ticket. No pre-existing test edited. No unverified assumptions added. No out-of-scope findings.
- Status: needs_review

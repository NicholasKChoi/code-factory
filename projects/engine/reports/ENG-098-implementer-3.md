# ENG-098 implementer report 3

- Branch: eng-098-auto-merge-single-quote-body-file-and-trailer (base main, ffaa861). Tip: fd6c367ac096aa9f7fbcd8b662a25932f95bc934.
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-098-auto-merge-single-quote-body-file-and-trailer

## Files touched
- commands/manage.md (Auto-merge): prepare call takes `'<trailer>'`; text says single-quoted, each `'` as `'\''`, empty trailer is `''`; exit 0 bullet: `--subject '<subject>' --body-file '<path>'`, sentence now covers the body file path.
- tests/acceptance/test_merge_message.py: PREPARE constant, merge-line PROSE row, subject-sentence PROSE row updated; two new PROSE rows (body file path as one argument, trailer single-quoted/empty `''`).
- CHANGELOG.md: one Unreleased bullet.

## Tests
- `python3 -m unittest discover -s tests/acceptance -p test_merge_message.py`: 23 pass. Unit suite (bot/tests): 83 ran, OK, 21 skipped (discord.py absent). Not run: the full acceptance suite (acceptance-test's). Lint (bash -n, py_compile, shellcheck): no output/errors; shellcheck presence not confirmed from output. Build/codegen unset.
- Pre-existing tests edited: test_merge_message.py PREPARE, the `--subject ... --body-file` row, and the "taken from those lines" row, all per Scope. No others.

## Doc claims
- manage.md Auto-merge: "passed to the shell single-quoted, writing each `'` in it as `'\''` (an empty single-quoted argument, `''`, when it gives none)": this is guidance to the manager, pinned by the new PROSE row.
- "a path with a space or a shell metacharacter reaches gh as one argument": single quoting does this; pinned by its own row.
- Grep of commands/agents/pipelines/references/README.md: only pipelines/retro.md `--body-file <draft>` (unrelated) and manage.md prose lines that name the prepare script without quoting; none contradict.

## Mutation checks (each undone via git checkout; changes were committed first)
- Drop "and a path with a space ... one argument": failed the "body file path with a space" row.
- prepare call back to `"<trailer>"`: failed "the prepare call" and test_order_breaks_are_caught.
- Drop "(an empty single-quoted": failed the trailer row.
- `--body-file '<path>'` to unquoted: failed the merge-line row.
- "subject and the body file path to" to "subject to": failed the subject/body-file sentence row.

## Invariants
Rules agree across agents: no other statement of the prepare call or merge flag contradicts. Merging stays gated: no new merge path; prose only.

## Unverified assumptions added
None.

## Out-of-scope findings
None.

Status: needs_review

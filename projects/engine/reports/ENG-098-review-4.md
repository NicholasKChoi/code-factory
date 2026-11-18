# ENG-098 review 4

- Branch: eng-098-auto-merge-single-quote-body-file-and-trailer, tip fd6c367ac096aa9f7fbcd8b662a25932f95bc934, base origin/main.
- Mode: full review (first review of this branch).
- Verdict: **APPROVE**

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

1. Trailer single-quoted, `'` as `'\''`, empty as an empty single-quoted argument: **pass**. manage.md Auto-merge: prepare call ends `<method> '<trailer>'`, and the text reads "passed to the shell single-quoted, writing each `'` in it as `'\''` (an empty single-quoted argument, `''`, when it gives none)".
2. `--body-file` value single-quoted, `'` as `'\''`, path with a space reaches gh as one argument: **pass**. Merge line shows `--subject '<subject>' --body-file '<path>'`; the sentence reads "Pass the subject and the body file path to the shell single-quoted, writing each `'` in either as `'\''`, ... and a path with a space or a shell metacharacter reaches gh as one argument."
3. Chore, only the three named files, test edits confined to the named pins: **pass**. `git diff --stat` lists only CHANGELOG.md, commands/manage.md, tests/acceptance/test_merge_message.py. Test edits: `PREPARE` constant, the merge-line row, the "taken from those lines" row (all three named in Scope), plus two added rows. No other test assertion changed; no other test file pins any removed phrase (grep of tests/ and bot/tests for `trailer`, `body-file`, `Pass the subject`, `reach gh as text` finds only test_merge_message.py). The script and its printed lines are untouched, so no behavior the owner sees changes beyond the manager's quoting the ticket calls for.
4. A test fails when the body-file quoting or the trailer quoting is removed: **pass** (by reading plus the implementer's mutation record). Body file: pinned by the merge-line row (`--body-file '<path>'`), the sentence row ("the subject and the body file path to the shell single-quoted"), and the new "one argument" row. Trailer: pinned by `PREPARE` (also feeds the prepare-before-ready order check) and the new trailer row. The rows do not overlap (row 3 ends at "reach gh as text", row 4 starts at "and a path"), so `test_each_dropped_phrase_is_missing` deletes each independently. The implementer records five mutations, each failing the named row.
5. No contradicting doc: **pass**. Grep of commands/, agents/, pipelines/, references/, README.md, docs/ for `body-file`, `trailer`, `--subject`, and the prepare call finds only manage.md Auto-merge and pipelines/retro.md:37 `gh issue create ... --body-file <draft>` (unrelated, as the ticket says).
6. CHANGELOG bullet: **pass**. Its claims (path not split, trailer `$`/backticks/`"` not expanded, subject already quoted) are each true of the new prose.
7. No INVARIANTS regressions: **pass** (below).
8. Lint and acceptance pass: lint **pass** (`commands.lint` exit 0, no output, so shellcheck was present and clean). Acceptance suite: **unverified** by this gate (review runs no acceptance tests and acceptance-test does not run on a Chore); the implementer ran test_merge_message.py, 23 pass. No other test pins the changed text.

## Invariants touched

- Rules agree across agents: holds. The single-quote rule now reads the same for subject, body file path, and trailer, and matches the tech-lead title quoting wording ("writing each `'` in it as `'\''`"). No other statement of the prepare call or merge flags exists.
- Merging stays gated: holds. No new gh pr create/ready/merge path; the existing Auto-merge calls only change argument quoting.
- Plugin paths stay portable: holds (`${CLAUDE_PLUGIN_ROOT}` kept in the prepare call).

## spec-checklist

Key surfaces: no names changed. Scope: nothing out of scope (script, Open-PR step 5, Batch gate, tech-lead quoting untouched). No invented constants. Engine invariants items: rule agreement, gating, plugin paths all hold; no REPO.md field or state format change, so no migration needed.

## Bot reconciliation

REPO.md has no `reviewBot` block; skipped.

## Conventions

- New PROSE rows follow the table's `(phrase, why)` shape and line-continuation style of the existing rows (test_merge_message.py:347-369). CHANGELOG bullet matches neighbouring bullet style.
- LESSONS: CHANGELOG entry read against the whole branch diff: accurate. Script-contract lesson: the prepare call's contract is unchanged.
- Comment bar / artifact hygiene: no ticket ids or factory pointers in the diff.

## Correctness

- `'\''` is the correct POSIX idiom inside single quotes; `''` passes an empty argument exactly as `""` did, so the script's optional `[trailer]` handling is unchanged.
- Single quotes stop `$`, backticks, and `"` expansion and word splitting, so both doc claims ("reach gh as text", "reaches gh as one argument") hold.
- REPO.md review checklist, Every diff: no REPO.md field change; `${CLAUDE_PLUGIN_ROOT}` kept; rule agreement checked; CHANGELOG entry present. Engine prompts: no new step, so no new reader/writer to trace. Scripts/Bot/Hook sections: not touched.

## Non-blocking notes

- Process note: I invoked `python3 -m unittest tests/acceptance/test_merge_message.py` once by mistake (review runs no acceptance tests); it errored on import from the wrong invocation path and its result was not used for any verdict.

## Coverage

Reviewed the full diff: CHANGELOG.md, commands/manage.md (Auto-merge), tests/acceptance/test_merge_message.py (PROSE table, prose_problems, AutoMergeProseTest). UI inspection: not applicable (`commands.preview` empty, no UI). Full acceptance suite not run (gate rule).

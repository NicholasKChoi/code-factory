# ENG-162 review 8

Branch `eng-162-mutation-items-script`, tip `9e5d0c5992604c33545962bf8a5903b3ccba2e06`, base `origin/main` (e385c63, equal to the merge-base). Type: Chore, risk standard. Re-review after Rework 1. This gate (review 6) bounced the last tip `1a2c709`, and the rework changed code, so this is a full review. The delta `1a2c709..9e5d0c5` got the closest read. The rest of the branch is unchanged since review 6 and was re-checked against it.

**Verdict: REQUEST CHANGES**

## Blocking findings

1. `scripts/mutation-items.sh:42` (used at `:123`) - correctness - `ESCAPED` leaves out the backtick, so `scan` does not honour `\`` inside a JS/TS template literal. JS template literals do process backslash escapes. An escaped backtick closes the literal early, and every later backtick in the file then flips the string state. Real items after it are silently dropped, and lines inside the literal are reported as items. Probe (untracked `esc.test.ts`, base HEAD), file content ``const s = `a \` b`` / `expect(1);` / `` `; `` / `expect(2);``:
   - The script prints `esc.test.ts:2 assertion expect(1);`. That line is inside the literal.
   - The script omits `esc.test.ts:4 assertion expect(2);`. That is a real assertion.

   Why it matters: this script decides which items need a mutation row. A dropped item gets no row from the implementer and no finding from review. That is the gap this ticket exists to close. The rework 1 criterion says lines inside a JS template literal are not items. Here the state is wrong for the rest of the file, not just for one line.

   Direction:
   - Treat the backtick as escapable for JS only. Go raw strings have no escapes, and Go's `multiline` is empty anyway. One way: replace `ESCAPED` with a per-language `Lang` field, js `{"`", '"', "'"}`, py `{'"""', "'''", '"', "'"}`, go `{'"', "'"}`, sh `{'"', "'", "`"}`, and test `quote in spec.escaped` at `:123`.
   - Add a `RECOGNIZED` row: `("js escaped backtick in template literal", "s.test.ts", "const s = `a \\` b\nexpect(1);\n`;\nexpect(2);\n", [(4, "assertion")])`.
     - Precondition: the literal opens on line 1 and holds an escaped backtick before it closes on line 3.
     - Before the fix the script prints `["s.test.ts:2 assertion expect(1);"]`. After the fix it prints `["s.test.ts:4 assertion expect(2);"]`.
     - It fails again when the backtick is removed from the JS escape set (the break to record).
   - Record that break in the implementer's table, against `:122` for the new row.

## Spec gaps

None.

## Acceptance criteria

- Recognition per language and per pattern, new-side lines: pass. Covered by `test_every_recognition_pattern_in_a_new_untracked_file` and `test_lines_are_new_side_numbers_of_the_added_lines`, with per-pattern breaks in `ENG-162-implementer-7.md`.
- Untracked new test file read: pass.
- New copy of a removed assertion vs a pure move: pass (`test_new_copy_of_a_removed_assertion_is_still_an_item`). The text-equality alternative `text in left` is recorded.
- allow.sh rule and test_allow_coverage: pass by code read (`scripts/allow.sh:68`, header list updated). The implementer recorded `test_allow_coverage` OK. Review did not run it.
- (rework 1) Base changed after the fork: pass. `test_base_changes_after_the_fork_are_not_items` guards at `:137` that the base tip differs from the merge-base. The two-dot alternative (merge-base line dropped at `:27`) fails it at `:138`.
- (rework 1) Lines inside a Python triple-quoted string or a JS template literal: pass for the criterion's probe (`RECOGNIZED` rows `:79`-`:81`, each broken). Escaped backticks still break it (finding 1).
- Changed assertion printed: pass.
- Move or re-indent prints none: pass.
- Non-test-only or empty diff prints nothing; a mixed diff lists test files only: pass. `:130` now has a recorded break.
- Unrecognized kind named on stderr, exit 0: pass. `:183`, `:184`, `:185` each have their own break.
- Exit codes 2 and 1 with empty stdout: pass. Every row and assertion has a recorded break.
- implementer.md Mutation checks table, no "one entry per break": pass (unchanged since review 6).
- review.md Contract compares the table with the script output: pass. The range is now right, since the script resolves the merge-base.
- guide.md GATES row: pass.
- `bash -n`, shellcheck, `commands.lint`: pass (run here, clean, shellcheck present). `commands.acceptance`: unverified, because this gate does not run it. The implementer recorded the single spec plus `test_allow_coverage` as 30 OK.
- No INVARIANTS.md regressions: pass.

Chore check: the diff edits no pre-existing test, and nothing the owner sees changes. Holds.

Mutation record check:
- I ran `mutation-items.sh` on the task checkout against `origin/main` (clean tree, HEAD 9e5d0c5). It prints 33 items. Every one has a row in `ENG-162-implementer-7.md` whose failing line is its own.
- `:137` (the base-tip-differs guard) is failed only by a test-setup break. I accept that: it is the data-condition guard that the criterion and common.md Tests require, and it fails on its own assertion.
- The fixture strings no longer produce spurious items, so the review 6 over-recognition is fixed on this spec.

## Invariants

- Rules agree across agents: holds. No prompt changed in the delta, and implementer.md and review.md still agree on the unit.
- Merging stays gated: holds (the script calls no `gh`).
- Plugin paths stay portable: holds.
- State upgrades: not touched.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

1. `scripts/mutation-items.sh:133`: a JS regex literal holding a backtick (``/`/``) opens a template literal. Probe: in ``const r = /`/;`` / `expect(3);`, line 2 is dropped. Telling a regex literal from division needs a tokenizer, so this is a known limit. A one-line header mention would help.
2. `scripts/mutation-items.sh:154`: the line that closes a multi-line string is skipped whole, so code after the closing quote on that line (`` `; expect(x)``) is not classified. Rare.
3. `scripts/mutation-items.sh:27`: the new `no merge-base` exit 1 has no acceptance case. The implementer flagged this, and no criterion names it.
4. `scripts/mutation-items.sh:11`: the header line is about 135 characters, while its neighbours wrap near 105. Rewrap it.
5. Carried from review 6: unanchored `\bself\.assert\w*\(` matches inside comments and strings (the patterns run on `text`, not `code`). Go raw strings and shell heredocs are not tracked; the implementer noted this as out of scope.

## Coverage

- Reviewed: `scripts/mutation-items.sh` (whole file), `tests/acceptance/test_mutation_items.py` (whole file), `CHANGELOG.md`, `scripts/allow.sh`, `agents/implementer.md`, `agents/review.md`, `docs/guide.md`, and `ENG-162-implementer-7.md` (the Mutation checks table against the script's output).
- Ran `commands.lint` (clean).
- Ran the script on the task checkout and the scratch (same 33 items).
- Ran one probe script in a throwaway `mktemp` repo, since removed.
- No UI and no `commands.preview`, so no UI inspection. No LSP.
- Applied the REPO.md Review checklist: Every diff, Scripts, and Engine prompts.

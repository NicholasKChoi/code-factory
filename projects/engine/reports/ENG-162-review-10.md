# ENG-162 review 10

Branch `eng-162-mutation-items-script`, tip `5ac258559de69060eab909b9aaa4700c294c1694`, base `origin/main` (e385c63, which is also the merge-base). Type: Chore, risk standard. This is the review after Rework 2, run in full. The delta `9e5d0c5..5ac2585` changes only `scripts/mutation-items.sh` (the per-language `escaped` field and its use in `scan`) and `tests/acceptance/test_mutation_items.py` (one new `RECOGNIZED` row). The rest of the branch is the same as at review 8, and I re-read it against the contract.

**Verdict: APPROVE**

## Blocking findings

None.

## Rework 2 required fixes

- Per-language escape set: landed. `scripts/mutation-items.sh:38` adds the `escaped` field, the global `ESCAPED` is gone, and `:122` tests `quote in spec.escaped`. The sets match the direction: js `` ` `` `"` `'`; py `"""` `'''` `"` `'`; go `"` `'`; sh `"` `'` `` ` ``.
- New `RECOGNIZED` row: landed verbatim at `test_mutation_items.py:82-83`.
- Break recorded: `ENG-162-implementer-9.md` removes the backtick from the js escape set, and the row fails at `:124` (`['s.test.ts:2 assertion expect(1);'] != ['s.test.ts:4 assertion expect(2);']`). That is the row's own subTest assertion. The report gives the row as `:81`; it is at `:82`. I count that as a cosmetic slip.
- Probe in a throwaway repo (since removed): ``const s = `a \` b`` / `expect(1);` / `` `; `` / `expect(2);`, followed by ``const t = `x\\`;`` / `expect(3);`. It prints exactly `e.test.ts:4` and `e.test.ts:6`. So an escaped backtick no longer closes the literal, and an escaped backslash before a closing backtick still closes it.

## Spec gaps

None.

## Acceptance criteria

- Recognition per language and per pattern, new-side lines: pass. The per-pattern breaks are in `ENG-162-implementer-7.md`. Those breaks edit pattern regexes and the `multiline` sets. The Rework 2 change does not touch that code, so the records still match. Test-file line numbers after `:81` moved down by 2: `:122` is now `:124`.
- Untracked new test file read: pass.
- New copy of a removed assertion vs a pure move: pass.
- allow.sh rule and test_allow_coverage: pass by reading the code (`scripts/allow.sh:68`, header list updated). The implementer recorded the run as OK; I did not run it.
- (rework 1) Base changed after the fork: pass (`:134-140`, guarded at `:139`).
- (rework 1) Lines inside a Python triple-quoted string or a JS template literal: pass (rows `:79`-`:83`). The escaped-backtick case now holds too.
- Changed assertion printed: pass.
- Move or re-indent prints none: pass.
- Non-test-only or empty diff prints nothing; a mixed diff lists test files only: pass.
- Unrecognized kind named on stderr, exit 0: pass.
- Exit codes 2 and 1 with empty stdout: pass.
- implementer.md Mutation checks table, no "one entry per break": pass.
- review.md Contract compares the table with the script output: pass.
- guide.md GATES row names `mutation-items.sh`: pass.
- `bash -n`, shellcheck, `commands.lint`: pass. I ran them here, shellcheck is installed at `/usr/bin/shellcheck`, and the output was clean. `commands.acceptance`: unverified, because this gate does not run it. The implementer recorded 30 OK for `test_mutation_items` plus `test_allow_coverage`.
- No INVARIANTS.md regressions: pass.

Chore check: the diff edits no pre-existing test, and nothing the owner sees changes. Holds.

Mutation record check:
- I ran `mutation-items.sh` on the scratch at the tip against `origin/main`. It prints 33 items, the same count as at review 8.
- The new RECOGNIZED row is not a printed item, because a plain list literal is not a recognized table. The one printed item the delta affects is the `:124` assertion. It has a failing break of its own in implementer-9, against the row the delta adds.
- Every other item keeps its row in implementer-7. Their breaks target code the delta did not change.

## Invariants

- Rules agree across agents: holds. The delta changes no prompt, and implementer.md and review.md agree on the unit (each test, row, claimed case, assertion).
- Merging stays gated: holds (no `gh` calls).
- Plugin paths stay portable: holds (both prompts use `${CLAUDE_PLUGIN_ROOT}/scripts/mutation-items.sh`).
- State upgrades: not touched.

## Bot reconciliation

REPO.md has no `reviewBot` block, so I skipped this section.

## Non-blocking notes

1. `scripts/mutation-items.sh:63`: the sh escape set lists `'`, but a shell single-quoted string does not process backslashes. There is no visible effect today: `sh` has no `multiline` set and no table, and patterns match on `text`, not `code`. It would matter only if shell string state ever carried across lines or fed a table.
2. Carried from review 8 and still open:
   - A JS regex literal holding a backtick opens a template literal (`:132`).
   - Code after a closing multi-line quote on the same line is not classified (`:153`).
   - The `no merge-base` exit 1 has no acceptance case.
   - Header line `:11` is too long and should be rewrapped.
   - The unanchored `self.assert` pattern can match inside strings and comments.
   - Go raw strings and shell heredocs are not tracked.
3. `ENG-162-implementer-9.md` gives the new row as `:81`; it is at `:82-83`.

## Coverage

- Reviewed:
  - `scripts/mutation-items.sh` and `tests/acceptance/test_mutation_items.py`, both whole files.
  - The branch diffs of `agents/implementer.md`, `agents/review.md`, `docs/guide.md`, `CHANGELOG.md` (the whole Unreleased entry against the branch), and `scripts/allow.sh`.
  - The Mutation checks of `ENG-162-implementer-7.md` and `-9.md`.
- Ran `commands.lint` (clean), the script on the scratch (33 items), and one probe in a throwaway repo.
- Applied the REPO.md Review checklist: Every diff, Scripts, and Engine prompts. There was no UI and no `commands.preview`, so no UI inspection ran. No LSP was available.

# ENG-290 review 10

Branch `eng-290-port-agent-phase`, tip `a82a912570b7e362982f81d4948319cec420db18`, base `origin/main` 979b61a (not stacked). This re-review follows Rework 1. I bounced the prior tip `5461df4` (review 8), and the rework is not text-only. So I reviewed the delta `5461df4..a82a912` (commits `b730816` and `a82a912`) in full and checked that the Required fix landed. I also diffed the branch's test files against the base to look for a weakened test.

## Blocking findings

None.

## Required fix from review 8

- [x] `scripts/agent-phase.py:35`: `text = text.replace("\0", "")` is in place, right after the 120-character cut (`:34`) and before the encode check, as directed. The `test_phases` row `("nul dropped", payload(subagent_type="review", description="a\u0000b"), PREFIX + ": review - ab")` is at `tests/acceptance/test_agent_phase.py:55`, verbatim. The delta touches nothing else: 1 line in the script and 3 lines in the test file.

## Acceptance criteria

1-10. pass, unchanged since review 8. The delta changes no model file and no existing row. Its only code change is the NUL removal, which no model input exercises.
11. (rework 1) pass. The `.sh` at 979b61a printed `" ".join(text.split())[:120]` from Python, and bash's `$(...)` then dropped the NULs. So the cut came first and NUL removal second, and the `.py` now uses that order. `str.split()` does not treat U+0000 as whitespace, so the NULs survive the collapse and count toward the cut in both versions. Two rows pin this:
    - "nul dropped" fails when the `replace` is removed: `subprocess.run` raises "embedded null byte", the bare except swallows it, and the phase stays `before`.
    - "nul dropped after the cut" (`"\0"*10 + "x"*300` -> `docs - ` + 103 x's) fails when the NULs are removed before the cut, which gives 113 x's.

    The implementer's record has both breaks failing at `:62`, the row loop's assertion. The `hook()` helper asserts `(0, b"", b"")` on every row, so the empty stdout and stderr the criterion requires is checked too. I traced two edge cases by reading:
    - A `subagent_type` of only `"\0"` gives `<prefix>: ` in both versions.
    - `"a \0 b"` gives `a  b`, with two spaces, in both versions.
12. No INVARIANTS.md regressions: pass (see Invariants).

## Invariants

- Merging stays gated: holds. The script still runs only `lock phase` and makes no `gh` call.
- Rules agree across agents / Plugin paths stay portable / State upgrades never skipped / No owner answer lost: no prompt, template, state, or bot file is touched, so all hold.

## Mutation record

`mutation-items.sh check worktrees/eng-290-port-agent-phase origin/main ENG-290-implementer-7.md ENG-290-implementer-9.md` exited 0 with no item lines. It skipped `models/agent-phase.json` as an unrecognized kind, which is expected. Report 9's hash is current.

The two new `test_phases` rows are recorded in the extra rows of report 9's table:
- The failing line is the row's own subtest assertion.
- The "after the cut" break is the rejected alternative (removing the NULs before the cut), written as a working implementation.

The report 7 rows still stand, because no test or code they cover changed after they were recorded. The delta only adds one line after the cut in `phase_text`.

## Test files across the branch

`git diff origin/main...HEAD -- tests/` covers `models/agent-phase.json`, `test_agent_phase_model.py`, and `test_agent_phase.py`. The only change since review 8 is the two added rows. No test or assertion was removed or weakened.

## Bot reconciliation

There is no `reviewBot` block in REPO.md, so this section does not apply.

## Non-blocking notes

- `tests/acceptance/test_agent_phase.py:55`: the "nul dropped" row is on one line of about 105 characters, while neighbouring rows wrap the expected value onto a second line. This is cosmetic, and the review 8 direction dictated the row's text.
- The review 8 notes still stand: no explicit `isinstance(tool_input, dict)` check, the fs-encoding versus stdout-encoding difference, the redundant `test_the_owner_reaches_the_lock`, the three blank lines in `test_agent_phase_model.py`, and the long comment line.

## Coverage

- Reviewed: the delta in `scripts/agent-phase.py` and `tests/acceptance/test_agent_phase.py`, the base `scripts/agent-phase.sh` for the cut-then-drop order, and the branch-wide test diff.
- commands.lint passed in the review scratch: bash -n, py_compile, shellcheck, test_allow_coverage (20 OK), test_load_budget (8 OK), and migration-check (exit 0).
- REPO.md Review checklist:
  - Every diff: no REPO.md or state format change.
  - Scripts: the usage header is unchanged and still true. NUL removal is consistent with what the header says the phase text is, and no doc claim was added.
  - Engine prompts, Bot, Hook: not touched.
- UI inspection: not run, because there is no browser UI and `commands.preview` is empty.
- Not run: the acceptance and model tests (by rule). I judged them from the code and the implementer's record, which reports 134/134 modules passing at a82a912.

## Verdict
verdict: APPROVE
tip: a82a912570b7e362982f81d4948319cec420db18

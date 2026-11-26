# ENG-151 implementer (6), Rework 1

Branch `eng-151-verdict-py`, tip `2e836a03dcc45c205748a5f404585380bf7af859`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-151-verdict-py`. Status: needs_review.

## Required fixes
- [x] Failing fixtures for every uncovered cross-field rule: already committed on the branch by the interrupted run (18fdd76, ddbaa2f) in `tests/acceptance/test_verdict.py` (`test_broken_rules_name_the_rule` rows, each asserting the rule's own message; unparsed-shape rows assert their own reason). Inspected and verified by the mutation run below.
- [x] Mutation rerun, one break per item, recorded below.
- [x] `CHANGELOG.md:5` now reads "`allow.sh` always allows it, init lists it in the base rule group, and upgrade looks up its rule."

## Files touched this pass
- `scripts/verdict.py`: removed the `or not m.group(2).strip()` clause in `parse_fixes` (dead: the text is already stripped, so an empty criterion text never matches the regex; no single break could fail the `criterion: 2:` row while both guards existed).
- Earlier commits on the branch: `tests/acceptance/test_verdict.py`, `CHANGELOG.md`.

## Tests
- `python3 -m unittest discover -s tests/acceptance`: 706 pass. `python3 -m unittest discover -s bot/tests`: 113 ok (36 skipped, discord.py absent). `test_verdict.py` alone: 16 pass.
- Lint (`py_compile` of scripts/verdict.py and tests/acceptance/test_verdict.py) passes; no build or codegen set.
- No pre-existing test edited. No acceptance-spec single-file run beyond `test_verdict.py` (ran above).

## Mutation checks
Ran in scratch `mutate-eng-151` (stdlib only, no provisioning needed; scratch held the committed branch tip, plus the same one-line production edit). Driver `/tmp/eng151mut/mut.py`, one break at a time, file restored after each. `tree-record.sh` of the task checkout before and after: hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times, empty status listing both times (match). Scratch removed.

Item -> break -> failing test/row:
- test_every_agent_and_word_parses -> drop READY from spec-gate WORDS -> that test. (Also fails under V7, V8 etc. for per-word subtests.)
- test_no_trailing_newline stmt 1 -> `text.split("\n")[:-1]` always drop last line -> that test; stmt 2 -> blank line after block raises -> that test.
- test_other_agents row "APPROVE" -> remove word-set check; row "ready" -> case-insensitive word match (rejected alternative).
- test_unparsed_shapes rows: no block -> no-verdict check removed; two blocks -> `vi = verdicts[-1]` without count check; non-key line after -> prose after block skipped; heading after -> `#` lines after block skipped; verdict not first -> first-line check removed; key twice -> duplicate allowed; two fixes sections -> allowed for Required fixes; two gaps sections -> allowed for Spec gaps; fixes not last -> check removed; stray in fixes -> stray line skipped for Required fixes only; stray in gaps -> skipped for Spec gaps only. Each fails exactly its own row.
- test_missing_file -> OSError not caught.
- test_fenced_headings_are_ignored -> headings ignore fences (also fails unclosed test); test_unclosed_fence_hides_the_block -> unclosed fence treated as no fence (fails only it); test_fences_in_items text assertion -> fenced lines dropped from item text; column-0 assertion -> column-0 fence allowed.
- test_repeatable_keys...: list order -> `insert(0, ...)`; CLI order -> pairs sorted; unknown key kept in `keys` -> unknown keys not stored (ERROR); unknown key printed -> not printed; pr repeat -> `pr` not repeatable; absent list empty -> lists only for `pr` (KeyError); fixes task groups -> group never set.
- test_fix_and_gap_items: done -> inverted; text -> joined with space; task None -> task defaulted; tags -> tag from first line, and owner/mechanical swapped; gap text -> first line only; `section.fixes` -> counts gaps; `section.gaps` counts -> count only / owner counts mechanical.
- test_spec_gate_gaps_key_and_section_line: `gaps=` line -> key not printed; section line -> count only.
- test_criterion_lines: `0` -> regex `[0-9]+`; `two` -> `[^:]+` alternative (ERROR); `2:` empty text -> regex `: ?`; criteria values -> numbers dropped.
- RulesTest rows, one break each (delete the check or loosen it): disagrees (R0), ticket risk missing (R1), implementer reason (R2), APPROVE tip (R3), suite sha (R4), text-only missing (R5), text-only yes (R6), no fixes on REQUEST_CHANGES (R7), text-only off REQUEST_CHANGES (R8), IMPL_DEFECT fixes (R9), FAIL no fail (R10), groups rows split by `<=` vs `>=` set alternatives (R11, R12), unknown fail class -> `\S+` alternative (R13), PASS with fail (R14), OPENED no pr (R15), `pr` sha -> `\S+` (R16), NEEDS_SPEC gaps for review/tech-lead (R17, R18), SPEC_GAP gaps (R19), gaps section with IMPL_DEFECT / NEEDS_HUMAN_REVIEW (R20, R21), spec-gate no gaps key (R22), ticket key / questions key (R23, R24), risk value (R25), questions negative -> `-?[0-9]+` alternative (R26), questions non-numeric -> check deleted (R27), implementer tip (R28), docs rules no-op (R29), docs needs_review as reason word (R30), review REQUEST_CHANGES / NEEDS_SPEC tip (R31, R32), text-only value (R33), text-only no with all `(text)` (R34), acceptance PASS / IMPL_DEFECT tip (R35, R36), suite environment / FAIL sha / FAIL environment (R37-R39), environment on PASS / BLOCKER (R40, R41), duplicate fail task (R42), fix under no group (R43), empty group (R44), pr number 0 (R45), pr checked only on OPENED (R46). Each failed its own row (confirmed by the subtest's agent/reason in the output).
- test_allowed_shapes: review BLOCKER -> BLOCKER requires tip (R47); suite BLOCKER -> BLOCKER requires sha/env (R48); tech-lead NEEDS_HUMAN_REVIEW with pr -> pr checked only on OPENED (R46 fails the broken row; the allowed row is exercised by R47-type loosening via R16 reverse: no direct break beyond pr-loop restriction, which makes the row pass; see note); text-only yes -> `(text)` check inverted (R49, fails the allowed row).
  Note: the tech-lead allowed-shape statement (NEEDS_HUMAN_REVIEW + valid `pr:`) failed under V5 (`pr` not repeatable, 12 failures including `test_allowed_shapes`), which is the break that makes the pr line illegal on that word.
- test_usage: one arg -> `len(argv) < 1`; unknown agent -> not rejected in main; ValueError -> parse raises Unparsed.
- VerdictAllowTest -> verdict line removed from `allow.sh`.

## Doc claims
- CHANGELOG.md:5 "`allow.sh` always allows it, init lists it in the base rule group, and upgrade looks up its rule." True per `scripts/allow.sh:69`, `commands/init.md:177`, `commands/upgrade.md:38`.

## Invariants
Merging stays gated: verdict.py only reads reports. Rules agree across agents: word sets and keys unchanged. Portable paths: unchanged.

## Unverified assumptions added
None. Out-of-scope findings: none.

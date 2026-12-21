# ENG-253 review 9

- Branch `eng-253-backlog-py-match-tag-tally`, tip `b784566ee997fb832f8aeb05d7b659c874d09ce4`. Diff `origin/main...HEAD`, merge-base `3ddccee5`, two commits (`fd7fc647`, `b784566e`). Full review, risk standard, after Re-spec 2.
- Scratch: `$FACTORY_DIR/worktrees/review-eng-253-backlog-py-match-tag-tally`, removed after this report.

## Blocking findings

1. `pipelines/discovery.md:54` - invariant (Plugin paths stay portable) (text) - the new no-`PROJECT_DIR` branch sends the reader to "the match rule in the header of `scripts/backlog.py`", which is a bare repo-relative path. That branch runs only on init's First runs, and `/code-factory:init` runs in the repo the factory is being set up on, not in the plugin checkout. There, `scripts/backlog.py` does not exist, or it is some other file. So the reader cannot load the rule it is told to apply, and criterion 12's scenario (dedupe against a BACKLOG.md bullet naming `a/x.py`) rests on a file it cannot find. Every other plugin reference in pipelines/ uses `${CLAUDE_PLUGIN_ROOT}`, including line 51 of this same step, and `agents/discovery.md:18` writes this same pointer as `${CLAUDE_PLUGIN_ROOT}/scripts/backlog.py`. Direction: replace `` the header of `scripts/backlog.py` `` with `` the header of `${CLAUDE_PLUGIN_ROOT}/scripts/backlog.py` ``. Facts the sentence must keep: never call the script; no project exists; compare by hand with the BACKLOG.md bullets; in order, against BACKLOG.md as step 2 appends to it; two scanners returning the same item file it once.
2. `tests/acceptance/test_backlog.py:114` - test - `test_ticket_run_url_in_source_matches_by_number` claims two things: a ticket's Source line is read for the run id, and the run id is the run number rather than the whole URL. Criterion 3 (respec 2) names both ("a test fails if the ticket's `Source` is not read for ids or if the id is the whole URL instead of its run number"). The Mutation checks of reports 4 and 8 have item rows for :114 and :117 but no claim row for either claim. The one recorded break ("drop run-URL ids") checks neither claim on its own. Review 5 finding 3 asked for these rows, and report 8 did not add them. Direction: run these breaks and record two `claim tests/acceptance/test_backlog.py:114` rows, each failing at `tests/acceptance/test_backlog.py:117`:
   - (a) "Source read for ids": in `scripts/backlog.py:177`, drop `source` from the id text. `match ticket T-1` becomes `file`.
   - (b) "by number": in `scripts/backlog.py:122`, take the whole URL token as the run id (e.g. `("run", u)` for each `https://github.com/\S*/actions/runs/\d+\S*` match). The finding's `.../runs/777/job/3` and the Source's `.../runs/777` then differ, and `match ticket T-1` becomes `file`.
3. `tests/acceptance/test_backlog.py:208` - test - `test_missing_backlog_and_missing_ticket_file_do_not_fail` claims "missing BACKLOG.md does not fail". Criterion 6 (respec 2) says "a test fails if a missing BACKLOG.md exits 2". The record has claim rows only for the ticket-file half (:214, :215). Review 5 finding 4 asked for this row, and it is still missing. Direction: run this break and record a `claim tests/acceptance/test_backlog.py:208` row whose failing line is `tests/acceptance/test_backlog.py:58`. The break: in `scripts/backlog.py:143-146` (`bullets()`), drop the `except FileNotFoundError`, so the OSError reaches `main` and the exit code goes from 0 to 2. By reading, the test can fail this way. The ScratchCase state dir has no BACKLOG.md, and :211-212 remove one if present. Only the record is missing.

## Acceptance criteria

1. Match table rows - pass. `test_backlog.py:66-92` has one row per table row, each asserting the printed line. It includes the symbol-less item (:68), the shared symbol without a shared file (:71), the external ids (:73-79), and `name()` against a different symbol (:88). The record's claim rows for :98 cover the rejected alternatives the criterion names (a symbol-less item matches; any two non-empty sets count as shared). Row :88 has only the "matches() returns True" item-row break (note).
2. Several files, flat symbols - pass. Rows :81 and :82. Per-file pairing, run as a working rejected alternative, is recorded failing :98.
3. Extraction - pass on code and test; the record gap is finding 2. Rows :84, :86, :87, :89, :90. Source matches on `#<n>` (:106). A job URL in the finding matches a run URL in Source (:117). A file or symbol named only in Source does not match (:108-109).
4. Order and candidates - pass. A bullet beats a ticket and the first bullet wins (:145-147). A multi-line bullet reports its first line and its continuation is compared (:152). A ticket beats a board item (:158-160). Closed statuses are skipped and another project's ticket matches (:166-168). An answered item is skipped and a queued item matches, after board `list` confirms Q1 is answered and Q3 queued (:177-180).
5. Out of scope cut - pass. `scripts/backlog.py:175` is `m.group(1).split(OUT_OF_SCOPE)[0]`, the same cut as `ticket-lint.py:159`. The test at :129-134 checks the file above the paragraph matches, and that a file and an id named only in the paragraph print `file`. The rejected whole-Scope alternative is recorded failing :133. Live probe: `match <engine> 'declines.py accepts a 39-character head'` now prints `file`; at `fd7fc647` it printed `match ticket ENG-260`.
6. Board off or missing, malformed graph, missing files - pass on code (`match()` returns `file` when `board_items` returns early). :195 asserts `("file", "")` with the board off. :198 asserts the stderr line and, through the helper, exit 0, but not stdout `file` (note). The malformed row exits 2 with empty stdout (:205-206). The missing ticket file writes a stderr line (:214-215). The missing-BACKLOG.md half is finding 3.
7. tag - pass (:229-240, :244).
8. tally - pass (:248-261).
9. next.py and run-pass.py through `tag()` - pass. Both `TAG` constants are deleted, and both call `backlog.tag`. Neither `test_next.py` nor `test_run_pass.py` is in the diff, so no assertion was edited. Report 8 records both suites green; I did not rerun them.
10. `test_allow_coverage.py`, `test_load_budget.py` - pass (run inside `commands.lint`: 19 OK, 4 OK).
11. Prompt text (manage.md and the four readers) - pass. Backlog intake states no table, extraction, or count fields, and reaches them through `backlog.py` match, tag, tally, and its header. retro.md, standalone.md, and agents/discovery.md point at the script. Tag meanings, Triage, Follow-ups, Intake placement, the evidence-merge sentence, and the per-item `triage:` lines are intact.
12. discovery.md step 2, both callers - fail (finding 1). The `PROJECT_DIR` branch calls `match`, skips on a `match` line, and on exit 2 files the item and logs `issue:`. The no-`PROJECT_DIR` branch never calls the script and compares by hand, in order, against BACKLOG.md as it grows; for the scenario, that files neither `a/x.py` item. But it points at a header path that does not resolve in the repo init runs in.
13. No INVARIANTS.md regressions - fail (finding 1, Plugin paths stay portable).

## Invariants touched

- Rules agree across agents: holds. A grep of agents/, commands/, pipelines/, references/, docs/, and README.md finds the match rule and the count line stated only in the `scripts/backlog.py` header, with every former statement pointing to it. agents/discovery.md's ticket-text list now says Scope above `**Out of scope:**`, which agrees with `tickets()`.
- Merging stays gated: holds (no gh pr call added).
- Plugin paths stay portable: violated at `pipelines/discovery.md:54` (finding 1). The other new calls use `${CLAUDE_PLUGIN_ROOT}`.
- State upgrades are never skipped: not touched.

## Spec checklist

Contracts (Key surfaces): no surface renamed. Scope: nothing out of scope is implemented; `MANAGE_LIMIT` is untouched; no open questions. Naming: fine. Engine invariants: see above; the plugin-path item fails (finding 1). No migration needed.

## Mutation record

I ran `mutation-items.sh check <task checkout> origin/main reports/ENG-253-implementer-4.md reports/ENG-253-implementer-8.md`. It exited 0 with no output: every listed item has an item row with a failing line, and report 8's hash (`cee7e7c115eac504`) is current. No acceptance-test report exists for this ticket, so I passed no `--skip-hash` or `--skip-item`. Reading the claim rows against the test names found the gaps in findings 2 and 3. The new rows for :129-134 and :177 cite assertions that check their claims. The :177 precondition break (`board.py` promotes all queued items) fails the precondition assertion itself.

## Lint

I ran `commands.lint` in the scratch through run.sh (`bash -n`, `py_compile`, shellcheck, `test_allow_coverage.py` 19 OK, `test_load_budget.py` 4 OK, `migration-check.sh`). All clean.

## Bot reconciliation

REPO.md has no `reviewBot` block, so I skipped this section.

## Non-blocking notes

- `scripts/backlog.py:175` cuts at the first occurrence of the literal `**Out of scope:**`. A Scope that quotes the marker in prose before its real paragraph is cut early. ENG-253's own Scope does this in its Candidates bullet. The result is a missed match, which files a duplicate (the cheap failure the design accepts), and `ticket-lint.py:159` cuts the same way, as the ticket asks.
- `tests/acceptance/test_backlog.py:198`: criterion 6 says stdout is `file` with `questionBoard: true` and no QUESTIONS.md. The assertion checks only stderr. `out, err = self.match("a/x.py")`, then asserting `out == "file"` and `"QUESTIONS.md" in err`, would close it.
- Row :88 (`name()` against another name) is recorded only through the "matches() returns True first" item-row break, not through a working wrong implementation of its own.
- Carried from review 5, still true and out of this ticket's criteria:
  - agents/discovery.md compares every project's QUESTIONS.md, while the script compares only `PROJECT_DIR`'s board.
  - `board_call` (`scripts/backlog.py:190`) has no subprocess timeout.
  - `read_text` uses the locale encoding.
  - The extraction edge cases are within the token rule: `and/or` counts as a file, and double-backtick spans mis-pair.

## Coverage

- Reviewed: `scripts/backlog.py` in full; `tests/acceptance/test_backlog.py` in full; the diffs to `scripts/next.py`, `scripts/run-pass.py`, `commands/manage.md` (Backlog intake), `pipelines/discovery.md`, `pipelines/retro.md`, `pipelines/standalone.md`, and `agents/discovery.md`.
- Also read: `templates/ticket.md`, `scripts/ticket-lint.py` `scope_paths`, the `mdtable`/`state` error classes (both subclass `ValueError`, so `main` maps them to exit 2), and the live tickets' Out of scope marker form (all 263 use `**Out of scope:**`).
- Probes: live `match` for the ENG-260 repro (`file`), and one for a `scripts/backlog.py` symbol finding.
- REPO.md Review checklist: I applied Every diff, Engine prompts, and Scripts. Scripts' destructive-step item does not apply. Bot, Hook, and Shared code do not apply.
- No UI (`commands.preview` empty), so no inspection ran. I ran no acceptance tests. LSP was not available; I checked callers of the deleted `TAG` constants by grep (none left).

## Required fixes

- [ ] pipelines/discovery.md:54 - (text) replace `` the header of `scripts/backlog.py` `` with `` the header of `${CLAUDE_PLUGIN_ROOT}/scripts/backlog.py` ``, leaving the rest of the step 2 sentence unchanged.
- [ ] tests/acceptance/test_backlog.py:114 - record two `claim tests/acceptance/test_backlog.py:114` rows, each failing at `tests/acceptance/test_backlog.py:117`: (a) "Source read for ids", break `scripts/backlog.py:177` by dropping `source` from the id text (`match ticket T-1` becomes `file`); (b) "by number", break `scripts/backlog.py:122` so the run id is the whole URL token (`.../runs/777/job/3` and `.../runs/777` then differ, `match ticket T-1` becomes `file`).
- [ ] tests/acceptance/test_backlog.py:208 - record a `claim tests/acceptance/test_backlog.py:208` row, "missing BACKLOG.md does not fail": break `scripts/backlog.py:143-146` by dropping the `except FileNotFoundError` in `bullets()` (exit 0 becomes 2), failing at `tests/acceptance/test_backlog.py:58`.

## Verdict
verdict: REQUEST_CHANGES
tip: b784566ee997fb832f8aeb05d7b659c874d09ce4
text-only: no

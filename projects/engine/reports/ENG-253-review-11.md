# ENG-253 review 11

- Branch `eng-253-backlog-py-match-tag-tally`, tip `170ade8dd2e8a5997005559c4013dbd76f38c110`. This is a re-review of the tip review 9 bounced (`b784566e`), so I checked that each Required fix landed and that the delta touches nothing else. Delta `b784566e..170ade8d`: one commit, one line in `pipelines/discovery.md`.
- Scratch: `$FACTORY_DIR/worktrees/review-eng-253-backlog-py-match-tag-tally`, removed after this report.

## Blocking findings

None.

## Required fixes check (review 9)

1. `pipelines/discovery.md:54` - landed verbatim. The line now reads "the header of `${CLAUDE_PLUGIN_ROOT}/scripts/backlog.py`". The rest of the step 2 sentence is unchanged: never call the script; no project exists; compare by hand with the BACKLOG.md bullets; in order, against BACKLOG.md as this step appends to it; two scanners returning the same item file it once. The diff changes only this line.
2. `tests/acceptance/test_backlog.py:114` - landed. Report 10 has two `claim tests/acceptance/test_backlog.py:114` rows, both failing at :117.
   - (a) "Source read for ids" breaks `scripts/backlog.py:177` by leaving `source` out of the id text. The finding then holds only the run id, which no candidate carries, so the result is `file` and :117 fails.
   - (b) "by number, not whole URL" makes the run id the whole URL token. `.../runs/777/job/3` and `.../runs/777` then differ, and :117 fails.
   Both breaks check the claim they are recorded for.
3. `tests/acceptance/test_backlog.py:208` - landed. Report 10 has a `claim tests/acceptance/test_backlog.py:208` row, "missing BACKLOG.md does not fail". It breaks the `except FileNotFoundError` in `bullets()` (`scripts/backlog.py:145`) and fails at :58, the helper's returncode assertion reached through the :213 call. Without the catch, the OSError reaches `main` and the script exits 2 instead of 0, so :58 checks the claim. The row describes the break as "exception class swapped"; that has the same effect as dropping the catch.

## Acceptance criteria

Criteria 1-11 and 13 passed at `b784566e` (review 9) and the delta does not touch the code or tests they rest on. Criterion 12 failed there only on finding 1.

1. Match table rows - pass (unchanged since review 9).
2. Several files, flat symbols - pass (unchanged).
3. Extraction - pass. The claim-row gap from review 9 is closed (fix 2).
4. Order and candidates - pass (unchanged).
5. Out of scope cut - pass (unchanged).
6. Board off or missing, malformed graph, missing files - pass. The claim-row gap from review 9 is closed (fix 3).
7. tag - pass (unchanged).
8. tally - pass (unchanged).
9. next.py and run-pass.py through `tag()` - pass (unchanged).
10. `test_allow_coverage.py`, `test_load_budget.py` - pass. I reran both at this tip inside `commands.lint`: 19 OK and 4 OK.
11. Prompt text, manage.md and the four readers - pass (unchanged).
12. discovery.md step 2, both callers - pass. The no-`PROJECT_DIR` branch now points at `${CLAUDE_PLUGIN_ROOT}/scripts/backlog.py`, which resolves from the repo init runs in. In the scenario, the reader compares each `a/x.py` item with the existing bullet, finds the shared file with no symbols on either side, and files neither item. The reader never calls the script.
13. No INVARIANTS.md regressions - pass.

## Invariants touched

- Plugin paths stay portable: holds now. A grep of agents/, commands/, pipelines/ and references/ for `backlog.py` without `${CLAUDE_PLUGIN_ROOT}` finds only `pipelines/standalone.md:31`. That line names the `backlog.py match` call and is not a path anyone loads.
- Rules agree across agents: holds. `agents/discovery.md:18` and `pipelines/discovery.md:54` now point at the same header path.
- Merging stays gated: not touched by the delta.

## Mutation record

I ran `mutation-items.sh check <task checkout> origin/main` over reports 4, 8 and 10. It exited 0 with no output, so every item has an item row with a failing line and report 10's hash is current. No acceptance-test report exists for this ticket, so I used no `--skip-hash` or `--skip-item`.

Reading the claim rows: the rows for :114 and :208 are covered above, and the rest are unchanged from review 9. No test file changed in the delta, and `git diff origin/main...HEAD` on test paths still shows only `tests/acceptance/test_backlog.py`, unchanged since review 9.

## Lint

I ran `commands.lint` in the scratch through run.sh. `bash -n`, `py_compile`, shellcheck, `test_allow_coverage.py`, `test_load_budget.py` and `migration-check.sh` all came back clean (exit 0).

## Bot reconciliation

REPO.md has no `reviewBot` block, so I skipped this section.

## Non-blocking notes

- The edited `pipelines/discovery.md:54` is about 107 characters, slightly longer than the lines around it, which wrap near 104. No lint covers this.
- The notes from review 9 still stand (the literal `**Out of scope:**` cut, the stdout check at :198, row :88, no subprocess timeout on `board_call`, locale encoding, the edge cases in the token rule). None blocks this ticket.

## Coverage

- Reviewed: the delta diff (`pipelines/discovery.md`), the Mutation checks of report 10 against `tests/acceptance/test_backlog.py:52-58,114-117,208-215` and `scripts/backlog.py:121-124,143-146,170-177`, and the test-path diff across the whole branch.
- REPO.md Review checklist: the Every diff and Engine prompts steps apply to the one-line prompt change, and both hold. Scripts, Bot, Hook and Shared code are not touched by the delta.
- `commands.preview` is empty and there is no UI, so no inspection ran. I ran no acceptance tests. LSP was not used because no symbols changed.

## Verdict
verdict: APPROVE
tip: 170ade8dd2e8a5997005559c4013dbd76f38c110

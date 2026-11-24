# ENG-153 implementer report (1)

Ticket ENG-153, branch `eng-153-run-pass-batch-gate` (stacked on `eng-152-run-pass-fast-path`), tip `854037d7fb3ffdf2514a709ce2dd80b3020f3e62`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-153-run-pass-batch-gate`. Status: **needs_review**. Built by the interactive M4 session (plans/M4-session.md), not an implementer agent.

## Files touched
- `scripts/run-pass.py`: header contract (stage 4, config `babysit` and `autoMerge.maxMergeRisk`, models, headline); `choose_model` gains `table=` (tech-lead's batch-risk model); `read_config` reads `babysit` and the nested `maxMergeRisk`; launch layer: `report_id` (batch report paths) and `no_rerun` (tech-lead: an error, timeout, missing or unparsed report, or limit stop is one `error` item naming `PR state unknown`); stage 3's `tested, awaiting Batch gate` loop removed; `bounce` takes the suite's own fixes, `passed tips: none`, and the suite `sha:` as bounced tip; new `fast_path`, `stage4`, `on_suite`, `on_tech_lead`, `record_pr`, `add_open_pr`, `ci_wait`; `plan` adds `plan: batch suite <id> (<model>)`; `LAUNCH_INPUTS` gains `suite` and `tech-lead`.
- `tests/acceptance/test_run_pass.py`: the default stub table answers suite with BLOCKER (Scope 9), `test_approve_then_pass` asserts the stage-4 return line instead of the removed one; new `BatchGateTest` (25 tests) with a `gh` stub (pr view by table, pr checks exit, sleep and PID) and a plugin copy whose `graph.sh` and `checkout.sh` log calls.
- `CHANGELOG.md`: Unreleased entry.

## Tests
- `python3 -m unittest discover -s tests/acceptance`: 798 tests OK.
- `python3 -m py_compile scripts/run-pass.py`: clean.
- Mutation check (each restored after): removing the process-group kill, the suite `sha:` check, the PR draft check, or the 2-space layout each fails its test.
- Pre-existing tests edited: `test_run_pass.py` only (the default suite reply, and `test_approve_then_pass`'s handoff assertion), per Scope 9.
- Real-repo check: `run-pass.py .claude/code-factory/projects/engine --dry-run` exits 10 at the prescan (`origin/main moved since lastBaseSha`), writes nothing.

## Interpretation choices
- **Report path id is `batch-<id>-<id>`** (manage.md Files: "`batch-<first id>-<last id>` for a batch gate"), so reports are `reports/batch-ENG-7-ENG-7-suite-1.md`. The ticket's Scope preamble says `next.sh report <batch id>` with batch id `<id>-<id>`; I followed manage.md so the manager and the driver name batch reports alike (invariant: Rules agree across agents). The prompts name the batch `<id>-<id>`, which the suite and tech-lead scratch names use. `next.sh` numbers per id across agents, so tech-lead's report is `-2` after suite's `-1`.
- Fast-path conditions are checked in Scope 1's order (row count, `pr`, dependencies, `batch-risk.sh` exit, `simplify:`); the `state` why is `Batch gate not fast path: <first failing condition>`. A `batch-risk.sh` output without a `tech-lead: sonnet|opus` line also fails the fast path.
- A failure at `checkout.sh task` (step 3) stops the gate: no CI wait and no auto-merge item. The row is already `in_review` with its PR, so the manager's babysit picks it up after it reads the `error` item.
- `gh pr view` is checked in the order state, draft, head, then `<sha>` against `branchTip`; the `error` why names the first that fails. `host`/`repo` missing at that point is an `error` item, not a pass-level `config` exit, since a PR may already be open.
- `OPENED` with two `new` lines for the row records neither and is a `return` item.
- A `pr:` line naming another task alongside the row's `new` line: the row's PR is recorded (steps 1 to 3), then a `return` item; no CI wait or auto-merge runs for it in that pass.
- The suite `environment: mismatch` `issue:` line names the report; the install command stays in the report.
- `checkpoint.json` is rewritten as `json.dumps(indent=2, ensure_ascii=False)` with the original trailing newline kept, via a temp file in the same directory and `os.replace`. A file not already in that layout (the ENG-152 fixtures write it compact) is normalized to it.

## Invariants
- **Merging stays gated:** the driver runs no `gh pr ready` or `gh pr merge` (asserted on every `BatchGateTest` case's `gh` log); PRs are opened only by the tech-lead session; Auto-merge is a handoff item.
- **Rules agree across agents:** batch selection, suite routing, tech-lead model, `openPRs.<n>.headSha`, and Record origin's tip follow manage.md Batch gate and Recorded PR head, narrowed by Scope 1 (decision (i)).

## LOC
- `scripts/run-pass.py` grows by ~250 lines against an estimate of 170; the extra is the PR verification and the per-step failure handling Re-specs 2 and 3 added.

## Unverified assumptions added
none.

## Out-of-scope findings
- `design/M4.md` Stage groups 4 still says the driver records "each `pr:` line"; the ticket leaves that text to the session (done after review).

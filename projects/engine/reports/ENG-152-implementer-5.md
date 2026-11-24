# ENG-152 implementer report (5)

Ticket ENG-152, branch `eng-152-run-pass-fast-path` (stacked on `eng-151-verdict-py`), tip `8c13289cf2359fb5bdb7c05d2db327399b5becad`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-152-run-pass-fast-path`. Status: **needs_review**. Built by the interactive M4 session (plans/M4-session.md), not an implementer agent.

## Files touched
- `scripts/run-pass.py` (new): header contract; config readers (`read_fields`, `parse_models`); `choose_model` (Scope 6 table); ticket helpers (`rework_sections`, `latest_rework`, `apply_criteria`); `Pass` (prescan, launch layer with a main-thread scheduler and worker sessions, stages 1-3, driver-written Rework, run log, handoff, commit, lock); `LAUNCH_INPUTS`; `main`.
- `tests/acceptance/test_run_pass.py` (new): 67 tests on `fixture.py`'s scratch factory, with a stub `claude` (per-test table keyed by agent and id, per-attempt replies, barrier, sleep, commit, a command run at its end) and the fixture's fake `gh`.
- `CHANGELOG.md`: Unreleased entry.

## Tests
- `python3 -m unittest discover -s tests/acceptance`: 773 tests OK (before the last test was added); `test_run_pass`: 67 OK.
- `python3 -m py_compile scripts/run-pass.py`: clean.
- Pre-existing tests edited: none.
- Real-repo check: `run-pass.py .claude/code-factory/projects/engine --dry-run` exits 10 `reason: origin/main moved since lastBaseSha`, writes nothing.

## Interpretation choices
- A row that passes a stage goes on to the next stage in the same pass (stages read the graph fresh), so a `draft` row READY at spec-gate reaches the implementer in that pass. Stage-1 criteria ("ends `ready`") are checked on the `set <id> ready` run-log line.
- Within a stage, follow-up launches (acceptance-test after APPROVE, a ticket re-spec) run as the next group, never in the running one (manage.md Files).
- Launches are scheduled by the main thread at most `--max-parallel` at a time, so `next.sh report`, the `launch` line, and `in_progress` happen right before each start. A worker that starts after a usage limit was seen returns without running `claude`.
- A rerun takes `next.sh report <id> <agent> 2` and uses the first path that differs from the failed one, so a missing report still gets a new path.
- Every run-log line is also written to stderr. A line logged before the first change (such as `chore-budget:` in a pass that changes nothing) goes only to stderr, since no run log exists then.
- Delta tips come from the latest `## Rework` section's `Source:` line, unless a `## Re-spec` heading follows that section (then every gate runs in full).
- `passed tips:` for an acceptance-test bounce sets `review=<branchTip>` (a `reviewed` row's tip is the APPROVE tip); the bouncing gate's own entry is dropped.
- `respecThreshold`: a non-text rework hands off when the existing non-text, non-rebase Rework sections plus this one reach the threshold.
- An owner gap from review NEEDS_SPEC or acceptance-test SPEC_GAP leaves the row's status unchanged (it is not set `needs_spec`) and writes a `return` item.
- The commit adds the paths the driver wrote plus every path under `PROJECT_DIR` that `git status` shows new since the prescan (agent reports), never `-A`. A push failure inserts its `issue:` line before `ended` and amends the commit.
- `--dry-run` skips `checkout.sh clean` (it writes) but still fetches in the code repo.
- In-process exception test: `main()` imported with `importlib`, `Pass.read_config` patched to raise.

## Mutation checks
Each one was made in a copy and reverted afterwards.
- **Caught:** the scheduler cap removed (1 failure); in-flight rows left out of the error handoff (1); lock renewal off (1); text-only rework bumping the count (1); the owner-gap check off (1); the stacked-row check off in stage 3 (1); the bouncing gate's own tip kept in `passed tips` (caught after `test_bouncing_gate_drops_its_own_tip` was added).
- **Survived, equivalent:** the pool's `max_workers` raised (the scheduler already caps launches); the usage-limit check removed from the scheduler loop (the worker skips its session).

## Codegen, build, lint
None for Python beyond `py_compile`. No shell script changed.

## Invariants
- **Merging stays gated:** the driver opens, un-drafts, and merges nothing.
- **Rules agree across agents:** the gate order, skips, models, Rework format, and transitions follow manage.md Gate order, Rework in place, Re-spec route, Cap, and Risk and model choice, as Scope narrows them.
- **No owner answer is lost:** an `answered` board item is a prescan exit.
- **Plugin paths stay portable:** launch prompts name no plugin file; the plugin root comes from the script's own path.

## LOC
- `scripts/run-pass.py` is 1357 lines against an estimate of 600. About 90 are the header contract; the rest is one state machine, as the estimate's basis says.

## Unverified assumptions added
none.

## Out-of-scope findings
- `drive-loop.sh` `limit_reset` reads stream-json; the driver applies the same regexes to the JSON `result` text (already an unverified assumption on the ticket).

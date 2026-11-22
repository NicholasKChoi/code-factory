# ENG-134 implementer report 3

Status: needs_review
Branch: eng-134-drive-cost-and-retro-metrics, tip cb575c12ab2967cd58ed70a68bd293334d750715 (one commit on origin/main 31547f6)
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-134-drive-cost-and-retro-metrics
Base: origin/main (ENG-131 is merged there: allow.sh rule and upgrade.md lists present). Local `main` was stale; I fetched.

## Files
- scripts/drive-cost.py (new): CLI, window and log parse, transcript lookup, one record per session (build_session), render. Docstring states contract, exits, and the choices the ticket left to me.
- tests/acceptance/test_drive_cost.py (new): 17 tests, subprocess runs with `--transcripts` fixture dirs, no real ~/.claude read.
- agents/retro.md: Gather step 6 Cost (call, Previous column rule with both date forms and `-` cases, failure behavior); four rows added to the Metrics template.
- commands/upgrade.md: costs sentence gains the `drive-cost.py` clause (interactive retro cost call stops for approval).
- docs/guide.md: RETRO row lists `drive-cost.py`.
- CHANGELOG.md: one Unreleased entry.

## Choices left to implementer (in docstring)
- Row order: manager, agent types by descending cost then name, unattributed last. `runs`: manager = sessions with a transcript; agent = agent transcripts; unattributed = sessions or `session=None` passes whose logged cost went there. Ticket table: by cost desc, `-` row last when it has cost.
- A `cost-state` record with no `modelUsage` object does not count as one. An unreadable transcript counts as not found; an unreadable window log exits 1. Money prints with exactly 4 decimals.

## Tests
- `python3 -m unittest test_drive_cost test_allow_coverage` (in tests/acceptance): 32 pass (17 + 15). `bot/tests` unit: 114 pass, 37 skipped (discord.py absent). Lint pieces run by hand (`bash -n`, `py_compile bot scripts tests`): clean; no .sh changed. The REPO.md lint string could not be fed through run.sh (quoting), so I ran its parts directly. No codegen or build set.
- Single-file acceptance command: `cd tests/acceptance && python3 -m unittest test_drive_cost`.
- Invariants encoded: agent rows plus unattributed equal total and ticket rows reconcile; per-model split by W of that model only; each W term's weight; legacy cache fallback; message.id dedup (last record wins; id-less records count alone); zero-W model to manager; no-cost-state split and `cost=-` missing; no transcript to unattributed; `session=None`; ignored lines; agent types; ticket rules; window edges and default until; sorted-first dir with its agents; CLAUDE_CONFIG_DIR default; exits 0/1/2 with one stderr line and empty stdout; at most 4 decimals.

## Pinned outputs (test_full_fixture_pins_attribution)
Fixture hand-computed: opus 2.1 split manager 135 / implementer 200 / tech-lead 75 weighted tokens, giving $0.6915 / $1.0244 / $0.3841; sonnet 0.3 split 50/50 manager and simplify. Header `passes 7, sessions 7, transcripts missing 2`; `total $5.7500 (logged $5.8500)` (logged S1 2.5 vs cost-state 2.4); `manager $1.8415 (32.0%)`; `tickets 6, per ticket $0.9583`. Agent and ticket rows are pinned in the test.

## Mutation checks
Ran in scratch `mutate-eng-134` (created by checkout.sh scratch from the committed branch, no provisioning needed: stdlib only; the task checkout was clean, so no files copied). Before and after in the task checkout: status empty, `git diff --binary HEAD` hash e69de29... both times, identical. Each break was reset with `git checkout -- scripts/drive-cost.py`. Scratch removed.
Killed (each failed on its own assertion in the named test): each W weight (5m 1.25, 1h 2, cr 0.1, out 5, input), legacy fallback dropped, models pooled in split (two variants, the rejected alternative), no dedup, first-record-wins, id-less records merged, zero-W drop, first cost-state instead of last, no-cost-state split skipped, both `missing` variants, not-found cost dropped, `session=None` counted as session, its cost dropped, discovery counted as pass, loose log-line prefix, agent prefix kept, simplify case-sensitive / any agent / all general-purpose, bad meta mapped to general-purpose, ticket no dedup / no word boundary / no trailing boundary / any prefix / no even split / dash counted / manager given a ticket / per-ticket on wrong total / prefix defaulted, text blocks ignored, since/until exclusive or ignored, default until fixed, last dir, agents from another dir, CLAUDE_CONFIG_DIR ignored, since-after-until accepted, compact date accepted, listdir exit 2, file or missing project accepted, logged total dropped, total excludes unattributed, header `start`, 6 decimals, loose log file name, unattributed runs, agent runs.
Two first-run survivors were fixed with tests (simplify description on a non-general-purpose agent; duplicated id inside a prompt; stray file names `.bak` and `old-drive-...`). Two survivors left: a no-op break of mine, and `cost=` absent on a session line returning 0.0 instead of None (the field always exists in the logged forms; equivalent for them).

## Real logs 2026-11-16..2026-11-21 (exit 0)
```
# Drive cost: engine 2026-11-16..2026-11-21
passes 114, sessions 114, transcripts missing 0
total $327.1462 (logged $327.1462)
manager $82.8152 (25.3%)
tickets 102, per ticket $3.2073
```
Top agents: manager $82.82, implementer $62.63 (109 runs), review $52.09, ticket $49.50, tech-lead $30.01, spec-gate $18.78. Top tickets: ENG-117 $15.25, ENG-091 $14.16, ENG-123 $13.39, ENG-051 $10.59, `-` $16.90.
Gap from the about $276 / $5 / 22% baseline: the logs now hold 114 sessions (ticket says 111) and total equals logged cost to the cent, so attribution is complete. Per ticket is lower because 102 ids count, including stray ones like ENG-1 and ENG-07 that prompts mention. Not tuned.

## Doc claims
- retro.md step 6 states the call, Previous rule, and failure rows; true to scripts/drive-cost.py CLI (`--since`, `--until`).
- upgrade.md: "without the `drive-cost.py` rule an interactive retro's cost call stops for the owner's approval". Matches the ticket and the allow.sh rule at origin/main (`Bash(python3 $scripts/drive-cost.py *)`).
- CHANGELOG entry reread against the whole diff.

## Others
- Existing tests edited: none. test_allow_coverage passes with the new retro call.
- Invariant check: no PR open, un-draft, or merge step; retro names the script only as `${CLAUDE_PLUGIN_ROOT}/scripts/drive-cost.py`. `pipelines/retro.md` says only "present the metrics" (no list); upgrade.md and init.md allow statements already list `drive-cost.py`.
- Unverified assumptions added: none beyond the ticket's list.
- Out-of-scope: ticket Overlap lists ENG-131 as draft but it is merged. Local `main` is behind origin/main.

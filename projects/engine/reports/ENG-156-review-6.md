# ENG-156 review 6

Verdict: REQUEST CHANGES
Branch: eng-156-drive-cost-agent-lines at ab5513cefa324aa134a0759dbd10acbc1d659171, base origin/main (full review)

The code is correct against the ticket. One header sentence says something the code does not do, and seven test items have no break in the implementer's record that fails them first. unittest stops at the first failing assertion, so a break recorded as "fails test X" covers only the first assertion it trips.

## Blocking findings

1. `scripts/drive-cost.py:51-54` - contract (text) - The Agent rows sentence the diff edited says two things the code does not do. (a) "plus each agent session of that <agent>": an agent session with no transcript gets `agent_session: False` and no parts (`build_session`, the `if not transcript` return). It counts as an `unattributed` run, not a run of its <agent>. (b) "`session=None` pass or `agent:` lines": `read_logs` also sends a `session=None` discovery line's cost to `orphan_costs`, so it counts as an `unattributed` run too. `drive-loop.sh:256` prints `session=None` on discovery lines the same way it does on pass lines. Why it matters: Acceptance criterion 8 (respec 1) requires no header sentence to contradict the rules. Direction: replace lines 51-54, from "Agent rows:" through "there).", with exactly:
   "Agent rows: `manager` first (runs: pass and discovery sessions with a transcript), then agent types by descending cost then name (runs: subagent transcripts, plus each agent session of that <agent> with a transcript), then `unattributed` last (runs: sessions or `session=None` pass, discovery, or `agent:` lines whose logged cost went there)."
   Reflow it to the file's line width. These facts must survive: manager first, and its runs are pass and discovery sessions with a transcript; agent types are ordered by descending cost then name; their runs are subagent transcripts plus agent sessions of that <agent>; `unattributed` is last, and its runs are sessions or `session=None` lines whose logged cost went there.

2. `tests/acceptance/test_drive_cost.py:238` - test - In `test_agent_lines_are_not_passes_and_stray_agent_text_is_ignored`, the `total` assertion has no break that fails it first. The recorded whole-head session search (B9) fails the `passes ... sessions 1` assertion on line 237 first. Direction: record this break, or delete the assertion. Break: in `read_logs`, move the cost parse and `logged_total += cost` above `if not s: continue`. Before: `logged $1.0000`. After: `logged $6.0000`, because the line `10:03 agent: implementer session=a4 cost=5` adds 5. Line 237 still passes under that break, since no session is added.

3. `tests/acceptance/test_drive_cost.py:253` - test - In `test_mixed_log_...`, the `agents["review"]` assertion has no break that fails it first. Removing the driver skip (B1) and the manager-run break (B7) both fail the manager assertion on line 252 first. Direction: record this break, or delete the assertion. Break: in `agent_type`, return `kind` without stripping `code-factory:`. The `review` row ($1.0000) becomes `code-factory:review`, line 252 still passes, and line 253 fails.

4. `tests/acceptance/test_drive_cost.py:262` - test - In `test_agent_id_is_a_ticket_only_when_it_is_exactly_prefix_dash_number`, the four ids are table rows. The record has a break for `ENG-12b` only (`re.match` prefix, B5). Rows `xENG-12`, `batch-3` and `ENG-` have none. Direction: record one break per row, or drop the rows that have none:
   - `xENG-12`: `owner_tickets` uses `re.search` instead of `re.fullmatch`. A ticket row `xENG-12` appears.
   - `ENG-`: the pattern is `%s-\d*`. A ticket row `ENG-` appears.
   - `batch-3`: `owner_tickets` returns `[ticket_id]` whenever a prefix is set. A ticket row `batch-3` appears.
   In each case the expected `{"-": "$4.0000"}` changes.

5. `tests/acceptance/test_drive_cost.py:278` - test - In `test_agent_session_subagents_keep_their_own_type_and_tickets`, the `agents["review"]` assertion has no break that fails it first. B1 fails line 277 (tech-lead share) first, and B7 fails line 276 first. Direction: record this break, or delete the assertion. Break: the same `agent_type` prefix-strip removal as finding 3. Lines 276-277 still pass and line 278 fails.

6. `tests/acceptance/test_drive_cost.py:306-307` - test - In `test_repeated_agent_session_id_is_one_session_charged_to_the_first_line`, two assertions have no break that fails them first. Both B4 (last line wins) and B7 fail line 305 first.
   - `assertNotIn("review", agents)` (line 306): delete it, or record a break such as counting each `agent:` line as a run of its agent. That break adds a `review` row with 1 run and $0, while line 305 still passes.
   - `agents["manager"][0] == "0"` (line 307): record this break. In `render`, do `manager_runs += 1` for part 0 of every record, agent sessions included, while the cost still goes to the agent row. The manager row's runs go from 0 to 1 and line 305 still passes.

7. `tests/acceptance/test_drive_cost.py:310` - test - In the same test, the `total` assertion has no break that fails it first. B10 (overwrite instead of sum) fails line 305 first. Direction: record this break, or delete the assertion. Break: in `read_logs`, add a line's cost to `logged_total` only when its session id is first seen. Before: `logged $1.7500`. After: `logged $1.0000`. The session cost is still summed, so line 305 passes.

## Spec gaps

None.

## Acceptance criteria

1. Driver pass with `agent:` lines charged to own agent and ticket rows; manager has no run or cost; unattributed is zero: pass (`test_driver_pass_charges_each_agent_session_to_its_agent_and_ticket`; the code path is `read_logs` DRIVER_SESSION skip, `build_session` owner, `render` `agent_session`).
2. A driver pass adds no session, no missing transcript and no logged cost, but counts as a pass, and the double-count and transcript-lookup breaks fail: pass (same test; breaks B1 and B2 are in the record).
3. Mixed log, with totals equal to the sum: pass on the code. The test's `review` assertion lacks a break (finding 3).
4. A non-prefix id charges `-`, and `None`, `cost=-` and no transcript follow the existing rules: pass on the code (`owner_tickets` fullmatch; `test_agent_lines_without_cost_or_transcript_follow_the_unattributed_rules`). Three table rows lack breaks (finding 4).
5. Subagents of an agent session keep their own types and tickets, and the session is not a manager run: pass on the code. One assertion lacks a break (finding 5).
6. `agent:` lines are not passes, and stray or prefix-less lines are ignored: pass (`AGENT_LINE` is anchored with `^\d\d:\d\d `; the session is searched after the id). One assertion lacks a break (finding 2).
7. (respec 1) A repeated id is one session with summed cost, charged to the first line; agent sessions count in `sessions`; an id-less line is ignored: pass on the code (`owners.setdefault`, summed `sessions`). Assertions lack breaks (findings 6 and 7).
8. (respec 1) No header sentence contradicts the rules: fail (finding 1). The rest of the header checks out against the code: Log lines read, rules 3, 4, 6, 7, and the `logged` and manager-runs parts of Stdout.
9. Existing tests keep their assertions: pass. The test diff only adds code (two helpers and eight tests); the implementer reports 25 passing.
10. No INVARIANTS.md regressions: pass.

## Invariants touched

- Merging stays gated (`scripts/**`): holds. `drive-cost.py` calls no `gh` and stays read-only.
- The others (Rules agree, State upgrades, Owner answers, Plugin paths): their paths are not touched. The only callers, `agents/retro.md:47` and `docs/guide.md:138`, name the tool and describe no line format or row semantics, so the rules still agree.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Lint

`commands.lint` exit 0 in the scratch, with no output (bash -n, py_compile, shellcheck).

## Non-blocking notes

- An `agent:` line that names agent `manager` prints a second `manager` row (the implementer flagged this as out of scope). No current writer emits it.
- The new tests repeat `p.session(sid, [cost_state(...), assistant(...)])` and the one-line `p.run(...)` call. That matches the sibling tests, for example `test_repeated_message_id_counts_once` at `tests/acceptance/test_drive_cost.py:349`, and is not a copied-block table case.
- `CHANGELOG.md`: the entry matches the whole branch diff.

## Coverage

- Reviewed: `scripts/drive-cost.py` (whole file), `tests/acceptance/test_drive_cost.py` (whole file), `CHANGELOG.md`. Also read `scripts/drive-loop.sh` (discovery and pass line printer), `agents/retro.md` (cost step) and the `design/M4.md` Log lines contract.
- REPO.md review checklist: the Every diff and Scripts sections apply. There is no REPO.md field change, no migration is needed, and the CHANGELOG entry is present. No git commands, destructive steps or systemd context.
- Not run: acceptance tests (they belong to acceptance-test) and mutations (the mutation check reads the record only). UI inspection did not run because `commands.preview` is empty and the change has no UI.
- Scratch `review-eng-156-drive-cost-agent-lines` is removed after this report.

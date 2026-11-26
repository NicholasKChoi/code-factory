# ENG-156 review 10

Verdict: APPROVE
Branch: eng-156-drive-cost-agent-lines at 6f21686542bea0bb040d3be0feb0508e0dc6cfd3, base origin/main. This is a full review after Rework 2, and this gate (review 8) bounced the previous tip, 1a10d62.

Both Rework 2 fixes landed. The delta `1a10d62..6f21686` changes only `CHANGELOG.md:5`. The code and tests are byte-identical to the tip review 8 passed in full.

## Blocking findings

None.

## Rework 2 required fixes

1. Lines 231, 232 and 233 now have breaks: landed. Implementer-9 records all three breaks that review 8 named, and each fails line 237:
   - 231: `AGENT_LINE` with `.*?\bagent:`.
   - 232: `AGENT_LINE` with an optional `HH:MM ` prefix.
   - 233: `head = line`.

   I traced each break against the code. Each one turns its row into a session with no transcript, which moves line 237 from `passes 0, sessions 1, transcripts missing 0` to `sessions 2, transcripts missing 1`.
   - Line 233: with the whole line as head, `AGENT_LINE` matches `10:04 agent: implementer ENG-9 `, and `SESSION_FIELD` then finds `session=a5` after the ` | `.
   - The tree-record hashes match before and after the mutation scratch.
2. `CHANGELOG.md:5` (text): landed verbatim. All four facts survive:
   - the session goes to its `<agent>` row, not `manager`, as one run of that agent;
   - the ticket is `<id>` when it matches `idPrefix`-number, else `-`;
   - subagents keep their own type and tickets;
   - `agent:` lines are not passes.

   The new clause is true of the code. Without a transcript, `build_session` returns `missing` with `unattributed` equal to the logged cost (`scripts/drive-cost.py:276-277`). `render` then adds that cost to `unattributed` and counts it as an unattributed run (`:312-314`).

I reread the whole `## Unreleased` entry against the whole branch diff (LESSONS, CHANGELOG). Every clause holds.

## Spec gaps

None.

## Acceptance criteria

The code and tests have not changed since review 8, so its evidence for each criterion still stands.

1. A driver pass's `agent:` sessions are charged to their own agent and ticket rows; `manager` gets no run or cost; `unattributed` is zero: **pass**.
2. A driver pass adds no session, no missing transcript and no logged cost, but counts as a pass; the transcript-lookup and double-count breaks fail: **pass**.
3. Mixed log: **pass**.
4. A non-prefix id charges `-`; `None`, `cost=-` and a missing transcript follow the unattributed rules: **pass**.
5. Subagents keep their own type and tickets, and the agent session is not a `manager` run: **pass**.
6. `agent:` lines are not passes, and stray lines are ignored: **pass**. All three stray rows now have breaks (implementer-9). The id-less row is covered by B9 (implementer-5/7).
7. (respec 1) A repeated id is one session with summed cost, charged to the first line; agent sessions count in `sessions`; an `agent:` line with no id is ignored: **pass**.
8. (respec 1) No sentence of the header contradicts these rules: **pass**. The header is unchanged since review 8 checked it.
9. The existing tests keep their assertions: **pass**. The test diff adds only helpers and tests.
10. No INVARIANTS.md regressions: **pass**.

## Invariants touched

- **Merging stays gated** (`scripts/**`): holds. `drive-cost.py` calls no `gh`.
- The other invariants' paths are not touched.

## Bot reconciliation

Skipped: REPO.md has no `reviewBot` block.

## Lint

`commands.lint` exited 0 in the scratch, with no output.

## Non-blocking notes

- The review 8 notes still stand:
  - the header lines are wider than the rest of the docstring;
  - an `agent:` line naming `manager` would print a second `manager` row;
  - the F4 break for `xENG-12` does not isolate that row.
- `tests/acceptance/test_drive_cost.py`: the added block ends with two blank lines before `test_description_matching_simplify_changes_only_general_purpose_agents`. The rest of the class uses one. This is cosmetic, and no linter here flags it.
- The CHANGELOG's last sentence, "charged to the first `agent:` line", assumes an `agent:` line names the id. An id that appears only on pass lines stays `manager`, as before. The sentence is accurate in context.

## Coverage

- Reviewed:
  - the delta `1a10d62..6f21686`;
  - the whole branch diff of `scripts/drive-cost.py` and `tests/acceptance/test_drive_cost.py`, including `render`;
  - `CHANGELOG.md`.
- Mutation records read: implementer-5, implementer-7 and implementer-9.
- REPO.md review checklist:
  - Every diff: the CHANGELOG entry is present, no REPO.md field changed, and no migration is needed.
  - Scripts: no git commands, destructive steps or systemd context.
- Not run:
  - acceptance tests (acceptance-test's job);
  - mutations (this check reads the record only);
  - UI inspection (`commands.preview` is empty and the change has no UI).
- The scratch `review-eng-156-drive-cost-agent-lines` is removed after this report.

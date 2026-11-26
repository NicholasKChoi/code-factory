# ENG-156 review 8

Verdict: REQUEST CHANGES
Branch: eng-156-drive-cost-agent-lines at 1a10d62a6dfd3041383fdcdec2d2e548a86075b4, base origin/main (full review; this gate bounced Rework 1)

Both Rework 1 fixes landed. The header Agent rows sentence (`scripts/drive-cost.py:51-54`) is the review-6 text, reflowed, and every fact survived. Implementer-7 records a break for each item in review-6 findings 2-7 that fails that item first, or deletes the item (line 306). The code is correct against the ticket. This full pass found two gaps that review 6 missed: three stray-line rows with no break, and a CHANGELOG clause that says more than the code does.

## Blocking findings

1. `tests/acceptance/test_drive_cost.py:231,232,233` - test - `test_agent_lines_are_not_passes_and_stray_agent_text_is_ignored` gives one log line per stray case its name and criterion 6 claim. No break in the record fails three of those rows. The a4 row (`10:03 agent: implementer session=a4`, no id) is covered by B9, the whole-head session search. The other three are not:
   - Line 231, `10:02 note agent: ...` ("contains `agent:` later in its text"). B9 does not reach it because `AGENT_LINE.match` already fails there.
   - Line 232, `agent: implementer ENG-9 ...` ("lacks the `HH:MM ` prefix"). No break.
   - Line 233, `10:04 agent: implementer ENG-9 | session=a5 cost=5` (fields come only from the part before ` | `). B9 does not fail it, because the head `10:04 agent: implementer ENG-9` has no space after the id and never matches `AGENT_LINE`.

   Why it matters: each of these rows could be deleted and the test would still pass under every recorded break, so nothing shows the test checks these cases.

   Direction: record one break per row with the assertion it fails first, or delete the row. Each break below fails line 237. Before the break the line reads `passes 0, sessions 1, transcripts missing 0`. After it reads `passes 0, sessions 2, transcripts missing 1`, because the row adds a session with no transcript. Line 238 would also move from `logged $1.0000` to `logged $6.0000`, but 237 fails first. Precondition: the row's session (a2, a3 or a5) has no transcript and is not otherwise in the log.
   - Line 231: `AGENT_LINE = re.compile(r"^\d\d:\d\d .*?\bagent: (\S+) (\S+) ")` (`scripts/drive-cost.py:73`).
   - Line 232: `AGENT_LINE = re.compile(r"^(?:\d\d:\d\d )?agent: (\S+) (\S+) ")` (`scripts/drive-cost.py:73`).
   - Line 233: in `read_logs`, `head = line` instead of `line.split(" | ", 1)[0]` (`scripts/drive-cost.py:133`).

2. `CHANGELOG.md:5` - contract (text) - "An agent session is charged to its `<agent>` row (not `manager`, and one run of that agent)" is false for an agent session with no transcript. Such a session gets `agent_session: False` and no parts in `build_session` (`scripts/drive-cost.py:276-277`), so its cost and its run go to `unattributed`. This is the same overstatement that review-6 finding 1 fixed in the header. Why it matters: the CHANGELOG sentence is a doc sentence the diff adds, and the code contradicts it. Direction: replace the second sentence of the entry with exactly:
   "An agent session with a transcript is charged to its `<agent>` row (not `manager`, and one run of that agent) and to ticket `<id>` when that matches `idPrefix`-number, else to `-`; without a transcript its logged cost goes to `unattributed` as for any session; its subagents keep their own type and tickets, and `agent:` lines are not passes."
   These facts must survive:
   - the session goes to its `<agent>` row, not `manager`, as one run of that agent;
   - the ticket is `<id>` when it matches `idPrefix`-number, else `-`;
   - subagents keep their own type and tickets;
   - `agent:` lines are not passes.

## Spec gaps

None.

## Acceptance criteria

1. Driver pass with `agent:` lines charged to own agent and ticket rows; manager has no run or cost; unattributed is zero: pass. Evidence: `test_driver_pass_charges_each_agent_session_to_its_agent_and_ticket`; `read_logs` skips the `DRIVER_SESSION` pass line, `build_session` uses the owner, and `render` keeps agent sessions out of `manager`. Every assertion has a break that fails it first: B1, owner_tickets `[]`, agent-line-as-pass, and B2.
2. A driver pass adds no session, no missing transcript and no logged cost, but counts as a pass; the transcript-lookup and double-count breaks fail: pass (B1, B2).
3. Mixed log: pass. The `review` assertion is covered by F3 (implementer-7).
4. A non-prefix id charges `-`; `None`, `cost=-` and no transcript follow the existing rules: pass. `owner_tickets` uses `re.fullmatch`, and each row has a break (F4).
5. Subagents of an agent session keep their own types and tickets, and the session is not a manager run: pass (B7, B1, F5, owner_tickets `[]`).
6. `agent:` lines are not passes, and stray or prefix-less lines are ignored: pass on the code. `AGENT_LINE` is anchored at `^\d\d:\d\d agent: `, and the session is searched only in the head after the id. Three test rows have no break (finding 1).
7. (respec 1) A repeated id is one session with summed cost, charged to the first line; agent sessions count in `sessions`; an id-less line is ignored: pass (`owners.setdefault`, summed `sessions`; B4, F6b, F7, owner_tickets `[]`). The test lost a later assertion after B4 and B10 were recorded. Removing a later assertion cannot change which assertion fails first, and implementer-7 re-ran F6b and F7 with line 305 passing.
8. (respec 1) No header sentence contradicts the rules: pass. I re-read Log lines read, rules 1-7, and Stdout against `read_logs`, `build_session`, `split_costs` and `render`. The Agent rows fix matches the code: a session with no transcript is unattributed, and `session=None` on any line kind goes to `orphan_costs`.
9. Existing tests keep their assertions: pass. The test diff only adds two helpers and eight tests, plus the one deletion in an added test.
10. No INVARIANTS.md regressions: pass.

## Invariants touched

- Merging stays gated (`scripts/**`): holds. `drive-cost.py` calls no `gh` and stays read-only.
- Rules agree, State upgrades, Owner answers, Plugin paths: their paths are not touched. The callers (`agents/retro.md:47`, `docs/guide.md:138`, `commands/init.md:178`, `commands/upgrade.md:38,47,65`, `scripts/allow.sh:68`) name the tool or its allow rule and describe no line format.

## Bot reconciliation

Skipped: REPO.md has no `reviewBot` block.

## Lint

`commands.lint` exit 0 in the scratch, with no output (bash -n, py_compile, shellcheck).

## Non-blocking notes

- The edited header lines are wider than the rest of the docstring: `scripts/drive-cost.py:11` (108 chars), `:34` (110), `:43` (116), `:48` (133). The base docstring tops out near 108. A reflow would match the file.
- An `agent:` line that names agent `manager` prints a second `manager` row. No writer emits one (carried over from review 6).
- The F4 `re.search` break for `xENG-12` also turns `ENG-12b` into a ticket, so it does not isolate that row. Review 6 dictated this break, so I accept it. `re.search(r"%s-\d+$")` would isolate it.

## Coverage

- Reviewed: `scripts/drive-cost.py` (whole file), `tests/acceptance/test_drive_cost.py` (added tests and helpers), and `CHANGELOG.md`. Also read the M4 design "Log lines" contract and the callers of `drive-cost.py`.
- Mutation records read: implementer-5 and implementer-7.
- REPO.md review checklist: the Every diff and Scripts sections apply. There is no REPO.md field change, no migration is needed, and the CHANGELOG entry is present. There are no git commands, destructive steps or systemd context.
- Not run: acceptance tests (they belong to acceptance-test) and mutations (this check reads the record only). UI inspection did not run because `commands.preview` is empty and the change has no UI.
- Scratch `review-eng-156-drive-cost-agent-lines` is removed after this report.

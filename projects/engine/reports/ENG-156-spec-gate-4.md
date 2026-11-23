# ENG-156 spec gate 4

Verdict: READY

Checks run: `git fetch`, `code-repo.sh`, `ticket-lint.py --graph ... --spec <code repo> origin/main` (exit 0, no errors or warnings). Read `scripts/drive-cost.py` at origin/main, design/M4.md Contracts (Drive log, Pass line, Cost attribution), ENG-154's Scope for the line form.

Gate 3's gap is closed: a repeated id sums its lines' `cost=` (as `read_logs` does today for repeated pass lines), each line counts in `logged`, attribution goes to the first `agent:` line, and an `agent:` line without `<agent>` and `<id>` before `session=` is ignored. The Stdout `logged` sentence and the criterion now agree.

Items checked: the scope matches the code (`LOG_LINE`, `read_logs`, `build_session`, `render` exist). The line form matches design and ENG-154. Risk `standard` is right (no criticalPath, no strongModelTrigger). No `agent:`-line behavior is left open. No rule exceptions are added. No criterion pins a stale number or quotes a code name. The existing-tests rule is present. No overlap with ENG-154 or other tickets (ENG-154 leaves `drive-cost.py` to this ticket). `retro.md` and `guide.md` only name the tool.

## Notes (non-blocking)

- Implementation detail the ticket leaves to the implementer: for an `agent:` session, `build_session` part 0 (the session transcript) becomes the `<agent>` run, so a W-0 model's cost, which today goes to `manager`, goes to `<agent>` and `<id>`. This follows from "charged to `<agent>` (not `manager`)"; Attribution rule 3 in the header should say so.
- An `agent:` id that also appears on a pass line: whether the pass line's `cost=` joins the session's cost is unstated; the existing summing rule applies. It cannot occur under ENG-154.
- The `agent:` session part 0 is a run of `<agent>`, and subagents of the same agent type add runs to the same row; fine, but tests should pick distinct types.

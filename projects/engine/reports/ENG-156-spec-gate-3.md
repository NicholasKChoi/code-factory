# ENG-156 spec gate 3

Verdict: NEEDS_SPEC (one gap)

Checks run: `git fetch`, `code-repo.sh`, `ticket-lint.py --graph ... --spec <code repo> origin/main` (exit 0, no errors or warnings). Read `scripts/drive-cost.py` at origin/main, design/M4.md Contracts "Log lines", and ENG-154's Scope. Gate 2's gap (Stdout paragraph, rules 6-7, `sessions` count, repeated id) is closed in Scope except as noted below.

## Gaps

1. **Acceptance criteria / Docs - a repeated `agent:` id contradicts the header rule Scope dictates.** Scope line 26 says an id on two `agent:` lines is "one session, charged to the first line's `<agent>` and `<id>`, its logged cost taken once". Scope line 27 says the Stdout `logged` "sums every `cost=` field except a `session=driver` pass line's". Both cannot hold for two `agent:` lines with different costs. Today's `read_logs` adds each line's cost to `logged_total` and to the session's cost, so the two are summed. "Taken once" has two readings: (a) only the first line's cost counts everywhere, so `logged` omits the second `cost=`; (b) the session's cost is the sum, as today for repeated pass lines. Under (a) `total` and `logged` stay equal. Under (b) the header sentence is true. An implementer must guess, and the header will be wrong under (a). The criterion "(respec 1) An id on two `agent:` lines counts as one session with its cost once" repeats the ambiguity. Proposed fix (needs a decision, not mechanical): state which cost the session carries (first line's, or the sum) and say whether the second line's `cost=` counts in `logged`, then make the Stdout `logged` sentence and the criterion agree. The simplest rule is to keep today's summing, as for repeated pass lines, and drop "taken once". The criterion then reads: two `agent:` lines for one id give one session, and its cost is the sum of both lines' `cost=` values, charged to the first line's `<agent>` and `<id>`.

## Notes (non-blocking)

- Same edge, different case: an id on an `agent:` line and also on a pass line. Scope says the agent attribution wins, but not whether the pass line's `cost=` joins the session's cost. The existing summing rule does that; state it or say it is out of scope. It cannot happen under ENG-154 (a driver pass has `session=driver`; a session pass has its own sid).
- An `agent:` line missing `<id>` (for example `agent: ticket session=x`) is unspecified; the parse should not take `session=x` as `<id>`. Edge case; one sentence in Scope ("a line without both tokens before `session=` is ignored" or charged to ticket `-`) would pin it.
- ENG-154's exit-10 line (non-`pass`/`discovery`/`agent:` line naming the driver's reason and cost) is ignored by `drive-cost.py` by design, so its cost is absent from `logged`; the `agent:` lines before it carry the work's cost. Consistent with this ticket.
- Checks that passed: the line form matches design Contracts and ENG-154; Risk `standard` is right (no criticalPath); Unverified assumptions `none` is right; no overlap with ENG-154 or other open tickets; no other doc (`agents/retro.md`, `docs/guide.md`) becomes untrue; no criterion quotes a code name or pins a stale number; existing-tests rule is present.

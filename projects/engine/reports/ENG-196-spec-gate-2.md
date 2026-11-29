# ENG-196 spec-gate

Ticket: `tickets/ENG-196-chore-tag-follows-chore-test.md` (risk standard, base origin/main).

## Notes

- ticket-lint: no errors; two review-only warnings on criteria 1 and 2. Both criteria are on prompt prose that no test can run, so reviewer confirmation is allowed.
- The three scope sites exist at origin/main: `commands/manage.md` Triage (line 437, "a chore when no visible behavior changes"), `agents/discovery.md` (line 28 pipeline list, line 70 CI-flake line), and `agents/retro.md` Propose (line 127, "Pair a lesson against existing code with a backlog item").
- I searched for other statements of the chore test in `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md` and `scripts/`. The ones I found are the ones the ticket already lists as agreeing: README line 18, `docs/guide.md`, `pipelines/standalone.md`, and `agents/ticket.md` and `pipelines/milestone.md` line 162. None disagrees.
- `agents/discovery.md` line 40 mentions "chore or milestone" as a judgment call. It needs no edit.
- No exception clause is added against a rule stated elsewhere. The CI-flake line is kept, not added.
- Prose-only change, so Unverified assumptions `none`, On merge `none`, and Risk `standard` are all right.

## Verdict
verdict: READY

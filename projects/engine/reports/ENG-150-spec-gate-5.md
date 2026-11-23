# ENG-150 spec gate, report 5

Ticket: `tickets/ENG-150-gate-agents-write-verdict-block.md` (risk high, re-spec 3). Code read at `origin/main` after fetch; ENG-151 and ENG-152..156 read from their ticket files (no branches). `ticket-lint.py --graph ... --spec` exited 0, no errors or warnings. No scratch checkout.

## Verdict: NEEDS_SPEC

## Gaps

1. **Item 2 / 16 (hotspot criterion names a case ENG-151 has no fixture for)** - `mechanical`. The hotspot criterion lists "a REQUEST_CHANGES review report ... that carries a Spec gaps section exits 3", then has the implementer confirm each listed case exists in `tests/acceptance/test_verdict.py` and return `needs_spec` if one is missing. ENG-151's failing-fixture list (criterion "Each cross-field rule in Scope 2a has a failing fixture ... at least") names only acceptance-test IMPL_DEFECT and tech-lead NEEDS_HUMAN_REVIEW with a Spec gaps section; there is no review REQUEST_CHANGES fixture. The implementer would be bounced on a case that never existed. Fix: in the criterion's parenthetical drop "a REQUEST_CHANGES review report", keeping the two cases ENG-151 pins (an IMPL_DEFECT acceptance-test report and a NEEDS_HUMAN_REVIEW tech-lead report). The general rule (Spec gaps only with NEEDS_SPEC or SPEC_GAP) still covers review.

2. **Item 15 (unverified assumption unlisted)** - `Unverified assumptions: none`, but the change adds eight agent call sites and one manager call of `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/verdict.py <agent> <report>` whose happy path rests on Claude Code's allow rule `Bash(python3 <scripts>/verdict.py *)` matching that single-command call shape in a headless pass. Tests only model the rule (`test_allow_coverage.py` parses prompts against `allow.sh` output); they cannot show Claude Code honors it. ENG-155 lists the same assumption for its script call. Fix: list it in the field, noting the self-check's exit 2 or denied-call branch is the fallback (the agent returns and names the failure).

3. **Item 6 / 13 (ticket-agent outcome with no word)** - `agents/ticket.md` (Size and overlap bullets, lines 82-88 at base) has the ticket agent "report the overlap and propose merging the tickets or doing the removal first" instead of writing a throwaway ticket. Scope 2 maps only `WRITTEN` (a ticket was written) and `NEEDS_DESIGN` ("a split proposal, a standalone ticket over ~400 lines or needing a design decision"). The overlap proposal writes no ticket and is neither; the implementer must guess between WRITTEN (which `verdict.py` requires `ticket:`, `risk:`, `questions:` for, so it would invent them) and NEEDS_DESIGN. Fix: state which word the overlap proposal returns (propose `NEEDS_DESIGN`, widening its meaning to "no ticket written; split, merge, or design needed", with the reason in the report above the block) and say so in the ticket bullet and in design/M4.md's table row if it differs there.

## Checks that passed

- Item 1: named files and sections exist at the base. Renamed-word sites match a fresh search: `review.md` 3, 90, 190, 210; `tech-lead.md` 29, 62, 78, 85, 109; `manage.md` 405, 680, 1103; `docs/`, `README.md`, `scripts/`, `tests/`, `templates/` hold none.
- Item 2: no test reads agent report verdict text. `test_allow_coverage.py` scans `commands/ agents/ pipelines/ references/` for `${CLAUDE_PLUGIN_ROOT}/scripts/` calls; the new `verdict.py` calls are covered by ENG-151's `Bash(python3 .../verdict.py *)` rule (a first arg `<agent>` or `spec-gate` is a subcommand the wildcard rule covers), so "existing tests pass unchanged" holds once ENG-151 is in (Depends on ENG-151).
- Items 3, 8: no open questions; decisions (g)-(j) are reflected. Word sets and keys agree with design/M4.md "Verdict block" and ENG-151 Scope 2a (review `tip`, suite `environment`/`sha`, tech-lead `pr:` on any word, acceptance-test `tip`, Spec gaps only with NEEDS_SPEC/SPEC_GAP, review word precedence, Required fixes last).
- Item 4 / 11: gap-tag sites re-searched; the known set is complete (`spec-gate.md` 74 and 127-132, `ticket.md` 217, `manage.md` 619, 846, 877). Stale statements all in Scope: `implementer.md:159`, `docs.md:66`, `manage.md` 197-198 and 1756, `common.md:270`; `pipelines/standalone.md:49` plus the Sibling paths bullet.
- Items 9, 10: On merge replaces an existing CONTEXT.md line; `high` is right.
- Item 14: ENG-155 edits other manage.md sections (Driver handoff, a Rework note, drive intro); ENG-152 owns driver-side Rework. No overlap with Rework in place step 1 or Rules.
- Item 16: each decision over the block is made by `verdict.py` with a named ENG-151 fixture (except gap 1's case). The manager's prose copy of Required-fixes items for a suite task group is not code-tested, but the manager's own `verdict.py` call validates the group set against `fail:` lines first; `high` hotspots are otherwise covered.
- Item 17: the `pr:`/`fail:` repeat exception is stated once in common.md; the unparsed-rerun statement is one (manage.md Rules line 1756) plus the common.md rule it points at.
- Items 12: not applicable.

## Notes

- design/M4.md Modules row for `scripts/verdict.py` still reads `verdict.py <report>` per its table text in places; the Modules row now reads `parse(path, agent)`, so this is current.
- The spec-gate report today orders Verdict, Gaps, Notes; Scope 1 puts Spec gaps just above `## Verdict`, so Notes must move above Gaps. The ticket's "Its Gaps list becomes `## Spec gaps`" implies this; no decision needed.
- manage.md Files says a missing report file is rewritten from the agent's returned text; for the eight agents that text carries no block and will be unparsed, so the rerun fires as the Rules change states. Consistent, no change needed.

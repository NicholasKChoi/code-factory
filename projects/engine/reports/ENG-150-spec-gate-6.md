# ENG-150 spec gate, report 6

Ticket: `tickets/ENG-150-gate-agents-write-verdict-block.md` (risk high, re-spec 4). Code read at `origin/main` after fetch; ENG-151 and ENG-152..156 read from their ticket files (no branches). `ticket-lint.py --graph ... --spec` exited 0, no errors or warnings. No scratch checkout.

## Verdict: READY

## Gaps

none

## Checks

- Gate 5 gaps closed: the hotspot criterion no longer names a review REQUEST_CHANGES Spec-gaps fixture (the cases it lists, an IMPL_DEFECT acceptance-test and a NEEDS_HUMAN_REVIEW tech-lead report with Spec gaps, are in ENG-151's failing-fixture list); `Unverified assumptions` now lists the headless allow-rule assumption with the exit 2 / denied-call fallback; `NEEDS_DESIGN` covers "no ticket written", including the overlap outcome at `agents/ticket.md` (Size and overlap bullets), and design/M4.md's table row says the same.
- Item 13: word sets and keys match design/M4.md "Verdict block" and ENG-151 Scope 2a (review `tip` always except BLOCKER; implementer/docs `tip` only required on `needs_review`; suite `sha`/`environment` required on PASS/FAIL; tech-lead `pr:` on any word; acceptance-test `tip` on PASS/IMPL_DEFECT; Spec gaps only with NEEDS_SPEC/SPEC_GAP; Required fixes last before Verdict). Quoted current text exists at base: manage.md Rules "whose summary has no verdict" (the only statement of the missing-output rule in `agents/ commands/ pipelines/ references/ docs/ README.md`), `pipelines/standalone.md` line 49 and Sibling paths bullet, `spec-gate.md` Report back Gaps bullet, `common.md` Reports summary paragraph, CONTEXT.md line 34 (the On merge target).
- Renamed-word sites match a fresh search: `review.md` 3, 90, 190, 210; `tech-lead.md` 29, 62, 78, 85, 109; `manage.md` 405, 680, 1103; none in `docs/`, `README.md`, `scripts/`, `tests/`, `templates/`. `Status for the manager` sites: `implementer.md:159`, `docs.md:66`, both in Scope. `next.sh gaps` parses no heading, so the `## Spec gaps` rename breaks no script.
- Item 14: ENG-152 writes Rework in code and ENG-155 edits other manage.md sections (Driver handoff, the driver-Rework note, drive intro); no overlap with Rework in place step 1 or Rules.
- Item 16: every machine decision over the block is `verdict.py` with a named ENG-151 fixture; the unparsed rerun is decided by the `verdict.py` exit.
- Item 17: the `pr:`/`fail:` repeat exception and the eight-agent unparsed rule are each stated once (common.md, plus manage.md Rules pointing at it).
- Items 3, 8, 9, 10, 12: no open questions; decisions (g)-(j) reflected; On merge is one replace item; `high` is right; no validation.

## Notes

- `## Required fixes` XOR `## Spec gaps` ("never both") is not enforced by `verdict.py`: a review NEEDS_SPEC that also carries Required fixes still exits 0. The manager routes by word, so this is harmless; no change needed.
- Manager prose applying `criterion: <n>:` lines to Acceptance criteria is not code-tested (run-pass.py, ENG-152, does the same in code with tests). The damage is bounded (the next review reads the ticket, and the lint step runs), so not an untested hotspot, but a later ticket could have the manager call a shared script.
- Spec-gate's report order today is Verdict, Gaps, Notes; Notes must move above `## Spec gaps`. Implied by Scope 1; no decision needed.

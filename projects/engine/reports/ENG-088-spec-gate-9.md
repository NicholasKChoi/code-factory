# ENG-088 spec gate (report 9)

Read at origin/main (fetched). Ticket: tickets/ENG-088-simplify-must-run-skill.md (re-spec 3).

## Verdict: READY

Both gaps from report 7 are closed:

1. Docs: Scope now names the `scripts/allow.sh` header, `commands/init.md` "base, always", and the three `commands/upgrade.md` Permissions check spots (always-look-up list, no-flag list, missing-rule cost sentence). It puts the rule in the plain-`allow.sh` group and adds a test that reads each part separately. I grepped README, docs, commands, agents, references and pipelines for the always-allowed script set (`fold-knowledge` as the marker). The only places are allow.sh, init.md:167 and upgrade.md:31, 39 and 48, all covered.
2. Hotspot: the script holds the decisions, with its own acceptance test. The manager's exit mapping is pinned by verbatim `REQUIRED` rows: two call lines with their markers, and four exit lines whose actions are stated (stop and error keep tasks `tested`, push nothing, record tips, and run no suite). A header-versus-manage.md exit-code equality test is added, and each pin has a named mutation check.

## Checks passed

- Grounded: Batch gate step 2 (manage.md ~1065-1160) has no `agents/simplify.md`, and its brief says run `/simplify` in each task checkout. The fork-point and rebase text, "Record the new tips", and Recorded PR head's `branchTip` note exist. `scripts/discovery.sh`, `allow.sh` (a plain `rules` array), `test_manage_next_calls.py` (`REQUIRED` with a `## Batch gate` section), `test_allow_coverage.py` (EXEMPT list, CALL scan of manage.md) and the `ScratchCase` tests exist.
- Criteria are behavior-level. None pins a stale count, and none searches code. The script's argument syntax and exit code values are left to the implementer, who states them in the usage header, and a test cross-checks them.
- No open questions. Risk `high` is correct and the justification is stated. Invariants are named. Contracts and dependencies are fine, and size is about 125 LOC. The diagram is present. On merge `none` is correct. The proof line has at most five fields, so a hand check is fine. The live-agent Skill call is listed under Unverified assumptions. No overlap with other open tickets (ENG-091 is unrelated).
- `merge-base --is-ancestor` is the right check, and the self-attestation limits are stated.
- Docs the change touches (CHANGELOG, init, upgrade, allow header) are in Scope, and no migration is needed (no REPO.md or state format change).

## Notes (non-blocking)

- The relaunch rebase order (C rebased onto B's new tip) is carried out by the agent, and the script only prints the range. The criteria pin only that the call and exit lines say "relaunch over the printed range" and that step 2's rebase text is unchanged. The scenario-record criterion is review-read only. That is acceptable, since the rebase mechanics are reused unchanged and are out of scope.
- The new `test_allow_coverage.py` coverage depends on the call in manage.md using the `bash "${CLAUDE_PLUGIN_ROOT}/scripts/<name>"` form, which the Plugin paths invariant already requires.

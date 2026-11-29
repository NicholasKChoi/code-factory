# ENG-183 spec-gate report 2

Ticket-lint: exit 0, two warnings (criteria 41 and 42, review-only). Both criteria are on prose (commands/*.md, allow.sh header comment), which a reviewer may confirm. The runnable `--print` behavior has test criteria (37-40).

## Checks

- Grounded scope: `scripts/allow.sh` `rules=(...)` array, the header "Always allowed:" block, `commands/upgrade.md` Permissions check, and `commands/init.md` "base, always" bullet all exist at origin/main. The four named header-reading tests exist (`test_checkout.py:2120`, `test_checks_evidence.py:205`, `test_merge_message.py:420`, `test_upgrade_plan.py:188`). A grep for `Always allowed:` in `tests/` finds no others.
- Other statements of the base group: only `init.md`, `upgrade.md`, and the header. `commands/manage.md:47` states flags by group ("none for the base group") and stays correct.
- Invariants, contracts, dependencies, size (60 LOC), diagrams, On merge (`none`), risk (standard: no critical path or strong-model trigger), and open questions (none) are all fine.
- Rule exceptions: the ticket adds none.
- Unverified assumptions: none needed.

## Notes

- `--with-network` adds domains, not rules. The ticket says `--print` prints rules, so the implementer should leave domains out. The implementer may add a case for it.
- `upgrade.md` will call `allow.sh --print`, which has no allow rule (out of scope, stated). The permissions check is owner-run, so this is fine. If it later runs in a headless pass, the call will stop for approval.
- `allow.sh` puts `checks-evidence.sh` and `merge-message.sh` in the base array. `--print` will therefore list them even when `upgrade.md` skips them under `autoMerge.maxMergeRisk` and `babysit`. The ticket keeps those conditions, so the rewrite must filter the printed list by them.

## Verdict
verdict: READY

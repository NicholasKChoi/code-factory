# ENG-098 spec-gate report 2

**Verdict: READY**

Read at origin/main (fetched). No scratch checkout needed.

## Checks
- Grounded scope: `commands/manage.md` `### Auto-merge` holds the prepare call with `"<trailer>"` and `""` for none, and the `exit 0` bullet with `--subject "<subject>" --body-file <path>` and the subject single-quote sentence. In `tests/acceptance/test_merge_message.py`, the `PREPARE` constant, the merge-line `PROSE` row, and the "taken from those lines. Pass the subject..." row all exist as the ticket describes. The CLEAN pin, clean row, preparation-failure rows, permission row, and `TECH_LEAD_PROSE` do not quote the changed text.
- Other doc and test references: `grep` of `<trailer>` and `body-file <path>` over tests, commands, agents, references, and README finds only the same manage.md lines and the same test pins. `pipelines/retro.md` `--body-file <draft>` is unrelated, as the ticket says.
- Testable criteria: each criterion has an observable outcome. The mutation criterion works because every `PROSE` row is dropped in `test_each_dropped_phrase_is_missing`. A new pin for each quoting sentence fails when that sentence is removed. The criteria pin no counts, no line numbers, and no closed lists. The phrases are set by the implementer's prose in Scope.
- Open questions: none. Decisions and design: a standalone prose chore, so no design doc applies.
- Invariants: "Rules agree across agents" and "Merging stays gated" are named. The change does not alter gating.
- Contracts: the script's printed lines and usage (`[trailer]`) are unchanged. `scripts/allow.sh` allows `merge-message.sh *`, so a single-quoted trailer still matches.
- Risk `standard` is right. Prose only, no criticalPaths symbol, no invariant behavior change, and no strongModelTriggers item applies.
- On merge `none`, Docs (CHANGELOG bullet in Scope), Input validation (n/a), and Unverified assumptions `none` (no external behavior faked) are fine. Item 14: ENG-097 touches `merge-message.sh` only; the sibling ticket on Open-PR pass step 5 is explicitly out of scope, so no overlap.

## Gaps
none

## Notes
- The Scope pins `--subject '<subject>' --body-file '<path>'` only implicitly ("shows ... quoted that way"). The implementer should keep the new `PROSE` phrase text equal to the prose it writes. This is already implied.
- Batch edit of the `PREPARE` constant also changes the ordering check input; `test_order_breaks_are_caught` keeps working because it uses the same constant.

# ENG-093 spec-gate report 3

**Verdict: READY**

Checked at origin/main (fetched). No gaps.

- Grounded scope: `commands/manage.md` Batch gate step 2 and its Proof check paragraph exist. The stop wording ("A non-zero `git rebase --onto` reported by simplify stops the batch the same way: its tasks stay `tested`, nothing is pushed, cause under Needs you") and the relaunch wording ("a failed `checkout.sh fetch` or rebase in the relaunch stops the batch as above") match the ticket's Context. The Proof check paragraph says "after each simplify run" with no stopped-batch exception, as the ticket claims. `CHANGELOG.md` has `## Unreleased`.
- Testable criteria: a prose Chore, so it is checked by reading the rule. No search-over-code criterion, no stale counts.
- Invariants: "Rules agree across agents" is the right entry (Paths `commands/**`).
- Risk low and On merge none are right. The doc-only change has no contracts, no unverified assumptions, no validation, no diagrams, and no overlap with other graph tickets. ENG-092 is unrelated. The sibling script ticket is named out of scope.
- Docs: a grep found no other doc describing the proof-check/stop interaction. init.md, upgrade.md, and allow.sh only mention the script's permission rule.

## Notes (non-blocking)
- The ticket says "No existing test depends on this prose". `tests/acceptance/test_manage_next_calls.py` pins the neighboring Proof check lines verbatim under `## Batch gate`: the first-run and relaunch call lines, and the Exit 0, 3, 4, and error lines. `test_proof_check_exit_lines_cite_the_script_header_codes` also parses `Exit <n>, <verdict>` lines from that section. The new rule should be added as its own sentence or paragraph. It should not edit those lines or add a line shaped like `- Exit <n>, <verdict>:`. The acceptance suite (`python3 -m unittest discover -s tests/acceptance`) should pass unchanged. The criterion "pre-existing tests keep their assertions" already covers this.
- The new rule must not break the paragraph's "record each member's tip ... on every path below". Tips are still recorded on the stopped path, as the Scope says.

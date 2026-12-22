# ENG-311 spec-gate report 2

Read at origin/main. `code-repo.sh` and `ticket-lint.py` were run. Lint reported 0 errors and 4 sibling-overlap warnings, which are judged below.

## Notes

- The ticket's claims about the code are correct. `scripts/code-repo.sh` line 11 has the nested `$(dirname "$(git ... rev-parse --path-format=absolute --git-common-dir)")`. `scripts/allow.sh:49` has the same shape, `dirname "$(git rev-parse ... --git-common-dir)"`. That is `allow.sh`, not `code-repo.sh`, so Scope item 2's grep will find it. The ticket's "Out of scope: the `allow` table" does not exclude `scripts/allow.sh`, so the implementer must judge it. The other `dirname "$(` hits (`checks-evidence.sh:36`, `drive-loop.sh:132`, `drive-loop.sh:255`) wrap `dirname`, not a failing command.
- Callers confirmed in `scripts/` and `hooks/`: `checkout.sh:168`, `discovery.sh:25`, `drive-loop.sh:133`, `locate.sh:8`, `lock.sh:187`, `pull-main.sh:29` (already `|| repo=""`), `upgrade-plan.sh:35` (already `if !`), `link.py:135`, `reconcile.py:179`, `run-pass.py:431`, and `hooks/register.ts:62`.
- The existing test `tests/acceptance/test_checkout.py:2119` reads the header by splitting at `set -euo`. The header edit must stay above that line. `tests/acceptance/test_plugin_callers.py` and `test_run_pass.py` fake `code-repo` and are unaffected.
- Scope item 4 is correct that no existing test pins the `.` output.
- The `Docs: none, ...` line reads oddly, but the header update is in Scope.

## Spec gaps

- Dependencies (lint sibling-overlap with ENG-266, ENG-269, ENG-283, ENG-295) - `Depends on: none`, and the ticket does not say why it can run in parallel with them. ENG-266 is `tested` and names `scripts/code-repo.sh`. ENG-269, ENG-283 and ENG-295 are draft ports of or around the same file, and none of them depends on ENG-311. The ticket only says in Out of scope that ENG-269 ports "after this ticket". An implementer cannot tell whether ENG-311 must wait for ENG-266, or whether ENG-269 must carry the fixed behavior - proposed fix: state in the ticket why ENG-266 does not conflict (disjoint hunks) and add ENG-311 to the Depends on of ENG-269 (the port must preserve the non-zero failure). That keeps ENG-269 from rewriting the fix as throwaway work.
- Acceptance criterion 2 - "including for a path whose common-dir lookup would fail" has no constructible setup. `git -C <path> config` and `rev-parse` fail together for a path that is not a repo. In a real clone with the config set, `rev-parse` succeeds, so the check "a test fails if the fix consults `rev-parse` before the config" cannot fail by outcome, and the implementer would guess a setup. Proposed fix: rewrite it as "a clone whose `code-factory.repo` config is non-empty and differs from its own common-dir parent prints the config value and exits 0", which fails if the common dir wins. Drop the "rev-parse would fail" clause.
- Acceptance criterion 4 - "a test reads the documented code from the header and compares" does not say what format the header uses, so the test's parse rule is a guess. Proposed fix: Scope item 1 says the header states the exit code as an `Exit <n>` line, and the test extracts `<n>` from that line. Alternatively, drop the comparison and require only a test that the failing case exits with a non-zero code.
- Acceptance criterion 5 and Scope item 3 - they ask for a test per caller (about 11 sites) with "no caller edit expected", and they say callers are "found by grepping" at implement time. That makes the work size open-ended, and for `hooks/register.ts` it is "covered by its exit-code check" with no named test. Proposed fix: name the callers (the list above) and require one rule-level test. For the shell callers whose code runs the failure through `set -e`, a test runs a representative one (`locate.sh`, which has no `|| true`) outside a repo and sees a non-zero exit. For the Python callers, `reconcile.py` and `link.py` get a test only if an existing `test_plugin_callers.py` row does not already cover a non-zero `code-repo` result. State this explicitly so the implementer does not write 11 tests or skip some.
- Scope item 2 - `scripts/allow.sh:49` has the same defect. The ticket leaves it to an implementer-run grep and an unmarked "fix or list as not applicable". Proposed fix: add `scripts/allow.sh:49` to Scope item 2 by name, and say whether to fix it, with a test for the failing case, or to defer it to BACKLOG.md. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 5 owner=0 mechanical=1

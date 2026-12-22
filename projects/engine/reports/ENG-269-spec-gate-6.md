# ENG-269 spec-gate report 6

Ticket: projects/engine/tickets/ENG-269-port-code-repo.md (re-spec 2 applied). Read at origin/main after fetch. ENG-264, 266 and 268 are integrated, so I needed no dependency tip or scratch checkout. I did not run the model test or the acceptance suite.

Lint: exit 0, no errors. The warnings are sibling-overlap on hub files. They are rebase conflicts, not throwaway work. The one that deserves a look is ENG-312: it is `tested` and its Scope names `scripts/code-repo.sh`, but it edits only `docs/guide.md`. It avoids the file extension in the doc text, so it does not collide with the "no doc names code-repo.sh" criterion.

## Findings

- The re-spec 2 gap is closed: "new `scripts/code-repo.py` (Scope item 2)" is now stated at each first mention.
- A grep for `code-repo.sh` at origin/main (excluding `migrations/`) finds only the sites Scope lists or covers by rule. Those are the prompts, the seven shell callers, the `init-state.sh`, `pull-main.sh` and `upgrade-plan.sh` headers, the `drive-loop.sh` comment at line 83 and list at 156, `reconcile.py`, `run-pass.py`, and the tests including `bot/tests/test_discord.py`. The line-83 comment falls under the "comments that name it change" rule.
- The `.sh` behavior matches the model cases: `config --get` with stderr discarded, then the `rev-parse --path-format=absolute --git-common-dir` fallback, then `dirname`. The header has the `Exit 128:` line.
- Risk `high` is right (the `lock.sh` call line is a criticalPaths entry). Criterion 6 gives that call line a test that fails when it still names the `.sh`, which covers the hotspot.
- Unverified assumptions are listed. The ticket adds no exception clause and no new input validation. `On merge: none` is right.

## Spec gaps

- Acceptance criterion 5 - it says the docstring "names `code-repo.py` and no `.sh`". Scope item 2 makes the docstring the old header with only `code-repo.sh` changed to `code-repo.py`. That header also says "init-state.sh and checkout.sh record the code repo", so a test of "no `.sh`" fails on a correct port. An implementer must either break the criterion or rewrite the docstring text Scope fixes. Fix: change the criterion to "names `code-repo.py` and does not name `code-repo.sh`". [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=1

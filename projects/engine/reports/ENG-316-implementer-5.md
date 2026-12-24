# ENG-316 implementer report 5

Ticket ENG-316, branch `eng-316-simplify-rebases-independent-members`, tip `93394beb88e7bb754821f528fb991236257fe18e`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-316-simplify-rebases-independent-members`. Base `origin/main` at `6fc2736e`. Two commits.

## Files touched

- `scripts/gate.py`: `launch_simplify` appends ` base=<lower branch>` when the member's `state.deps` names a lower member of the brief (the last one bottom-up); the header `action: launch simplify` line states the contract. Nothing is stored in gate state.
- `agents/simplify.md`: description, Inputs (brief line contract and the three marks), Trim step 2 now rebase only onto the `base=` branch a line names.
- `scripts/simplify-proof.py`: header wording for `rebase <branch>` only.
- `references/manage/prs.md`: Batch gate actions row for `launch simplify`.
- `tests/acceptance/test_gate.py`: two expectations edited, three tests added, `row` helper base made to use the last listed dependency.

## Tests

`python3 -m unittest discover -s tests/acceptance -p test_gate.py`: 26 pass. `test_load_budget.py` (8) and `test_allow_coverage.py` (20) pass. `bot/tests`: 163 run, 66 skipped (discord.py absent locally), OK. No acceptance spec file is new: test_gate.py is a pre-existing spec that the ticket names.

Invariants encoded: the upper's line carries `base=<lower>`; independent members get exactly three fields; the base is the member depended on, not the one below; with several dependencies the last bottom-up wins; a dependency outside the brief (relaunch range) names nothing.

Pre-existing tests edited (ticket Scope, Tests bullet):
- `test_gate.py:test_high_batch_launches_simplify_with_the_members_bottom_up`: `eng-2` line expectation gains ` base=eng-1`.
- `test_gate.py:test_failing_batch_risk_treats_every_member_as_high`: same change.
- `test_gate.py:GateCase.row` helper: the checkout base for a multi-dependency row is the last listed dependency (needed by the new multi-dependency test; single-dependency rows unchanged).
- `test_missing_proof_relaunches_once_then_stops` unchanged; its three-field `eng-2` line covers criterion 4.

Not in the ticket's list: `mutation-items.py` did not list the second edited assertion (`test_failing_batch_risk...`); I mutated it anyway (below).

## Doc claims

- `gate.py` header: "plus one trailing `base=<lower branch>` field when the member depends on a lower member of the brief (the last such one)" - `gate.py:launch_simplify` (`base[-1]` over `in_brief[:i]` filtered by `state.deps`).
- `agents/simplify.md` Inputs: "followed by one trailing field `base=<lower branch>` when the member depends on a lower member of the batch (a member with no base has only the three fields)" - same code.
- `simplify-proof.py` header: "only rebased onto the new tip of the branch its brief line names" - states the agent rule in `agents/simplify.md` Inputs.
- `prs.md` row: "each line carrying the member's `base=<lower branch>` when it has one" - `launch_simplify`.

## Prose scenario (acceptance criterion 5)

Base prose at `6fc2736e`, `agents/simplify.md`:
- "**trim**: run `/simplify` in it, then rebase the next member up onto its new tip."
- "**rebase** (relaunch only): only rebase it onto the new tip below it."
- Trim step 2: "Rebase the next member up onto this member's tip, in this order:"

With briefs `eng-a <co> trim` and `eng-b <co> trim`, the base prose rebases `eng-b` onto `eng-a` (the next member up), which makes `eng-a` an ancestor of `eng-b`. With `eng-b <co> trim base=eng-a` it also rebases.

Changed prose: "**trim**: run `/simplify` in it, then rebase each member whose line has `base=` this member's branch." ; "**rebase** (relaunch only): only rebase it onto the `base=` branch its line names; with no `base=` leave it alone." ; "Rebase a member only onto the branch its own line names, never onto the member below it by position." ; step 2: "Rebase each member whose line has `base=` this member's branch onto this member's tip". With no `base=` on `eng-b`, nothing rebases it, so `git merge-base --is-ancestor eng-a eng-b` stays non-zero. With `base=eng-a`, it is rebased onto `eng-a`'s new tip. I ran no agent on these; this is a reading of the prose.

Bug regression at base: the new tests print no `base=` at the base (`gate.py` base emitted three fields), so `test_base_is_the_member_depended_on_not_the_one_below` and the edited rows fail there by construction (mutation "none" below reproduces the base's output). I did not run a separate `regress-ENG-316` scratch.

## Mutation checks

`mutation-items.py` line: `at 93394beb88e7bb754821f528fb991236257fe18e 4b8aa88e3326ceef`

| item | break | alternative | failing assertion |
|---|---|---|---|
| tests/acceptance/test_gate.py:122 | gate.py: drop the base suffix (`""`, the base's output) | none | test_gate.py:122 |
| tests/acceptance/test_gate.py:125 | gate.py: base = member directly below (`in_brief[max(i-1,0):i]`) | rejected alternative: "the member directly below" | test_gate.py:129 |
| claim test_gate.py:125 independent members carry no base | same break | same | test_gate.py:129 |
| tests/acceptance/test_gate.py:132 | same "directly below" break | same | test_gate.py:137 |
| claim test_gate.py:132 the middle member has no base | same break | same | test_gate.py:137 |
| claim test_gate.py:132 the top's base is the bottom | drop the suffix | none | test_gate.py:137 |
| tests/acceptance/test_gate.py:137 | drop the suffix | none | test_gate.py:137 |
| tests/acceptance/test_gate.py:141 | `base[-1]` -> `base[0]` | first dependency instead of last | test_gate.py:146 |
| tests/acceptance/test_gate.py:146 | same | same | test_gate.py:146 |
| claim test_gate.py:141 the last dependency wins | same | same | test_gate.py:146 |
| (not listed) test_gate.py:202 failing batch-risk row | drop the suffix | none | test_gate.py:202 |
| (not listed) test_gate.py:232 relaunch eng-2 has no base | candidate bases drawn from all members, not just the brief | dependency outside the brief named | test_gate.py:232 |

Checks ran in scratch `mutate-ENG-316` (`checkout.py scratch`, the task test file copied in and committed there; no install needed). `tree-record.py` on the task checkout before and after: status listing empty both times, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times. The scratch was reset with `git diff --exit-code` clean after each break and removed.

`mutation-items.py check` at the final tip with this report: exit 0, no output.

## Codegen, build, lint

`codegen` and `build` are empty in REPO.md. `lint`: `py_compile` over scripts and tests passes; `test_allow_coverage` and `test_load_budget` pass; `bash -n` and `shellcheck` not run (no shell files changed); `migration-check.py` not run (no state format change).

## Invariant check

Rules agree across agents: `gate.py` header, `agents/simplify.md`, `simplify-proof.py` header, and `prs.md` state one contract. Merging stays gated: no PR step touched. Plugin paths: simplify.md adds no absolute path.

## Others

- Unverified assumptions added: none.
- Defects fixed in changed code: none beyond the ticket.
- Out-of-scope findings: none.

## Verdict
verdict: needs_review
tip: 93394beb88e7bb754821f528fb991236257fe18e

# ENG-316: Simplify rebases a batch member only onto the member it depends on

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: high
- **Risk**: standard
- **Invariants**: Rules agree across agents (`agents/simplify.md`, `references/manage/prs.md`); Merging stays gated (`scripts/gate.py`, no PR step touched); Plugin paths stay portable (`agents/simplify.md`)
- **Unverified assumptions**: none
- **LOC estimate**: 45 (`scripts/gate.py` brief building and header, about 25; `agents/simplify.md` description, Inputs and Trim step 2, about 15; `scripts/simplify-proof.py` header and `references/manage/prs.md` row, about 5)
- **Depends on**: ENG-279, ENG-281, ENG-283, ENG-284
- **On merge**: none
- **Source**: BACKLOG follow-up of ENG-293; `reports/batch-ENG-289-ENG-293-tech-lead-3.md` (NOT_LINEAR)

## Context

`agents/simplify.md` Trim step 2 rebases every member onto the member below it whether or not it depends on it, so a batch of independent members (both based on `baseBranch`) becomes a stack and tech-lead returns `NOT_LINEAR` (seen: batch ENG-289/ENG-293, 2026-12-22, where `eng-293-port-discovery` ended up on top of `eng-289-port-lock`). The gate never tells simplify which member depends on which: `scripts/gate.py` `launch_simplify` prints only `brief: <branch> <checkout> trim|skip|rebase`, so the agent can only follow "the next member up", and the same prose also rebases onto the wrong member when the upper depends on a lower one that is not directly below it. The batch gate's own code already knows the dependencies (`gate.py` `skipped_trims` reads `state.deps` over the member rows; `batch.py` `Gate.base` picks the base for a member), and no test pins the rebase relation because the rebase is agent prose.

Docs: `references/manage/prs.md` Batch gate actions table

### Cause (from the RCA)

Not an RCA; traced here. `agents/simplify.md` Inputs (the `trim` and `skip` bullets) and Trim step 2 say "rebase the next member up" / "still rebase it onto a moved member below it", with the member order as the only input. `scripts/gate.py` `launch_simplify` builds the brief from `(branch, mark)` pairs, with no dependency data. Fix at both ends: the gate says which lower member each member is based on, and simplify rebases only onto that member.

## Scope

- **Brief line contract** (the one rule the `gate.py` header, `agents/simplify.md` Inputs, and the tests all state): a simplify `brief:` line is `<branch> <checkout> trim|skip|rebase`, followed by one trailing field `base=<lower branch>` when the member has a base in the brief. A member with no base keeps exactly today's three fields. No other field is added, and the field is always last.
- `scripts/gate.py`: `launch_simplify` appends `base=<lower branch>` to a member's line only when the member directly depends (`state.deps` of its graph row, the same source as `skipped_trims`) on a lower member that is also in this brief. Where it has several such dependencies the base is the one that comes last bottom-up (the rule `batch.py` `Gate.base` states for `<base>`). A dependency that is not a member of the brief (integrated, base-only, or below a relaunch range) names nothing. The first run (`start` path) and the relaunch (`simplified`) both go through `launch_simplify`, so both carry it; `launch_simplify` today gets only `(branch, mark)` pairs, so it needs the rows or deps passed in or read from `g` (implementer's choice). The base is computed when the brief is built and not stored in the gate's state (`g.d["range"]` keeps its `(branch, mark)` pairs), so no state format changes and no migration is needed. `simplified`'s `simplify-proof.py` arguments stay three per member. Update the `gate.py` header line `action: launch simplify ...` that states the brief format to the contract above.
- `agents/simplify.md`: the description line ("rebases the next branch up onto the new tip"), the Inputs bullets (`trim`: "rebase the next member up onto its new tip"; `skip`: "still rebase it onto a moved member below it"; `rebase`: "only rebase it onto the new tip below it"), and Trim step 2 ("Rebase the next member up onto this member's tip") all state the old rule. Inputs states the brief line contract above. After a member's trim or skip, rebase each member whose line carries `base=` this member's branch onto this member's new tip (steps 2.1 to 2.3 unchanged, with that member as the upper branch); a member whose line has no `base=` field is never rebased, and `rebase` (relaunch only) means rebase it onto the `base=` branch its line names (a `rebase` line with no `base=` is left alone). The failure rule (`simplify-stop`) stays and applies per rebase. Do not rebase a member onto a member its line does not name.
- `scripts/simplify-proof.py` header: the `rebase <branch>` output line says a rebase member "is only rebased onto the new tip below it", which states the old rule; it becomes untrue. Only the header wording changes; the script's logic, arguments, and output lines do not.
- `references/manage/prs.md`: the Batch gate actions table row `launch simplify <model> <report>` says "the `brief:` lines as its members"; it must say each line may carry the member's `base=` branch.
- Tests: `tests/acceptance/test_gate.py` brief assertions of a member that depends on a lower member in the brief get the new expected line with `base=`; any other test keeps its expectation. Examples the search found: `test_high_batch_launches_simplify_with_the_members_bottom_up` and `test_failing_batch_risk_treats_every_member_as_high` (built on `two(...)`, where ENG-2 depends on ENG-1, so the `eng-2` line gains `base=eng-1`); `test_missing_proof_relaunches_once_then_stops` keeps its three-field `eng-2` line, since ENG-1 is below the relaunch range. `tests/acceptance/test_simplify_proof.py` is unaffected (the proof script's arguments do not change).
- Doc search done (agents, commands, pipelines, references, docs, the top-level readme, scripts, tests): the old rule is stated only at the `agents/simplify.md`, `scripts/simplify-proof.py` header, and `scripts/gate.py` header sites above; `references/manage/prs.md` names the brief lines. No other site.

**Out of scope:** `batch.py` (it already decides the batch's bases); `simplify-proof.py` logic and its member args; how tech-lead checks linearity; rewriting already stacked branches in a past batch.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] (respec 1) A test with two members where the upper depends on the lower asserts the upper's brief line is `<branch> <checkout> <mark> base=<lower branch>` and the lower's line keeps three fields; fails at the base, which prints no `base=` field.
- [ ] (respec 1) A test with three members where the top depends on the bottom but not on the middle asserts the top's line carries `base=` the bottom's branch, not the middle's, and the middle's line has no `base=` field; fails if the base is chosen as "the member directly below".
- [ ] (respec 1) A test with independent members (no `dependsOn` between them) asserts every brief line has exactly three fields; fails if any line carries `base=`.
- [ ] (respec 1) A test of the relaunch (a range whose lowest member depends on a member outside the range) asserts that member's line has no `base=` field; fails if a dependency outside the brief is named.
- [ ] (respec 1) Prose scenario (the fix to `agents/simplify.md` is prose; Context's cause is both the missing data and the prose): given a batch brief of `eng-a <checkout> trim` and `eng-b <checkout> trim`, neither with a `base=` field, the corrected prose has the agent trim each and run no rebase of `eng-b` onto `eng-a`, so `git merge-base --is-ancestor eng-a eng-b` stays non-zero; given `eng-b <checkout> trim base=eng-a`, it rebases `eng-b` onto `eng-a`'s new tip. The base prose rebases `eng-b` onto `eng-a` in both. The `agents/simplify.md` Inputs, the `gate.py` header, and the `prs.md` row state the same brief line contract as Scope. The implementer's report quotes the base prose (file and base SHA) and the changed prose.
- [ ] Existing tests keep their assertions apart from the brief rows the dependency change alters; the implementer lists every test edited.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-22

- Underspecified: the brief line's new format; the ticket said a line "names" its base without saying where or how, so the `gate.py` header, `agents/simplify.md` Inputs and the tests could each pick a different form.
- Changed: Scope states the contract (one trailing `base=<lower branch>` field after the mark; a member with no base keeps today's three fields), the base is not stored in gate state, criteria 1-5 assert that form, and the stale-doc sites (`agents/simplify.md` description and Inputs, `scripts/simplify-proof.py` header, `scripts/gate.py` header, `references/manage/prs.md` row) are each listed as required edits rather than conditional ones.
- Branch work: none exists (no branch for ENG-316).

## Rework 1 - 2026-12-23 (review, text)
Source: reports/ENG-316-review-6.md; passed tips: none; bounced tip: 93394beb88e7bb754821f528fb991236257fe18e

### Required fixes
- [x] agents/simplify.md:15 - (text) replace "followed by one trailing field `base=<lower branch>` when the member depends on a lower member of the batch (a member with no base has only the three fields)." with exactly:
  "followed by one trailing field `base=<lower branch>` when the member depends on a lower member given in this prompt, the last such one bottom-up (a member with no base has only the three fields)."

## Rework 2 - 2026-12-23 (babysit)
Source: reports/pr-402-babysitter-1.md; passed tips: review=9fd519fcf281b6d42e0dd3c46aa3f0e4201539d2, acceptance-test=aa87d745c05c5766efd06c99c48127f29de0153a; bounced tip: aa87d745c05c5766efd06c99c48127f29de0153a

Findings: CI acceptance shard 3 fails `tests/acceptance/test_simplify_proof.py:182` (`HeaderTest.test_docstring_is_the_archived_sh_header_with_the_name_changed`): the ticket's new usage wording in `scripts/simplify-proof.py` (the "only rebased onto the new tip of the branch its brief line names" line, ~:98) no longer equals the archived `.sh` header the test compares against. Deterministic, caused by this diff.

### Required fixes
- [ ] tests/acceptance/test_simplify_proof.py:182 - make the header test pass with the intended new wording: keep the `simplify-proof.py` docstring as ENG-316 states it and update the test so the expected header is the archived header with the name change plus the one ticketed wording substitution (an explicit, named replacement in the test), so every other header line is still compared against the archive. Record a mutation claim row for the changed assertion line. Run the whole `test_simplify_proof.py` and the shard-3 modules locally.

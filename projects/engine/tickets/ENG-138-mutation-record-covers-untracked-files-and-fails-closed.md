# ENG-138: The mutation before/after record covers untracked files and fails closed

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Rules agree across agents (`agents/**`, `references/**` match: the record step in `references/common.md` and the report lines in `agents/implementer.md` and `agents/acceptance-test.md` must describe the same record); Merging stays gated (`scripts/**` match: the new allow rule is for a read-only script and adds no PR open, un-draft, or merge step); Plugin paths stay portable (`agents/**` match: the script is referred to as `${CLAUDE_PLUGIN_ROOT}/scripts/...`)
- **Unverified assumptions**: none
- **LOC estimate**: 40 (new `scripts/tree-record.sh` about 30, `scripts/allow.sh` rule and header, prose edits in `references/common.md`, the two agent files, `CHANGELOG.md`)
- **Depends on**: ENG-129
- **On merge**: none
- **Source**: follow-up from `reports/ENG-125-review-6.md` notes 1 and 2

## Context

The mutation check's step 1 and step 5 record in `references/common.md` (Tests, "A mutation check never edits the task checkout") are `git status --porcelain --untracked-files=all` plus `git diff --binary HEAD | git hash-object --stdin`. That hash reads only tracked changes, so a stray break written into a new, still-untracked production file leaves both records identical; and the pipe has no `pipefail`, so a run in a wrong directory hashes empty input on both sides and the records match. The existing gates did not catch it because the record is prose that no test runs. The fix moves the record into a script with a stated contract and tests, which the prose calls.

Docs: none, `Document the mutation before/after record script`

## Scope

- Add `scripts/tree-record.sh <dir>`, with a usage header stating the contract (exemplar: `scripts/simplify-proof.sh` header, `scripts/discovery.sh` for `set -euo pipefail`). It prints the `git status --porcelain --untracked-files=all` listing of `<dir>` and one content hash that changes when any tracked change (as `git diff --binary HEAD` sees it) or the content of any untracked, non-ignored file changes (a rename or a new path counts too). It uses `pipefail` and `git -C <dir>`, and exits non-zero with no hash line when `<dir>` is not a git work tree or any git command fails, so a failed before-record and a failed after-record can never match. The header states output lines and exit codes.
- `references/common.md`, Tests, mutation steps 1 and 5: call the script for the record instead of the inline commands, and keep the existing statement of why status alone is not enough, now covering untracked contents. A failed script call is reported as `blocked`, not recorded as a match.
- `agents/implementer.md` Report back and `agents/acceptance-test.md` Report back (the Mutation checks bullet, as ENG-129 leaves it): the "status listing and tracked-diff hash" wording becomes untrue; the bullet describes the record the script prints.
- `scripts/allow.sh`: add an allow rule for the script and name it in the header's always-allowed list. Every test that pins the allow rule set (for example `tests/acceptance/test_allow_coverage.py`) must still pass.
- `CHANGELOG.md`: an entry under `## Unreleased`.
- Add `tests/acceptance/test_tree_record.py` on `ScratchCase` (exemplar `tests/acceptance/test_lock.py`).

**Out of scope:** the ordering or wording of steps 2-4, what happens when the before and after records differ (ENG-125 review note 4), `agents/ticket.md`'s own scratch step, the `suite` agent's `git status` step.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] A test fails at the base behavior (the tracked-diff-only hash): in a clean repo, creating an untracked file, then editing its content, changes the script's hash.
- [ ] The script's hash differs between a clean tree and a tree with a new untracked file, and between a tracked file's two different edits; an ignored file's change does not alter it.
- [ ] Running the script on a directory that is not a git work tree, and on a missing directory, exits non-zero and prints no hash line; a test fails if a failed `git diff` upstream of the hash is swallowed (the realistic wrong implementation is the unguarded pipe hashing empty input).
- [ ] Running it twice on an unchanged tree prints identical output.
- [ ] `references/common.md` mutation steps 1 and 5 and the Mutation checks bullet in both agent files describe the same record, and none of them describes it as a tracked-diff-only hash (a doc-wording check scoped to those three files, no match count).
- [ ] The allow rules include the script, and the existing allow-coverage test passes.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Rework 1 - 2026-11-22 (review)

Findings (reports/ENG-138-review-4.md; reviewed tip 8cd2248):
- scripts/tree-record.sh:15: an empty <dir> records the cwd and exits 0 with a hash line.
- tests/acceptance/test_tree_record.py:71,78: no break fails the "no hash line" assertions on their own.
- tests/acceptance/test_tree_record.py:53: no break reaches the ignored-file content-edit assertion.
- references/common.md:213,232: "a failed call is `blocked`" disagrees with acceptance-test's BLOCKER (text).

Required fixes:
- [x] Require a non-empty <dir> (`-n $1`), exit 2; add a test calling the script with "" expecting exit 2 and no hash line.
- [x] Record a break that prints the hash and still exits 1 (`|| rc=1` then `exit "${rc:-0}"`) so the no-hash-line assertions fail on their own.
- [x] Split the ignored-file assertion into two subTests (appears / content changes), each with its own break.
- [x] Apply the common.md:213 and :232 replacement text from review-4 verbatim.
- [x] chmod 755 scripts/tree-record.sh to match the other scripts.

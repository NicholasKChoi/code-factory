# ENG-316 implementer report 10 (Rework 2)

- Ticket ENG-316, branch `eng-316-simplify-rebases-independent-members`, tip `c6db768941cec73ee949f9f19b0778273405ee66` (one new commit on top of `origin/<branch>` aa87d745; no rebase, nothing pushed).
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-316-simplify-rebases-independent-members`.
- Own-commit check: the branch had no local-only commits before the pass and `checkout.py task` was not re-run (existing checkout resumed at the origin tip); tip equalled `origin/<branch>`.

## Files touched

- `tests/acceptance/test_simplify_proof.py`: `HeaderTest` now builds the expected header from the archived `.sh` header, applies the name change, then one named replacement (`only rebased onto the new tip below it` -> `only rebased onto the new tip of the branch its brief line names`), and compares the whole text with the docstring. `scripts/simplify-proof.py` is unchanged.

## Tests run

- `test_simplify_proof.py` alone: 17 tests OK.
- Shard 3 modules (`scripts/ci-shard.py 3 6`, run through `scripts/test-parallel.py`): 26/26 modules passed.
- Invariant encoded: every header line other than the one ticketed line still equals the archive.
- Pre-existing test edited: `tests/acceptance/test_simplify_proof.py:HeaderTest.test_docstring_is_the_archived_sh_header_with_the_name_changed`; the expected value gains the one named substitution; allowed by Rework 2's Required fixes.

## Doc claims

None added or changed in this pass.

## Pinned outputs

None.

## Mutation checks

at c6db768941cec73ee949f9f19b0778273405ee66 7beafcf23feba272

| item | break | alternative | failing assertion |
|---|---|---|---|
| tests/acceptance/test_simplify_proof.py:185 | `scripts/simplify-proof.py` ~:98 wording "names" -> "names it" | none | test_simplify_proof.py:185 |
| claim tests/acceptance/test_simplify_proof.py:185 every other header line still equals the archive | `simplify-proof.py` header line `Exits: 0 pass;` -> `Exits: 1 pass;` | none | test_simplify_proof.py:185 |
| claim tests/acceptance/test_simplify_proof.py:185 the ticketed wording is the docstring's | same wording break as the first row | none | test_simplify_proof.py:185 |
| tests/acceptance/test_gate.py:122 | gate.py: drop the base suffix | none | test_gate.py:122 |
| tests/acceptance/test_gate.py:125 | gate.py: base = member directly below | rejected alternative | test_gate.py:129 |
| claim tests/acceptance/test_gate.py:125 independent members carry no base | same break | same | test_gate.py:129 |
| tests/acceptance/test_gate.py:132 | same "directly below" break | same | test_gate.py:137 |
| claim tests/acceptance/test_gate.py:132 the middle member has no base | same break | same | test_gate.py:137 |
| claim tests/acceptance/test_gate.py:132 the top's base is the bottom | drop the suffix | none | test_gate.py:137 |
| tests/acceptance/test_gate.py:137 | drop the suffix | none | test_gate.py:137 |
| tests/acceptance/test_gate.py:141 | `base[-1]` -> `base[0]` | first dependency instead of last | test_gate.py:146 |
| claim tests/acceptance/test_gate.py:141 the last dependency wins | same | same | test_gate.py:146 |
| tests/acceptance/test_gate.py:146 | same | same | test_gate.py:146 |
| tests/acceptance/test_gate.py:228 | candidate bases drawn from all members | dependency outside the brief named | test_gate.py:231 |
| claim tests/acceptance/test_gate.py:228 the relaunch keeps the upper member's base | drop the suffix | none | test_gate.py:231 |
| tests/acceptance/test_gate.py:230 | gate.py: action word `launch simplify` -> `launch simplifyx` | none | test_gate.py:230 |
| tests/acceptance/test_gate.py:231 | candidate bases drawn from all members | dependency outside the brief named | test_gate.py:231 |

The gate rows repeat the table of `ENG-316-implementer-5.md`/`-7.md` (gate tests and `gate.py` are unchanged in this pass; rows 228 to 231 are the relaunch test those reports list as :232). I re-ran only the new `test_simplify_proof.py` breaks. An earlier added assertion `want.count(old_line) == 1` was deleted: no production break can fail it.

The two simplify-proof breaks ran in scratch `mutate-ENG-316` (committed copy of the changed test file; no provisioning needed, no dependencies). `tree-record.py` on the task checkout before the scratch: ` M tests/acceptance/test_simplify_proof.py`, hash `38a953cd85db582b4046ad1fb04bdb00d4060d21`; after: same listing, hash `1d2dcd03507aa34003f99bf71afb263116d8e299`. The hashes differ only because I deleted the `count` assertion in the task checkout between the two records, after the first record and before copying to the scratch. The scratch ran the final test file.

## Others

- Codegen, build: not set. Lint: `py_compile` of the changed test passes; the full `commands.lint` and `commands.unit` were not run (only a test file changed). Shard 3 modules, including `test_load_budget`, pass.
- Invariant check: no invariant touched.
- Unverified assumptions added: none. Defects fixed: the CI failure at `test_simplify_proof.py:182`. Out-of-scope findings: none.

## Verdict
verdict: needs_review
tip: c6db768941cec73ee949f9f19b0778273405ee66

# ENG-132 implementer report 5

- Ticket: ENG-132 (Feature, risk high), first pass (Re-spec 1 is the newest section; no branch existed).
- Branch: `eng-132-tech-lead-sonnet-simplify-high-only`, tip `debb34920a13eb70378717622b0c05fcba098d61`, base `origin/main` (b393358).
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-132-tech-lead-sonnet-simplify-high-only`
- Own-commit check: skipped (checkout did not exist before the call).

## Files touched

- `scripts/batch-risk.sh` (new, 100755): usage header contract; risk max, tech-lead model, simplify run/none, per-member trim/skip; unknown word counts as high with one stderr warning; exit 2 on no args or odd count.
- `tests/acceptance/test_batch_risk.py` (new): three table tests on `ScratchCase` (`with_state = False`), script run as subprocess.
- `scripts/allow.sh`: base rule `Bash(bash $scripts/batch-risk.sh *)`; header "Always allowed" names `batch-risk`.
- `commands/manage.md`: Risk and model choice tech-lead row + batch-risk definition; Lean "Gates on a low row" clause; Batch gate step 1 **Risk** paragraph (call, pass-through, warning `issue:`, fallback limited to non-zero exit or denial); step 2 `simplify: none` skip, `trim`-only brief, three `low` -> `skip` replacements; step 4 launch on `tech-lead:` model after `models` override.
- `commands/init.md`: base bullet lists `batch-risk.sh`.
- `commands/upgrade.md`: always-looked-up list, no-flag list, and cost text gain `batch-risk.sh`.
- `docs/guide.md`: "Spend where the risk is" bullet; BATCH row script list adds `batch-risk.sh`.
- `README.md`: simplify trims each batch's high-risk tickets.
- `scripts/simplify-proof.sh`: header `skip` meaning names a `batch-risk.sh` `skip` member instead of a `low` risk member.
- `CHANGELOG.md`: one Unreleased entry.

## Tests

- `python3 -m unittest discover -s tests/acceptance -p test_batch_risk.py -v`: 3 tests, 3 pass (12 subtests). Invariants encoded: batch risk is the max over members; tech-lead `opus` only with a `high` member; `simplify: run` iff a `high` member; `trim` exactly for `high` members, in input order; unknown word fails closed (high, exit 0, one warning naming branch and word); malformed call exits 2 with usage only on stderr and empty stdout; no stderr on a valid call.
- `python3 -m unittest discover -s tests/acceptance -p test_allow_coverage.py`: 15 pass (the new manage.md call has its rule).
- `python3 -m unittest discover -s tests/acceptance -p test_simplify_proof.py`: pass (header edit does not affect its `Exits:` parse).
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 114 run, OK, 37 skipped (discord.py absent locally, per Tooling gaps).
- Full `commands.acceptance` not run (acceptance-test's).
- Acceptance spec added: `tests/acceptance/test_batch_risk.py`, single-file command `cd tests/acceptance && python3 -m unittest -v test_batch_risk` (also via `discover -p`), result OK. `acceptanceSetup` is empty.

No pre-existing test edited.

## Doc claims

- batch-risk.sh header: each output line and rule, "Reads no file and calls nothing", "Exits: 0 decided; 2 usage" — true of `scripts/batch-risk.sh` body (only `echo`, `case`, arithmetic; single `exit 2`).
- manage.md "tech-lead's column is the batch risk: the highest confirmed risk among batch members, base-only branches not counted, as `scripts/batch-risk.sh` prints it (Batch gate step 1)." — `batch-risk.sh` max loop; step 1 already excludes base-only branches from the risk list.
- manage.md step 1 Risk paragraph — states the caller contract from the ticket Scope; "an unknown risk word, which the script counts as `high`" is `batch-risk.sh` `*)` branch.
- manage.md step 4 "it runs its reduced check when every member is `low`" — `agents/tech-lead.md` keys its reduced check on every member `low` (ticket Scope, unchanged).
- upgrade.md "without the `batch-risk.sh` rule the batch gate's risk call is denied and the gate treats every member as `high`" — manage.md step 1 fallback.
- guide.md "simplify trims only high-risk tickets, and tech-lead runs on the strongest model only for a batch that holds one." — manage.md step 2 / Risk table row (subject to a `models` override, as every model statement in the guide).
- README.md "simplify trims each batch's high-risk tickets before suite" — step 2.
- simplify-proof.sh header "a `skip` member of `batch-risk.sh`" — manage.md proof-check call passes `skip` for those.
- CHANGELOG entry reread against whole diff; each clause matches.

## Pinned outputs

None (no engine-returned values pinned).

## Mutation checks

Ran in scratch `mutate-ENG-132` (created with `checkout.sh scratch ... mutate-ENG-132 <branch> <branch>`; no uncommitted state to copy; no provisioning needed: stdlib python and bash only, `codegen`/`acceptanceSetup` empty). Each break applied by a driver, the test file run, then `git checkout -- <file>` and `git diff --exit-code` before the next. Baseline after all breaks: both test files pass. Task checkout record before and after: status listing empty, tracked-diff hash `e69de29bb2d1d6434b8b29ae775ad8c2e48c5391` both times (match). Scratch removed.

Every break failed on the named assertion (no ERROR, no timeout):

| break (`scripts/batch-risk.sh` unless noted) | failing check |
|---|---|
| :38 batch risk from bottom member only (rejected alternative) | decisions rows mix, middle-high, top-high; unknown typo row (stdout list) |
| :38 batch risk from top member only (rejected alternative) | rows mix, bottom-high, middle-high; unknown typo row |
| :43 low batch -> `opus` | all-low row stdout |
| :43 low batch -> `simplify: run` | all-low row stdout |
| :44 standard -> `opus` (base rule "opus unless all low", the rejected alternative) | mix row, all-standard row |
| :39 trim every non-low member (base simplify rule, rejected alternative) | mix, all-standard, three high rows, typo row |
| :44 standard -> `simplify: run` | mix, all-standard rows |
| :39 high member gets `skip` | three high rows, three unknown rows |
| :45 high -> `sonnet` | three high rows, three unknown rows |
| :45 high -> `simplify: none` | three high rows, three unknown rows |
| :39 member lines reversed | every multi-member row (input order) |
| :29 warning on every member | `assertEqual(stderr, "")` in decisions rows; warning count in unknown rows |
| :35 unknown word exits 3 | unknown rows returncode |
| :35 unknown word fails open as low | unknown rows stdout (typo, other-case, empty-only) |
| :29 case-insensitive match (`${word,,}`, rejected alternative "another case") | other-case row: warning count 0 != 1 |
| :34 no warning | unknown rows warning count |
| :34 warning twice | unknown rows warning count 2 != 1 |
| :34 warning omits branch | `assertIn(" for <branch>;")` |
| :34 warning omits word | `assertIn("'<word>'")` |
| :18 no-args accepted | no-arguments row returncode 0 != 2 |
| :18 odd count accepted | odd-count row returncode 1 != 2 |
| :20 usage exit 1 | both malformed rows returncode |
| :19 usage to stdout | both rows `stdout == ""` |
| :19 usage text replaced | both rows `assertIn("usage: batch-risk.sh")` |
| :18 decision line printed before usage exit | both rows `stdout == ""` |
| `scripts/allow.sh:59` rule removed | `test_allow_coverage` `test_every_prompt_call_is_allowed_or_exempt`: "bash batch-risk.sh: no allow.sh rule matches" |

## Codegen, build, lint

- codegen, build: not set in REPO.md.
- `commands.lint`: exit 0 (bash -n, py_compile, shellcheck -S warning all clean).
- No stage skipped; no acceptance spec left unrun.

## Invariant check

- Rules agree across agents: grep of `agents/ commands/ pipelines/ references/ docs/ README.md scripts/simplify-proof.sh` for simplify/low and tech-lead/opus|sonnet finds no remaining statement that simplify skips only `low` or tech-lead runs `opus` without a `high` member. Lean clause "tech-lead runs on `sonnet`" kept as is.
- Merging stays gated: `batch-risk.sh` only prints; no gh or push.
- Plugin paths stay portable: manage.md calls `${CLAUDE_PLUGIN_ROOT}/scripts/batch-risk.sh`.
- No REPO.md field or state format change; no migration.

## Unverified assumptions added

None (the script calls nothing; the existing Agent-model-override assumption is unchanged).

## Out-of-scope findings

None.

## Status

`needs_review`

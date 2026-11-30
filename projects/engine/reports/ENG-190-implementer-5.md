# ENG-190 implementer report

- Ticket: ENG-190 (Bug, high risk)
- Branch: `eng-190-babysit-green-skipped-required-check`
- Tip: `6a0d6040745db929937c89e29bb6e8c53ebafc5b`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-190-babysit-green-skipped-required-check`
- Base: `origin/main` at `77971430499da012012ac60a370c769bdc17d584` (includes ENG-181: `scripts/required-checks.sh`, the `--factory`/`--bound` call, exit 5 and 124 handling)
- Own-commit check: skipped. The checkout did not exist before the call.

## Files touched

- `commands/manage.md`: after a babysitter GREEN with `requireChecks` true, the manager always makes the `checks-evidence.sh` call before any `merge.sh run`. This rule is now in every statement of the babysit GREEN merge path.
- `commands/init.md`: the `requiredChecks` offer names a workflow with no `name:` by its repo-relative path.
- `docs/guide.md`: the babysitter row says a babysitter GREEN does not stand in for a skipped or failed required check.
- `tests/acceptance/test_checks_evidence.py`: new test `test_logged_green_does_not_qualify_a_skipped_required_check`.

No script changes, as Scope requires.

## Tests

- `tests/acceptance/test_checks_evidence.py` alone: `cd tests/acceptance && timeout 300 python3 -m unittest test_checks_evidence -v`. 12 tests, 12 OK. This single-file command comes from `commands.acceptance` (`python3 -m unittest discover -s tests/acceptance`). `acceptanceSetup` is empty.
- The new test encodes one rule. With `requiredChecks: [ci]`, a `ci` check `skipping`, a logged `#12 babysit: GREEN at <A>`, and recorded head = current head = A, `checks-evidence.sh` exits 1, calls `pr checks`, and prints no `qualified at` line; its line reads `not qualified at A`. With `requiredChecks: []`, the same log gives exit 0 with no `pr checks` call, and the pin is A.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 118 ran, OK, 41 skipped (no discord.py locally; this is a known tooling gap).
- I edited no pre-existing test.

## Bug regression at base

- Test: `tests/acceptance/test_checks_evidence.py::RequiredChecksEvidenceTest::test_logged_green_does_not_qualify_a_skipped_required_check`
- Base: `77971430499da012012ac60a370c769bdc17d584`, in the `regress-ENG-190` scratch (since removed).
- Command: `cd tests/acceptance && timeout 120 python3 -W ignore -m unittest test_checks_evidence.RequiredChecksEvidenceTest.test_logged_green_does_not_qualify_a_skipped_required_check`
- Result at base: **passes (OK)**. This is expected, not a gap. The ticket puts the defect in prose: Scope says "No script changes", and Context says `checks-evidence.sh` already ignores a logged GREEN when `requiredChecks` is non-empty. The test guards the script decision the corrected prose now relies on, and criterion 1 asks for a test that fails under the shortcut mutation. That mutation is row 1 in the table below.
- Review should judge this against the Bug rule. The runnable part of the fix is a guard test for behavior the base already has, and the defect itself is in prose. The prose record follows.

### Prose record (base SHA 7797143)

Scenario: `requireChecks` true, `maxMergeRisk` set, `requiredChecks: [ci]`, `ci` skipped. `ci-wait.sh` exits 1 and the babysitter returns GREEN.

Base prose (`commands/manage.md`, Mode `babysit`):

> - GREEN: as above (the failure had already been retried, or there were no checks).

> On GREEN, with `autoMerge.maxMergeRisk` set, merge the PR, pinned per Auto-merge (Head pin), if it
> qualifies under Auto-merge, or log its decline per Auto-merge (Decline line) if it does not or
> `merge.sh run` declines it. Never merge or un-draft outside Auto-merge.

Base prose (`commands/manage.md`, Auto-merge checks condition):

> - with `requireChecks` true, one of these judged its current head and passed: `ci-wait.sh` exited 0; in a
>   drive pass (`CODE_FACTORY_DRIVE_PASS=1`), babysit's foreground `checks-evidence.sh` call exited 0; or,
>   for the open-PR pass, its own step 3 `checks-evidence.sh` call exited 0 (step 3 decides it alone).

None of the base sources covers a babysitter GREEN after a non-zero wait. "On GREEN ... merge" plus Head pin's "babysit GREEN" bullet leaves the scenario undefined, and a walk can read it as a merge. That is wrong behavior.

Changed prose (`commands/manage.md`, Mode `babysit`):

> - GREEN: record it as above (the failure had already been retried, or there were no checks), but
>   it is not itself checks evidence: with `requireChecks` true, On GREEN (below) judges the head
>   with `checks-evidence.sh` before any merge.

> ... Never merge or un-draft outside Auto-merge. Its checks condition, with
> `requireChecks` true, comes from where the GREEN came from:
>
> - the wait's exit 0: that exit is the evidence.
> - a `code-factory:babysitter` GREEN verdict (the wait exited non-zero): the verdict is not evidence,
>   since the babysitter reads `gh pr checks` without `autoMerge.requiredChecks` and can return GREEN
>   for a required check that was skipped or failed. In or outside a drive pass, after the GREEN line is
>   logged and before any `merge.sh run`, always make the foreground call open-PR pass step 3 makes,
>   `bash "${CLAUDE_PLUGIN_ROOT}/scripts/checks-evidence.sh" <host>/<repo> <PR> <recorded head> "$PROJECT_DIR"`,
>   with the recorded head from `openPRs.<PR>.headSha`, at its default 300 s bound with the Bash tool
>   timeout above it (6 minutes). The script decides whether the logged GREEN counts (only with
>   `autoMerge.requiredChecks` empty, at an unmoved head) and otherwise runs `ci-wait.sh`. Exit 0 meets
>   the checks condition. Any non-zero exit means the PR does not qualify: log its decline under the
>   Decline line class for that exit, with the call's output line as the detail; exit 5 is also
>   handled as open-PR pass step 3 handles it (an `issue:` and a handoff item), and a denied call as
>   the denied `checks-evidence.sh` call above.
>
> With `requireChecks` false, no call is made, and a GREEN of either kind merges when the other
> conditions hold. A PR declined on GREEN ends the walk's work on it, and the walk moves up the stack
> as after any PR that does not qualify (whose PRs above then fail the `stack` condition).

Changed prose (Auto-merge checks condition):

> ... babysit's foreground `checks-evidence.sh` call exited 0;
>   after a babysitter GREEN verdict, babysit's `checks-evidence.sh` call on that GREEN exited 0 (Mode
>   `babysit`, On GREEN; the verdict itself is never evidence); or, for the open-PR pass, its own step 3
>   `checks-evidence.sh` call exited 0 (step 3 decides it alone).

In the scenario, the call runs `ci-wait.sh`, which exits 1 for `skipping`, so the script exits 1. That gives a `checks-failed` decline line and no `merge.sh run`. With `requiredChecks: []`, the logged GREEN at an unmoved head qualifies without waiting. With `requireChecks` false, no call is made.

Init scenario: `ci.yml` has `name: CI` and `lint.yml` has no `name:`.
- Base `commands/init.md` line 99-100: "the `name:` of each workflow file, else its file name". This offers `lint.yml`.
- Changed: "as GitHub reports them in a check's `workflow` field: the `name:` of each workflow file, else its repo-relative path (`.github/workflows/<file>`), since a bare file name never matches". This offers `CI` and `.github/workflows/lint.yml`.

## Fold sites (commands/manage.md)

I searched for `GREEN` over `commands/`, `agents/`, `pipelines/`, `references/`, `docs/`, and `README.md`. Merge-path statements turned up only in `commands/manage.md`. `agents/babysitter.md` is out of scope, and line 351 (the `ci` route line) only lists outcomes. Every site below now states the rule:

- open-PR pass step 2
- Stale PR body's Auto-merge bullet
- Auto-merge intro ("Three callers")
- the checks condition
- Head pin's babysit GREEN bullet: the pin stays the recorded head, and the call's `qualified at` head is never the pin
- Decline line `<reason>` detail
- Rebases `--in-flight`
- Rebases `start` bullet
- Mode `babysit` Exit 0 bullet
- the verdict GREEN bullet
- On GREEN

## Doc claims

- `commands/manage.md` On GREEN: "the babysitter reads `gh pr checks` without `autoMerge.requiredChecks`". Source: `agents/babysitter.md` step 2 reads checks with no required list; `ci-wait.sh` alone reads `required-checks.sh`.
- "The script decides whether the logged GREEN counts (only with `autoMerge.requiredChecks` empty, at an unmoved head) and otherwise runs `ci-wait.sh`". Source: `scripts/checks-evidence.sh`, `if [[ -z $required && $head == "$recorded" ]]` and then the `ci-wait.sh` call.
- "at its default 300 s bound". Source: `checks-evidence.sh` `bound=${5:-300}`.
- "exit 5 ... (an `issue:` and a handoff item)". Source: open-PR pass step 3 text.
- "a denied call as the denied `checks-evidence.sh` call above". Source: the Mode `babysit` denied-call paragraph.
- Head pin: "whose `qualified at` head is never the pin here". This is a rule statement, consistent with the existing "It stays the pin" sentence.
- `docs/guide.md`: "with `requireChecks` true, the manager re-judges the head with `checks-evidence.sh` before merging". Source: the On GREEN prose above.
- `commands/init.md`: the repo-relative path claim rests on the ticket's existing Unverified assumption about the `workflow` field.

## Pinned outputs

none

## Mutation checks

`at 6a0d6040745db929937c89e29bb6e8c53ebafc5b 362261a5d05df235`. I re-ran it at the final tip and got the same hash.

| Item | Break | Alternative substituted | Failing assertion |
|------|-------|-------------------------|-------------------|
| `tests/acceptance/test_checks_evidence.py:196` test, row `[ci]` (`:199`/`:198`), assertion `:205` | `scripts/checks-evidence.sh:52` `if [[ -z $required && $head == "$recorded" ]]` -> `if [[ $head == "$recorded" ]]` | a logged GREEN shortcuts a non-empty list (the rejected alternative, and the shape the defect allows) | `test_checks_evidence.py:205` (`0 != 1`, row `[ci]`) |
| row `[]` (`:199`), assertion `:206` | `scripts/checks-evidence.sh:52` -> `if false; then` (no logged-GREEN shortcut at all) | always run `ci-wait.sh` | `test_checks_evidence.py:206` (`True != False`, `['pr view', 'pr checks']`, row `[]`) |
| assertion `:207` | `scripts/checks-evidence.sh` `*)` branch prints `#$pr: qualified at $head (ci-wait.sh exited $code)` | - | `test_checks_evidence.py:207` (via `assert_pin` :74, row `[ci]`) |
| claimed case "skipped required check" (test name), row `[ci]` | `scripts/ci-wait.sh` bad set `("fail", "cancel", "skipping")` -> `("fail", "cancel")` | `skipping` counted as not failed | `test_checks_evidence.py:205` (`124 != 1`, row `[ci]`) |

- All breaks ran in the `mutate-ENG-190` scratch (`checkout.sh scratch ... mutate-ENG-190 <branch> <branch>`). Before each next break I reset with `git checkout -- <file>` and checked `git diff --exit-code`.
- The scratch is removed.
- `tree-record.sh` before and after: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, with an empty status listing both times. The two match.
- Provisioning: none needed. Stdlib Python and bash; there is no lockfile, and `codegen` and `acceptanceSetup` are empty.

## Codegen, build, lint

- codegen: not set.
- build: not set.
- lint (`commands.lint` via run.sh): exit 0.
- `git diff --stat origin/main`: only the 4 files listed above. No tool-made changes.

## Invariant check

- Merging stays gated: upheld. The new path adds a call that can only decline before `merge.sh run`. Merges still go only through Auto-merge.
- Rules agree across agents: upheld. Every babysit GREEN merge-path statement in `commands/manage.md` carries the same rule, and `docs/guide.md` agrees. No agent, pipeline, or reference states the merge path.
- Plugin paths stay portable: upheld. The new call uses `${CLAUDE_PLUGIN_ROOT}/scripts/checks-evidence.sh`.

## Unverified assumptions added

none. The new test uses the existing `gh` stub. The `workflow`-field assumption was already listed.

## Out-of-scope findings

none

## Verdict
verdict: needs_review
tip: 6a0d6040745db929937c89e29bb6e8c53ebafc5b

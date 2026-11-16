# ENG-049 implementer 4 (Rework 3)

- Ticket: ENG-049, rework pass against the Rework 3 checklist (Re-spec 3 scope). All five boxes are ticked.
- Branch: eng-049-retro-pick-reconciles-open-prs. Base: origin/main. The base is unchanged; checkout.sh reused the existing checkout.
- Tip: 6086b193e1dc475d86cda3400c94b2bc89079540 (one new commit on a006e40)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-049-retro-pick-reconciles-open-prs

## Files touched

- `scripts/checks-evidence.sh` (new, mode 755): decides whether Auto-merge's checks condition is met at the PR's current head.
- `tests/acceptance/test_checks_evidence.py` (new): the eight Scope cases, the usage errors, the header contents, and the allow.sh rule.
- `scripts/allow.sh`: adds the `Bash(bash $scripts/checks-evidence.sh *)` rule and names `checks-evidence` in the "Always allowed:" header list.
- `commands/manage.md`: rewrote the checks bullet of open-PR pass step 3 so it calls the script.
- `CHANGELOG.md`: the Unreleased entry now names the script and the allow rule. It no longer describes a `ci-wait.sh` run spelled out in manage.md.
- Ticket (state, not code): ticked the Rework 3 boxes and added one Unverified assumption.

## Script behavior

Usage: `checks-evidence.sh <host/owner/repo> <pr> <recorded-head> <project-dir> <true|false> [bound-seconds]`. The bound defaults to 300 s, and the header says ci-wait.sh polls every 30 s. Decision order:

1. Validates the arguments: 5 or 6 of them; `pr` is a positive integer; repo and project are non-empty; babysit is `true` or `false`; the bound is a positive integer. Anything else exits 2 before any gh call.
2. Runs `gh pr view <pr> --repo <repo> --json headRefOid --jq .headRefOid`. If the call fails, or the head is not 7-64 lowercase hex (empty included), it exits 1 and makes no other call.
3. If the current head equals the recorded head, it greps `<project>/reports/run-*.md` for `#<pr> babysit: GREEN at <head>` followed by a non-hex character or end of line. A match exits 0.
4. With babysit false, it exits 3.
5. Otherwise it runs `timeout <bound> bash <dir>/ci-wait.sh <repo> <pr> 30 >&2` and exits with that result (0, 124, or the pass-through code).

It prints exactly one stdout line naming the outcome and the head it judged; ci-wait.sh's output goes to stderr. It runs no `gh pr ready`, `gh pr merge`, or any other write.

Orphaned processes (spec-gate note 1): GNU `timeout` (without `--foreground`) signals its whole process group, so the `gh pr checks` grandchild dies too. The test stub also `exec`s its sleep. Test 7 asserts the call returns in under 15 s against a 30 s stub sleep, so a leftover child holding the pipe would fail it.

## Tests

- `python3 -m unittest test_checks_evidence`: 7 tests, all pass. The 7 tests are a 9-row decision table, test 7, a 2-row test 8, a 4-row usage table, the header test, and 2 allow tests.
- Invariants these tests encode:
  - The recorded head is never taken as the current head.
  - A GREEN line counts only for this PR as a whole token, at exactly the current head (not a prefix or extension of it), and only when the current head equals the recorded head.
  - With babysit false, CI is never watched.
  - A wait that passes qualifies the PR.
  - The wait is bounded and exits 124.
  - An unknown head fails closed with no `pr checks` call.
  - A usage error makes no gh call.
  - A plain allow.sh run adds the rule, and the allow.sh header names the script.
- Each row writes the run-log fixture, then asserts it exists and holds its lines. Case 6 also asserts the log holds no GREEN.
- The gh stub is in the test file (`ChecksEvidenceCase.stub_gh`). It answers `pr view` and `pr checks` differently and appends each subcommand to a calls file. `Scratch.stub_gh` is unchanged.
- Full suites: `commands.unit` ran 71 tests, OK (18 skipped, no discord.py). `commands.acceptance` ran 279 tests, OK.

## Pre-existing tests edited

None.

## Mutation checks

A driver script outside the commit applied each break to the script, ran the test module, and restored the file. `git status` was clean of mutants afterwards, and the driver was deleted. Every mutant was killed:

| Break | Failed assertion (subtest) |
|---|---|
| trust recorded head (`head=$recorded; if true`) | case 1: `0 != 3`; "nothing recorded" row |
| ignore babysit false (`if false`) | cases 1, 4, 5 (x3), "nothing recorded": `0 != 3` |
| drop PR-number match (`#[0-9]+`) | case 5 (PR 13/123): `0 != 3` |
| PR-number prefix (`#$pr[0-9]*`) | case 5 (PR 13/123): `0 != 3` |
| GREEN at any SHA | cases 3, 4, 5 prefix, 5 extension |
| drop SHA terminator | case 5 extension: `0 != 3` |
| ignore logged GREEN | case 2: `3 != 0` |
| never qualify through the wait | case 6: `3 != 0` |
| unbounded wait (no `timeout`) | test 7: `0 != 124` |
| ignore gh pr view failure | test 8 "view fails": `0 == 0` |
| accept empty head | test 8 "empty head": `0 == 0` |
| accept any babysit value | usage "babysit yes": `0 != 2` |
| allow.sh rule dropped | `test_plain_allow_adds_the_checks_evidence_rule` |

These cover the three wrong scripts the ticket names: trusting the recorded head, ignoring babysit, and dropping the PR-number match.

## Doc claims

- `scripts/checks-evidence.sh` header: each Exit line matches a code path in the script.
  - "Exit 1: gh pr view failed or returned no head": the two `exit 1` branches.
  - "Exit 3: ... babysit false": the `babysit == false` branch.
  - "Exit 124": `timeout`.
  - "ci-wait.sh polls every 30 seconds": the literal `30` argument.
  - "Reads only": the script's only gh call is `pr view`; ci-wait.sh runs only `gh pr checks`.
- manage.md:771-782: "decided only by this call ... Bash tool timeout above its 5-minute bound (6 minutes)" matches the script's default `bound=300`. Two more claims:
  - "The script judges the PR's current head on GitHub, accepts a logged babysit GREEN only at that head, and runs `ci-wait.sh` only when `babysit` is true": the script's steps 2-5.
  - "Every other exit (1 ..., 3 ..., 124 ..., any other a failed or missing check)": the script header and ci-wait.sh's header ("a check failed, there are no checks, or gh errored").
- manage.md: "Its one output line is the step 5 `<reason>`" is a rule for the pass, backed by the script printing exactly one stdout line (asserted in test_decisions).
- manage.md: "With `requireChecks` false the pass does not call the script" is a rule for the pass, from the Scope.
- CHANGELOG: "exits 0 only then" matches the script's steps 3 and 5. "`scripts/allow.sh` always allows `bash <plugin>/scripts/checks-evidence.sh *`" matches the `rules` array in allow.sh.
- allow.sh header: "Always allowed: ... checks-evidence ..." matches the `rules` array.

## Sweep (script lists and CI-watching statements)

Files and areas checked:
- `commands/` (manage.md, init.md, upgrade.md)
- `pipelines/`, `agents/`, `references/`
- `docs/guide.md`, `templates/REPO.md`, `README.md`

Grep terms: `ci-wait`, `allow.sh`, `bookkeeping script`, `pr-comments` (to find script lists), and "watch... CI".

Results:
- The only list claiming completeness is the allow.sh "Always allowed:" header. Updated.
- `init.md:167` ("the read-only and bookkeeping scripts") is not an enumeration. Still true.
- `manage.md:1049` (Auto-merge condition "ci-wait.sh exited 0 on its current head") is unchanged by scope. Still true: the logged GREEN is a babysit ci-wait.sh exit 0, and the script's wait is a ci-wait.sh run.
- `manage.md:1070` ("never watches CI on its own" when babysit is false) is unchanged and true: the script exits 3 before any CI watch.
- `templates/REPO.md:57` is unchanged and true.
- `docs/guide.md:177` ("CI is watched by a shell script, and a model is called only when a check fails") is still true.
- `agents/babysitter.md:3` is still true.

Sentences changed: only the manage.md checks bullet and the CHANGELOG lines above.

## Codegen, build, lint

- codegen and build are not set in REPO.md.
- lint (`bash -n`, py_compile, `shellcheck -S warning` on all scripts and migrations; shellcheck present): passes.
- `git diff --stat origin/main` shows only the ticket's files. There are no tool-made changes.

## Invariant check

- **Merging stays gated:** upheld. The new script makes no gh write, and no gate or babysitter launches from the pass.
- **Rules agree across agents:** upheld. The manage.md bullet, the script header, and the CHANGELOG state the same exits and behavior.
- **Plugin paths stay portable:** upheld. manage.md uses `${CLAUDE_PLUGIN_ROOT}/scripts/checks-evidence.sh`.

## Unverified assumptions added

- `gh pr view <n> --json headRefOid --jq .headRefOid` prints the bare lowercase hex SHA on one line. The test stub prints exactly that. Anything else makes the script exit 1, so it fails closed.

## Out-of-scope findings

- Repos that ran `allow.sh` before this change lack the new rule. The `commands/upgrade.md` Permissions check only looks for `gh pr merge`, so it never prompts a re-run.
  - Effect: a headless pass's checks-evidence call is denied. That fails closed: the candidate is not auto-merged and goes under Needs you.
  - Fix: a backlog item to have upgrade check the base rules too, or tell owners to re-run `allow.sh`.

## Status

needs_review

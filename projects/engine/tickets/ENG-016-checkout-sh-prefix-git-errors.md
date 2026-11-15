# ENG-016: Prefix every git error in checkout.sh and name the failed git call in the trap line

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: none
- **Unverified assumptions**: none
- **LOC estimate**: 35 (scripts/checkout.sh: `git_q`, the ERR trap, `drop_origin_refs`, `clone_into_tmp`, and the other unwrapped git calls the audit covers)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "scripts/checkout.sh: git calls not wrapped in `git_q`" (from ENG-003 implementer 2)

## Context

Every `scripts/checkout.sh` failure is meant to print only `checkout.sh:`-prefixed lines. Two paths break that. A git call outside `git_q` prints git's own unprefixed stderr (for example `drop_origin_refs` pipes `git for-each-ref` into `git update-ref --stdin`, and neither end's stderr is captured). And when a bare `git_q` call fails, the ERR trap prints `checkout.sh: failed: return 1`, which does not say which git call failed.

### Cause

- `scripts/checkout.sh`, `drop_origin_refs` and the `for-each-ref ... | while` loop in `clone_into_tmp`: neither end of these pipes is wrapped, so git writes straight to stderr. The same holds for the other unwrapped calls listed in Scope.
- `scripts/checkout.sh`, `git_q` plus the top-level `trap ... ERR`: `set -E` makes the trap fire inside `git_q` at its `return 1`, so `BASH_COMMAND` is `return 1` and not the git call.

### Evidence

Minimal repro in bash with `set -Eeuo pipefail`, the same ERR trap, and a function that does `if ! out=$(false); then return 1; fi`: the trap prints `failed: return 1`. The spec gate reproduced it at the base.

### Ruled out

Existing tests in `tests/acceptance/test_checkout.py` pass because `fail_git` writes a wrapper that exits 1 and prints nothing, and the tests assert the exit code and that a message is present (`assert_exit`). No test makes a failing git print to stderr, and none checks the `failed:` line's text.

## Scope

- **Trap end state.** When a `git_q` call fails and the caller does not handle the failure, stderr holds git's captured output with each line `checkout.sh:`-prefixed (as `git_q` prints it today, when git printed anything), followed by exactly one `checkout.sh: failed:` line that contains the git subcommand that failed (`clone`, `config`, `update-ref`, ...; the subcommand, not the `-C <dir>` that may precede it). No line reads `failed: return 1`. The implementer picks the mechanism (reporting from `git_q`, or making the trap skip a `return`). A `git_q` call whose caller handles the failure (`git_q ... || die ...` in `convert_worktree`) keeps printing only its own `die` message and no `failed:` line.
- **Pipes.** Route both ends of the `drop_origin_refs` pipe (`for-each-ref` and `update-ref --no-deref --stdin`) and the `for-each-ref --format='%(refname:short)' refs/heads/ | while` loop in `clone_into_tmp` through the prefixing path, so a failure at either end prints only prefixed lines. A failure at either end still fails the step and the command (pipefail).
- **Audit.** Every other `git` call in `scripts/checkout.sh` (the `migrate`/`convert` section included) that is not inside `git_q` and does not already send stderr to `/dev/null` gets its stderr prefixed or silenced. Calls the audit found at the base, as examples: `is_dirty` `status`; `untracked_hit` `diff` and both `ls-files`; `decide_reconcile` `cherry` and both `merge-base --is-ancestor`; the `symbolic-ref -q HEAD` reads in `reconcile`, `reconcile_and_fetch`, and `cmd_fetch`; the `rev-parse --git-common-dir` read in `cmd_convert`. Calls that read stdout keep reading it and keep their existing `|| die` messages and exit codes.
- **Deliberate probes.** A probe whose non-zero exit is an answer, not an error, keeps its control flow: the two `merge-base --is-ancestor` calls, the `symbolic-ref -q ... || true` reads, and the probes that already discard stderr (`fetch_origin`'s origin fetch, `sha_of`, `project_of`, `kind_of`, `load_origin`, `valid_branch`, `classify_legacy`'s `rev-parse`, the `config --get` and `config --remove-section` reads). A probe may silence its stderr instead of prefixing it, but must not print it raw.
- **Docs.** Add an entry to `CHANGELOG.md` `## Unreleased` saying that checkout.sh failures print only `checkout.sh:`-prefixed lines and that the `failed:` line names the git subcommand. The exit-code table in the header comment of `scripts/checkout.sh` ("1 git or filesystem failure") stays true and needs no change; no other doc quotes the trap line.
- **Tests.** Add to `tests/acceptance/test_checkout.py` a helper alongside `fail_git` whose wrapper, on a pattern match, prints a marker line to stderr and exits non-zero. Pre-existing tests keep their assertions.

**Out of scope:** changing exit codes, the `usage` text, which git calls are made, the text of existing `die` messages, or other scripts.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] (respec 1) When the `update-ref --stdin` end of `drop_origin_refs` fails (a git wrapper matching `--stdin`, so the earlier `update-ref --no-deref HEAD HEAD` in `clone_into_tmp` still succeeds, that prints a raw line to stderr and exits non-zero), the command exits 1 and every stderr line starts with `checkout.sh:`. When only the `for-each-ref` end of that pipe fails the same way, the command also exits 1 with every stderr line prefixed. A test fails if git's raw line reaches stderr or if a failing `for-each-ref` end lets the command succeed.
- [ ] (respec 1) When a bare `git_q` call fails, stderr contains a `checkout.sh:`-prefixed line holding the failed git subcommand, exactly one `checkout.sh: failed:` line, and no `failed: return 1` line; the raw stderr git printed appears too, prefixed. A table test covers at least the `clone` and `config code-factory.repo` steps of `task` with a wrapper that prints a raw line, and fails if the trap reports `return 1`, prints two `failed:` lines, or drops git's own message.
- [ ] (respec 1) A table test has one row per audited unwrapped git call that can run on a reachable path of `task`, `fetch`, `scratch`, or `convert` (the `for-each-ref` in `clone_into_tmp`, `status`, `diff`, both `ls-files`, `cherry`, both `merge-base --is-ancestor`, the `symbolic-ref -q HEAD` reads, the `rev-parse --git-common-dir` in `convert`, and any other call the audit wraps). Each row makes that call print a raw line to stderr and exit non-zero, and asserts every stderr line starts with `checkout.sh:`, whatever the exit code. Each row fails at the base. Pre-existing tests keep their assertions.
- [ ] (respec 1) A deliberate probe that fails keeps its control flow: a failing `merge-base --is-ancestor` still leads to the cherry check rather than an exit at the probe, and a failing `symbolic-ref -q HEAD` read is still treated as a detached HEAD.
- [ ] A failing `drop_origin_refs` (either end) leaves no `.tmp-*` entry and no target dir, as the existing failed-clone cases require.
- [ ] (respec 1) `CHANGELOG.md` `## Unreleased` has an entry describing the prefixed-only failure output and the `failed:` line naming the git subcommand.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-15

- Underspecified: the prefix criterion held at the base (`fail_git` prints nothing), "names the git call" had no checkable form, the trap fix left two end states open, the `clone_into_tmp` `for-each-ref` pipe and the CHANGELOG entry were missing, and the failing `update-ref` was not pinned to the `--stdin` call.
- Changed: Scope fixes one trap end state (prefixed git stderr, then exactly one `failed:` line with the subcommand), names the pipes, lists audit calls and deliberate probes, and adds the marker-printing test helper and CHANGELOG entry; criteria 1-4 and 6 rewritten or added.
- Branch work: no branch exists for this ticket; nothing to keep.

## Rework 1 - 2026-11-15 (review)

### Findings
- tests/acceptance/test_checkout.py GitStderrTest: eight tests (status, diff, ls-files --others, cherry, branch listing, convert rev-parse, ...) repeat the same four-line tail; criterion 3 asks for one table with a row per audited call.

### Required fixes
- [x] Fold the repeated tests into one subTest table of (setup, pattern, command, expected exit) plus a shared assert helper; keep the merge-base/symbolic-ref probe tests and the existing git_q and drop-pair tables.
- [x] Remove the stray blank line after the CHANGELOG bullet.

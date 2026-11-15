# ENG-016 implementer 1

Status: needs_review
Branch: eng-016-checkout-sh-prefix-git-errors, tip 6bb2f975779dbd3c370616789f0f056ce243dba8
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-016-checkout-sh-prefix-git-errors

## Files
- scripts/checkout.sh: new `git_p` (git with stderr prefixed, stdout and status passed through); `on_err` trap handler; `git_q` records the git call (minus `-C <dir>`); unwrapped git calls routed through `git_p`; `cmd_convert` rev-parse read now `|| die 1`.
- tests/acceptance/test_checkout.py: `noisy_git(pattern, nth)` helper beside `fail_git`; new `GitStderrTest` (12 tests).
- CHANGELOG.md: Unreleased entry.

## Mechanism
`set -E` fires the ERR trap on `return 1` inside `git_q`, but bash does not fire it again at the caller. So the trap handler, when BASH_COMMAND is a `return`, prints `checkout.sh: failed: git <args without -C dir>` from the `git_call` global that `git_q` set. A handled `git_q ... || die` never reaches the trap, so it prints only its die message. `git_p` used: both ends of the `drop_origin_refs` pipe, the `clone_into_tmp` branch listing, `is_dirty` status, `untracked_hit` diff and both ls-files, both merge-base probes, cherry, the three `symbolic-ref` reads, and the convert `rev-parse --git-common-dir`. Probes keep their control flow (stderr is prefixed, not silenced). Other unwrapped calls already send stderr to /dev/null.

Behavior change: convert's common-dir read failing now ends with `checkout.sh: cannot read the git dir of <code>` (exit 1) rather than an unprefixed realpath error.

## Tests
- Acceptance: full `python3 -m unittest discover -s tests/acceptance`: 246 run, OK (1 expected failure, pre-existing). Unit (bot): 71 OK, 18 skipped. Lint: bash -n, py_compile, shellcheck -S warning clean. No build/codegen configured.
- `GitStderrTest` encodes: failed `git_q` (clone, config code-factory.repo) gives prefixed raw line, exactly one `failed:` line containing the subcommand, no `return 1`; either end of the origin-ref drop fails the command with prefixed output and no `.tmp-*`/target; one test per audited call (branch listing, status, diff, ls-files `--`, ls-files `--others`, cherry, convert rev-parse, symbolic-ref in fetch); probes: failing `merge-base --is-ancestor` (first, second, both) still reaches reset (`updated`), failing `symbolic-ref -q HEAD` still reads as detached (`reused`).
- Deviation from "table test": the audited-call rows each need different repo state, so they are separate methods sharing the helper, not subTest rows. Two-call tables (git_q, drop pair) are subTest tables.
- No pre-existing test edited. I did not run each new test against the base; mutations below show each fails when its `git_p` is reverted (equivalent to the base for that call).

## Mutation checks (each undone via git checkout; tree clean)
- checkout.sh drop_origin_refs `git_p ... update-ref --no-deref --stdin` -> `git`: drop-pair test failed "unprefixed stderr line: 'RAWGIT boom'".
- on_err `cmd="git $git_call"` line removed: git_q test failed "'clone' not found in 'checkout.sh: failed: return 1'".
- cherry `git_p`->`git`: cherry test failed unprefixed line. Second merge-base probe `git_p`->`git`: probe test failed unprefixed line (nth=2). status: status test failed. fetch symbolic-ref `--short`: fetch test failed. clone_into_tmp branch listing: listing test failed.
- Not mutated individually: diff, both ls-files, convert rev-parse, first merge-base, reconcile symbolic-ref (same one-token change each; their tests passed only after the wrap was added, but I did not revert each).

## Doc claims
- CHANGELOG: "`scripts/checkout.sh` failures print only `checkout.sh:`-prefixed lines: ..." true for the listed calls (git_p sites above); the failed line reads `failed: git <subcommand and args>` from `on_err`.
- Comment in checkout.sh: "A `return` inside git_q reports the git call it wrapped; a handled git_q never reaches the trap." (`on_err`; ERR trap is suppressed under `||`).

## Invariants / assumptions
No INVARIANTS entries apply beyond the LESSONS fail-closed rule: no `|| true` added; the pipe failures still fail via pipefail. Unverified assumptions added: none.

## Out-of-scope findings
- `untracked_hit`: `[[ -z $(git_p ls-files -- ...) ]]` treats a failing ls-files as "untracked file present" (exit 4 rather than 1). Fails closed, so left alone; exit code differs from the sibling `ls-files --others` check.

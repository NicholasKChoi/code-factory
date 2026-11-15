# ENG-016 spec gate 1

Verdict: NEEDS_SPEC

Checked at origin/main. The trap claim reproduces: a minimal `set -Eeuo pipefail` script with the same trap prints `failed: return 1`. `drop_origin_refs` (scripts/checkout.sh:265-268) and `git_q` (96-102) match the ticket. No test greps `failed:` or `return 1`, so changing the trap text breaks no existing test.

## Gaps

1. Acceptance criteria, criterion 3 - holds at the base, so it cannot fail. `fail_git` (tests/acceptance/test_checkout.py:171) writes a wrapper that does `exit 1` and prints nothing. On the clone, config, cherry, status, diff and ls-files paths the only stderr is `checkout.sh: failed: return 1` or a prefixed `die`, and both are already prefixed. The criterion therefore checks nothing about unprefixed git stderr, and the audit bullet in Scope has no test. Fix: replace it with a rule. For each audited unwrapped git call that can fail on a user-reachable path (`for-each-ref` at line 256, `status` 314, `diff` 322, `ls-files` 329/335, `cherry` 360, `merge-base` 353/356, `rev-parse` 829, and any other the audit finds), a wrapper that exits non-zero AND prints a raw line to stderr leaves every stderr line `checkout.sh:`-prefixed. Use a table test over the patterns, with a new helper that prints a marker line. Say which calls are deliberate probes and stay silent.
2. Acceptance criteria, criterion 2 - "names the git call that failed" is vague. The subcommand is not `$1` when `-C <dir>` precedes it, so an implementer guesses the format. Fix: "the failure output contains a `checkout.sh:`-prefixed line holding the failed git subcommand (`clone`, `config`, ...) and no line `failed: return 1`". Table the clone and `config code-factory.repo` cases. Also state that the git subcommand and its own stderr, when present, both appear prefixed.
3. Scope, trap fix - the choice is left open ("for example..."). Either is acceptable, but Scope must state one end-state behaviour so criterion 2 is checkable. Also say whether a failure inside `git_q` prints exactly one `failed:` line and whether `git_q`'s captured git stderr is still printed before it.
4. Scope / Docs - not stated: `CHANGELOG.md` `## Unreleased` needs an entry (CLAUDE.md rule). Add it to Scope. The header comment at checkout.sh:62 ("1 git or filesystem failure") needs no change, but the ticket should say so.
5. Acceptance criteria, criterion 1 and 4 - the wrapper must fail only the `update-ref --stdin` end, since `fail_git`'s pattern match has to select it (`--stdin` pattern works). Name that pattern in the criterion so `update-ref --no-deref HEAD HEAD` (line 255) is not the call that fails. Add that when only the `for-each-ref` end fails, the function still fails (pipefail).

## Notes

- The Source line cites BACKLOG.md; the backlog entry is not in `$FACTORY_DIR/BACKLOG.md` at the base (only the ENG-011 item is there). Fine if it was already removed; the manager may confirm.
- Line 256's `git for-each-ref ... | while` in `clone_into_tmp` is not named in Scope but falls under the audit. Name it explicitly so it is not missed.
- Invariants, risk (low, since only an error-path message changes and exit codes stay), size (25 LOC), diagrams, On merge (`none`), Unverified assumptions (`none` is right: git is real in the harness), open questions (none), and input validation all pass.

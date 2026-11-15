## Summary
Every `scripts/checkout.sh` failure now prints only `checkout.sh:`-prefixed lines. Git calls outside `git_q` (the origin-ref drop pipe, the branch listing in `clone_into_tmp`, and the status, diff, ls-files, cherry, merge-base, symbolic-ref, and git-common-dir reads) go through a new `git_p` that prefixes git's stderr and passes stdout and the exit status through. The ERR trap's `failed:` line now names the git call that failed instead of `failed: return 1`. Exit codes, `die` messages, and which git calls run are unchanged; deliberate probes (`merge-base --is-ancestor`, `symbolic-ref -q ... || true`) keep their control flow.

## Merge risk
**low** - a revert fully undoes it, no CLI, config, or exit-code change, and it touches none of the `criticalPaths` symbols (`read_rows`, `judge_checkout`, `clear_scratch_path`); acceptance tests pin the changed output.

## Review focus
No hotspots: failure-path output only, and every changed line has an assertion. The `on_err` mapping (`scripts/checkout.sh:79-88`) is pinned by `tests/acceptance/test_checkout.py`: `test_failed_git_q_names_the_git_call_in_one_failed_line`; the pipe ends and the convert read by `test_failure_in_the_clone_ref_steps_fails_the_command` and `test_failing_git_common_dir_read_in_convert_is_prefixed`.

## Reviewer guide
Reviewable change: +51/-15 LoC in `scripts/checkout.sh` (tests +125 and CHANGELOG +1 excluded)
- [`scripts/checkout.sh`](https://github.com/NicholasKChoi/code-factory/pull/61/files#diff-9a1f27ce003993721c6eeb3f2cdbe635c853ad9a92edba83ffc896f949f164fb) - `on_err` and `git_q` record the wrapped git call for the trap line; `git_p` prefixes stderr; the unwrapped git calls switch to it. Verify handled `git_q ... || die` callers still print no `failed:` line.

## Invariants and scope
Invariants touched: none. Does not change exit codes, usage text, `die` messages, or which git calls are made.

<!-- cf-stack -->
### Stack

Merge bottom-up (this PR marked `->`):

- -> #61

# Tech-lead: batch ENG-252-ENG-252

## Decision

OPENED. I found no blockers and no untested hotspots. Re-spec 3 fixed the earlier NEEDS_SPEC gap (`merge.sh open` ignored archived integrated rows), and a test now pins the fix.

- https://github.com/NicholasKChoi/code-factory/pull/346 - base `main` - new - head 3b45cd9db0b0ed87f48111c37b590cfd27414b4a (draft)

### Merge risk
**high** - this code decides whether the factory merges a PR; a wrong `qualified` result merges into `main`, which reverting this PR does not undo.

### Review focus
- [`scripts/automerge.py:180-190`](https://github.com/NicholasKChoi/code-factory/pull/346/files#diff-a416a44abfa2ffc2251d667b8799c8ad7311f39b1a82c9b9fb6a889e03dd5514R180-R190) - a wrong pin source (the recorded head for the open-PR pass, or a SHA read from a non-zero checks line) merges a head no check judged - check that only exit 0 lines are searched for `qualified at`, and that a non-zero exit for `open-pr` with checks gives the checks class - pinned by [`tests/acceptance/test_automerge.py`: test_pin_source_per_caller_and_the_no_head_cases, test_a_non_zero_checks_exit_is_never_passing_evidence](https://github.com/NicholasKChoi/code-factory/pull/346/files#diff-f58617e31ee0d69d8390e81a83b7bb1559185292643a082bbe1cdd1cfb8bb633R303-R349)
- [`scripts/automerge.py:121-137`](https://github.com/NicholasKChoi/code-factory/pull/346/files#diff-a416a44abfa2ffc2251d667b8799c8ad7311f39b1a82c9b9fb6a889e03dd5514R121-R137) - reading a bold word outside `## Merge risk` (in the Summary, for example) would let a high-risk PR qualify under a lower `maxMergeRisk` - check that only the first non-empty line under the heading is read, and that any other form is unreadable - pinned by [`tests/acceptance/test_automerge.py`: test_risk_above_the_maximum_reads_only_the_merge_risk_line, test_unreadable_merge_risk_is_risk_with_a_fixed_detail](https://github.com/NicholasKChoi/code-factory/pull/346/files#diff-f58617e31ee0d69d8390e81a83b7bb1559185292643a082bbe1cdd1cfb8bb633R163-R186)
- [`scripts/automerge.py:140-155`](https://github.com/NicholasKChoi/code-factory/pull/346/files#diff-a416a44abfa2ffc2251d667b8799c8ad7311f39b1a82c9b9fb6a889e03dd5514R140-R155) - treating a failed or unsaved stale-body check as passing would merge a PR whose body no longer matches its head - check that only exit 0 holds, that an unsaved item is `gate`, and that any other exit is `gate` with a one-line detail - pinned by [`tests/acceptance/test_automerge.py`: test_open_items_map_to_stale_body_or_gate_and_none_of_its_lines_reach_stdout, test_any_other_failure_is_gate_with_one_line_of_its_output](https://github.com/NicholasKChoi/code-factory/pull/346/files#diff-f58617e31ee0d69d8390e81a83b7bb1559185292643a082bbe1cdd1cfb8bb633R241-R276)

## Reviewed

- Range: `6e0c43c...3b45cd9`, 9 commits (including one merge of origin/main). Since the last tech-lead review (724780bb), the task's own changes are the `open` archive read (`automerge.py` `archived_rows` and `open_declines`), the `merge.sh` header lines for `open` and exit 2, and the `OpenTest` archive cases.
- Files: `scripts/automerge.py` (+275), `scripts/merge.sh` (+64/-26), `scripts/declines.py` (+15), `commands/manage.md` (+82/-136), `docs/guide.md` (+1/-1), `tests/acceptance/test_automerge.py` (+502). Reviewable change: +437/-163, tests excluded.
- I ran `test_automerge.py` (21 tests OK) and `test_merge.py` (33 tests OK) in the scratch.
- I ran `automerge.py open` read-only against the real engine state. It printed nothing and exited 0. Before the fix it printed 25 stale lines. The logs name 45 declined PRs, and ARCHIVE.md has 154 `integrated` lines.
- The Auto-merge section in manage.md is 5,999 bytes, under the 6,000 bound. `git merge-tree` against the current origin/main (fce3bc6, which only changes ticket-lint) merges cleanly.
- The stack check passed: one member on `origin/main`, and its diff holds only its own task. The stack footer lists only #346: dependency ENG-246 is integrated (#338), and ENG-256 has no PR yet.
- Issue line: none. The ticket's Source names no `GitHub issue #<n>`.

## Risk summary

- "Merging stays gated" holds. `qualify` and `open` only read and print, and no new path calls `gh pr ready` or `gh pr merge` (a test asserts this).
- "Rules agree across agents": the labels other sections cite still resolve (Head pin, Decline line, Failed merge, repeat rule, the checks, `stale-body`, and `stack` conditions, "its conditions").
- Nothing new on irreversibility, concurrency, or security. There is no state format change, so no migration is needed.
- No open question was answered: PROJECT.md lists none.

## Non-blocking notes

- `automerge.py:143`: `stale-body.sh check` runs with no subprocess timeout. Only the manager's Bash timeout bounds a hang. The `gh` read has a 120 s timeout.
- When `gh pr view` fails during the risk read, the PR is declined as class `risk` (a headed final class, so it is not retried until the head moves). The old prose classed this `no-head`, which is retried. The ticket specifies this; it fails safe, but a transient gh outage can park a PR.
- Until ENG-256 lands, the Batch gate step 5, babysit On GREEN, and Open-PR pass prose still describe the old flow. The repeat rule keeps duplicate decline lines out.
- The PR body's attribution line sits above the `cf-stack` marker, so the footer stays the body's last section.
- Report numbering: this report uses the path the manager gave (`tech-lead-5`), which did not exist. `batch-ENG-252-ENG-252-suite-5.md` already holds the number 5 in this id's shared counter.

## Verdict
verdict: OPENED
pr: ENG-252 346 3b45cd9db0b0ed87f48111c37b590cfd27414b4a new

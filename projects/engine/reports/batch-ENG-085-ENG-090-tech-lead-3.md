# Tech-lead: batch ENG-085, ENG-090

Decision: OPENED - two draft PRs, both based on main. No blockers, no untested hotspots.

## PRs (bottom to top; independent)

### ENG-085 - https://github.com/NicholasKChoi/code-factory/pull/138
Base `main`, new, head pushed 3769edc42f44ae7322bfce612b02dd1d3bdb3613, draft.

## Merge risk
**medium** - adds an environment setting (`CODE_FACTORY_FETCH_TIMEOUT`) and a new exit-2 path to the `checkout.sh` interface every agent calls; backward-compatible (unset keeps working) and a revert undoes it; no `criticalPaths` symbol (`read_rows`, `judge_checkout`, `clear_scratch_path`) changes.

## Review focus
- [`scripts/checkout.sh:316-327`](https://github.com/NicholasKChoi/code-factory/pull/138/files#diff-9a1f27ce003993721c6eeb3f2cdbe635c853ad9a92edba83ffc896f949f164fbR316-R327) - a wrong status rule here either skips the HTTPS retry (checkouts silently build on stale origin refs, with only a stderr warning) or retries on non-transport failures; a legitimately slow fetch over 30 s now also ends on stale refs - check the retry fires only for 124/137/128 on an SSH URL and that a success on either attempt returns before the stale-refs fallback - pinned by [`tests/acceptance/test_checkout.py`: test_failed_ssh_attempt_retries_over_https_and_gets_fresh_refs, test_other_failure_statuses_are_not_retried](https://github.com/NicholasKChoi/code-factory/pull/138/files#diff-6173be227183c758ee387210a8651b2b8d9cd819b81c9d257fa048a88316099aR2194-R2239)

### ENG-090 - https://github.com/NicholasKChoi/code-factory/pull/139
Base `main`, new, head pushed d862002af7cc9a5eb7c017b327d306844135c686, draft.

## Merge risk
**low** - prompt and template prose only; a revert fully undoes it, and it touches no script, schema, state format, or `criticalPaths` symbol.

## Review focus
No hotspots: three prose additions that ask the designer and planner for one more list; nothing executes them, and a gap shows up as a missing table in the next design, not as a runtime failure.

## What was reviewed

- ENG-085: `origin/main` (f7824b1)...3769edc, commits 42a0d83, 49710c9, 3769edc. Files: scripts/checkout.sh (+58/-4), tests/acceptance/test_checkout.py (+195), CHANGELOG.md (+6). Hunk functions via the diff: header, new `check_fetch_limit`/`https_form`/`fetch_attempt`, `fetch_origin`, one call each in `cmd_task`, `cmd_fetch`, `cmd_scratch`; none is a criticalPaths symbol.
- ENG-090: `origin/main` (f7824b1)...d862002, commits 84e5f94, d862002. Files: agents/designer.md (+10), agents/planner.md (+2/-1), templates/DESIGN.md (+2/-1), CHANGELOG.md (+3).
- Invariants checked: Merging stays gated (no gh pr/merge path added), Rules agree across agents (designer rule and check, planner list, and template agree), State upgrades (no REPO.md field or state format change; the new env var is not a REPO.md field), Plugin paths portable (no paths added). No violations.
- Hotspot pin: the fetch_origin entry is pinned by the two named tests; acceptance-test report 9 mutation-checked dropping 124, dropping 128, retrying on any status, and removing the insteadOf and credential helper, each failing those tests.
- Issue lines: ENG-085 Source `GitHub issue #44` (only ticket naming it) -> `Fixes #44`. ENG-090 Source `GitHub issue #42` (ENG-084 mentions #42 only in Out of scope; its Source is #40) -> `Fixes #42`.
- Stack check: each branch's diff against main holds only its own commits; no existing PRs before this run; stack footers list only the PR itself (ENG-084, ENG-090's dependency, is integrated as #134).
- Gate reports read: suite-2 PASS on both tips; ENG-085 acceptance-test-9 PASS; ENG-090 review-6 APPROVE.

## Non-blocking notes

- scripts/checkout.sh `cmd_convert` (around line 946) also calls `fetch_origin` but not `check_fetch_limit`, so `convert` ignores `CODE_FACTORY_FETCH_TIMEOUT` and always uses 30 s. Harmless (documented scope is task/scratch/fetch), but inconsistent.
- A git fetch hard-killed by `--kill-after` (SIGKILL) can leave a `*.lock` ref or packed-refs lock in the checkout, which could make the stale-refs fallback fetch or a later fetch fail. SIGTERM normally lets git clean up its lock files, so this needs a fetch that ignores SIGTERM for 5 s. No producer seen in normal runs; noted only.
- `-c credential.helper=!gh auth git-credential` adds to, rather than replaces, any configured credential helpers; with `GIT_TERMINAL_PROMPT=0` this cannot block on a terminal prompt.
- Preview checks on PR 138 come from the ticket's Unverified assumptions (SSH hang/128, insteadOf rewrite, gh credential helper on a private repo, timeout killing ssh children).

# ENG-085 review (8)

- Branch: eng-085-checkout-bound-fetch-https-fallback, tip 5c0431c3a62b51635a67fd101be115d5056b51ed, base origin/main (1d2460b).
- Mode: delta from 666dfe3 (the tip review-6 bounced), plus the Rework 1 checklist and a Bar re-check of every test in the branch's test diff.
- Verdict: **APPROVE**

## Blocking findings

None.

## Rework 1 required fixes

| Fix | Landed | Evidence |
|-----|--------|----------|
| Base-failure record for hang and retry tests | yes | `ENG-085-implementer-7.md` "Base-failure record": base 1d2460b scratch with the branch's test file. Hang test: `subprocess.TimeoutExpired` after 60 s on the task, scratch, and fetch subtests. Retry test: `timeout` row gets `TimeoutExpired` (base fetch hangs on ssh-hang), and the `exit 255` row fails on `assertNotIn(STALE_WARNING, ...)`. That matches the expectation review-6 gave and fails on the bug itself (no bound, no retry). The scratch was removed. |
| Delete `remove_flag()`, the no-op `.replace(...)`, and use or delete `call()` | yes | `git diff 666dfe3..HEAD` deletes `remove_flag` and `call` and changes `write_exec` to `f.write(text)`. The shim strings are non-raw, so no text held a literal `\\n` and the removal is behavior-neutral (TIMEOUT_SHIM `'%%s\\n'` becomes `%s\n` in both versions). No remaining reference to `remove_flag` or `call(`. Deleting `call()` was an allowed option. |
| Rerun lint and acceptance; checkout.sh unchanged | yes | `git diff 666dfe3..HEAD -- scripts CHANGELOG.md` is empty. I ran `commands.lint` (rc 0, shellcheck present). The implementer reports 386 acceptance tests OK (review runs none). |

The delta touches only `tests/acceptance/test_checkout.py`, and only the three items above.

## Acceptance criteria

These are carried from review-6, since the code is unchanged. Only the items affected by the delta are re-judged.

| # | Criterion | Verdict |
|---|-----------|---------|
| 1 | Double hang bounded, stale warning, fails at base | pass. The base failure is now recorded (TimeoutExpired on each subtest). |
| 2 | Timeout and exit-255 retry over HTTPS, fresh refs, URL unchanged | pass. The base failure is recorded for both rows. |
| 3 | Non-SSH URL: no retry, fallback | pass (unchanged) |
| 4 | Both fail: fallback with warn; existing stale-warning tests keep their assertions | pass. The branch test diff is 195 insertions and 0 deletions, so no existing test was edited. |
| 5 | Bad timeout exits 2 for task/scratch/fetch, no fetch, no dirs; remove ignores it | pass (unchanged) |
| 6 | Statuses 1 and 2 not retried | pass (unchanged) |
| 7 | `GIT_TERMINAL_PROMPT=0` set by the script; user `GIT_SSH_COMMAND` reaches the fetch | pass (unchanged) |
| 8 | push.sh and test_push.py unchanged | pass |
| 9 | Header, lint, acceptance, CHANGELOG | pass. I ran lint; acceptance was run by the implementer. |
| 10 | No INVARIANTS.md regressions | pass |

## Invariants touched

- Merging stays gated: holds (no PR step added; unchanged since review-6).
- Rules agree across agents: no `agents/`, `commands/`, `pipelines/`, or `references/` file changed. Holds.

## Test Bar re-check (whole branch test diff)

`FetchBoundTest` (test_checkout.py:2123-2289) was re-read in full. The hang test now chooses task, scratch, or fetch inline (:2178-2183) and still asserts 2 calls, 1 retry, the elapsed window, and the stale warning. No test was weakened or deleted relative to 666dfe3. No new blocking test finding.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

These are carried from review-6 and are still open:
1. `convert` calls `fetch_origin` and always uses the 30 s default, ignoring a valid `CODE_FACTORY_FETCH_TIMEOUT`. A follow-up decision is needed.
2. The default 30 appears twice in `scripts/checkout.sh` (`fetch_limit=30` and `:-30`).
3. `tests/acceptance/fixture.py` `REMOVED_VARS` omits `CODE_FACTORY_FETCH_TIMEOUT` (and `CODE_FACTORY_PUSH_TIMEOUT`).
4. `test_checkout.py:2221` uses `abs(hash(origin))` in checkout names. A fixed per-row label reads better.

## Coverage

- Reviewed: `git diff 666dfe3..HEAD` (test file only), the full `FetchBoundTest`, `git diff origin/main...HEAD --stat`, and the implementer-7 report's base-failure record.
- Ran `commands.lint`.
- Not run: acceptance tests (review runs none). There was no UI inspection: no UI, and `commands.preview` is empty. LSP was not available.
- REPO.md checklist: Every diff and Scripts were applied in review-6. The delta changes no script, REPO.md field, or CHANGELOG.

# ENG-085 review (6)

- Branch: eng-085-checkout-bound-fetch-https-fallback, tip 666dfe383389443af3a827a26e5ac4ada291a8ec, base origin/main (1d2460b). Full review (not delta mode).
- Verdict: **REQUEST CHANGES**

## Blocking findings

1. `ENG-085-implementer-5.md` "Bug-regression" / `tests/acceptance/test_checkout.py:2181` - test - The ticket is a Bug, and the implementer's report has no record of the regression test failing at the base. It says "Not run in a scratch checkout against the base". The `unbound2` mutation (second attempt unbounded) does not stand in for this: it leaves the first attempt bounded and the retry in place, so it does not run the base code. Why it matters: the Bug rule needs evidence that the test fails on the bug itself. The ticket's first criterion also says "at the base it hangs (bounded by the test's own timeout) and fails". Direction: in a scratch checkout, put the base `scripts/checkout.sh` (1d2460b) together with the branch's `tests/acceptance/test_checkout.py`. Run `FetchBoundTest.test_hanging_transport_is_killed_and_retried_then_falls_back_to_stale_refs` and `test_failed_ssh_attempt_retries_over_https_and_gets_fresh_refs`, then record the failure and the assertion or exception for each. Expected result: the hang test raises `subprocess.TimeoutExpired` from `fixture.run` after `TIMEOUT` = 60 s on the `task` subtest. The retry test fails on `assertNotIn(STALE_WARNING, ...)` or on `len(self.fetch_calls()) == 2` (the base makes 1 call). Paste the test output into the report.

2. `tests/acceptance/test_checkout.py:2172`, `:2149`, `:2142` - convention - This is dead and no-op test code:
   - `FetchBoundTest.call()` is defined and never called. Its job, choosing between task, scratch, and fetch, is copied inline into `test_hanging_transport_...` (:2190-2195) and `test_bad_timeout_exits_2_...` (:2284-2289).
   - `remove_flag()` is never called.
   - `write_exec` does `text.replace("\\\\n", "\\n")`, which changes nothing: no shim text holds a doubled backslash. Compare the sibling `tests/acceptance/test_push.py:49-53` `write_exec`, which writes the text as is.

   Why it matters: a PR reviewer flags unused helpers and a no-op transform, and the dead `call()` docstring claims a role nothing uses. Direction: delete `remove_flag` and the `.replace(...)`. Then either make both tests call `call()` (the hang test needs its `fetch` target made before the loop, so pass the target in or keep `new_target` outside), or delete `call()`.

## Spec gaps

None blocking. See note 1 (convert).

## Acceptance criteria

| # | Criterion | Verdict | Evidence |
|---|-----------|---------|----------|
| 1 | Double hang returns with stale warning in [2*limit, 2*(limit+5)+slack) for task/scratch/fetch; fails at base | pass by reading; base failure unverified | `test_hanging_..._stale_refs` (:2181): subTest per kind, limit 2, asserts 2 fetch calls, 1 retry, `elapsed >= 2*limit-0.5`, `< 2*(limit+5)+5` (slack 5 stated in the expression), stale warning. Failure at base not recorded (finding 1). |
| 2 | Timeout and exit-255 rows retry over HTTPS, fresh refs, no warning, origin URL unchanged | pass | `test_failed_ssh_attempt_...` (:2206): rows ssh-hang / ssh-unreachable; asserts fresh `refs/remotes/origin/main`, no stale warning, retry args carry `url.https://example.test/owner/repo.git.insteadOf=git@example.test:owner/repo.git` and the gh credential helper, and both the checkout and the code repo keep `remote.origin.url`. With no retry the refs stay stale and the warning prints, so the test fails. |
| 3 | Non-SSH URL: no retry, fallback with warning | pass | `test_origin_without_https_form_...` (:2226): rows https, `file://`, local path (all exit 128 on the first fetch); asserts 1 fetch call, no retry, warning. A mutation that drops the `https_form` gate fails all three rows, so the `file://` and path rows are live, contrary to the implementer's "not failable" note. |
| 4 | Both fail -> fallback with `checkout.sh: warn:`; existing stale-warning tests keep assertions | pass | `fetch_origin` keeps the base warn and fallback lines; the diff adds only `import time` and the new class to the test file, so no existing test is edited. |
| 5 | Bad timeout (abc, 0, -1) x task/scratch/fetch exits 2, prefix, names variable, no fetch, no checkout or `.tmp-*`; remove ignores it | pass | `check_fetch_limit` runs right after `load_context` in `cmd_task`/`cmd_fetch`/`cmd_scratch`, before any clone or fetch. Tests at :2277 and :2297. |
| 6 | Statuses other than 124/137/128 not retried (rows 1 and 2), fallback ran | pass | `test_other_failure_statuses_are_not_retried` (:2251). The rows use a shim `first-status` flag rather than `fail_git` for exit 1, because `fail_git` replaces the logging shim. The deviation is reasoned and equivalent. |
| 7 | `GIT_TERMINAL_PROMPT=0` set by the script on both attempts; user `GIT_SSH_COMMAND` reaches the fetch | pass | `fetch_attempt` sets it inline. The test pops the variable from the env and asserts it is absent, then checks `PROMPT=0` on both logged calls. `ssh-log` writes `ssh.log`, which the test asserts. |
| 8 | push.sh and test_push.py unchanged | pass | Not in the diff. |
| 9 | Header documents the var, default, retry, exit-2 case; lint and acceptance pass; CHANGELOG entry | pass (acceptance unverified by me) | Header lines 55-62 and 87-89 checked against the code. I ran `commands.lint` and it was clean (shellcheck 0.9.0 present). Acceptance was not run (review runs none); the implementer reports 386 passing. The CHANGELOG entry matches the whole diff. |
| 10 | No INVARIANTS.md regressions | pass | See below. |

## Invariants touched

- Merging stays gated (scripts/**): holds. The change adds no gh pr create, ready, or merge call. The only gh use is `credential.helper=!gh auth git-credential`.
- Rules agree across agents: no file under agents/, commands/, pipelines/, or references/ changed. The docs grep finds no statement about checkout fetching or `CODE_FACTORY_PUSH_TIMEOUT` outside CHANGELOG. Holds.
- State upgrades, No owner answer is lost, Plugin paths stay portable: paths not touched.

## Contract checks

- Spec-checklist: Key surfaces unchanged; nothing out of scope (pull-main.sh, discovery.sh, init-state.sh, migrate-state.sh, and agent prompts are untouched); no invented constant (the 30 s default and the 5 s kill-after come from the ticket); names state intent.
- `https_form` is a byte-for-byte copy of `scripts/push.sh:35-47`, as the ticket allows. The retry condition matches push.sh:58 (124/137/128).
- Bug fix lands at the cause (`fetch_origin`), as Context names.

## Bot reconciliation

`REPO.md` has no `reviewBot` block; skipped.

## Non-blocking notes

1. `scripts/checkout.sh:946`: `convert` also calls `fetch_origin`, so its fetch is now bounded and retried too. Because it never calls `check_fetch_limit`, it always uses the 30 s default and ignores even a valid `CODE_FACTORY_FETCH_TIMEOUT`. This follows the ticket's literal "convert ignore[s] the variable", but the ticket's premise that only task, scratch, and fetch call `fetch_origin` is wrong, and the implementer's Doc claims repeat it ("fetch_origin is the only caller, from those three commands"). The header describes only task, scratch, and fetch, so it is not false. Owner or ticket author to decide in a follow-up whether convert should honor a valid value.
2. `scripts/checkout.sh:283-285`: the default 30 appears twice (`fetch_limit=30` and `:-30`). Harmless, since every fetch path except convert overwrites it, but one source would be cleaner.
3. `tests/acceptance/fixture.py:15` `REMOVED_VARS` does not include `CODE_FACTORY_FETCH_TIMEOUT`. A developer with the variable set in their shell would fail `test_timeout_defaults_to_30_seconds...` (the `{}` row) and, with a bad value, every checkout test. `CODE_FACTORY_PUSH_TIMEOUT` has the same gap.
4. `test_checkout.py:2232` names checkouts `"plain-" + str(abs(hash(origin)))`; an index or a fixed label per row reads better than a per-process hash.

## Coverage

- Reviewed: `scripts/checkout.sh` (diff, plus `fetch_origin` callers at 345, 592, 665, and 946), `tests/acceptance/test_checkout.py` (new `FetchBoundTest`, plus the `CheckoutCase` helpers it uses), `CHANGELOG.md`. Compared against `scripts/push.sh` and `tests/acceptance/test_push.py`, and checked `tests/acceptance/fixture.py` (env, `TIMEOUT`).
- REPO.md Review checklist: Every diff (no REPO.md change; CHANGELOG present), Scripts (usage header vs parsing and exit 2; every git command runs in `$ck`; no new destructive step; `gh` and `timeout` resolve from PATH, and a missing `gh` only fails the retry into the existing fallback).
- Not run: acceptance tests (review runs none). No UI inspection: there is no UI and `commands.preview` is empty. LSP was not available.

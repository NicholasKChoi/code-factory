# ENG-085: Bound checkout.sh's origin fetch and retry it over HTTPS

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: high
- **Risk**: standard
- **Invariants**: Merging stays gated (Paths: scripts/**; the change adds no PR step); Rules agree across agents (Paths: references/**; adjacent only if the docs grep changes a file under `references/`)
- **Unverified assumptions**: a `git fetch` over a dead or blocked SSH transport hangs or exits 128 (the tests fake this with an ssh command that sleeps or exits 255); `git -c url.<https>.insteadOf=<ssh url>` rewrites the fetch URL of remote `origin` for that one command; `git -c credential.helper='!gh auth git-credential'` supplies the token for an HTTPS fetch of a private repo (the tests stub `gh`); GNU `timeout` signals the hung git and its ssh child so the attempt ends near the limit (the push tests rely on the same)
- **LOC estimate**: 50 (`scripts/checkout.sh` `fetch_origin` plus a shared or copied SSH-to-HTTPS URL helper; business logic only)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #44; discovery report discovery/standalone-2026-11-17-4.md (item 4)

## Context

In sandboxed sessions the SSH transport to origin hangs. `scripts/push.sh` already bounds `git push` with `timeout` and retries once over HTTPS, but `scripts/checkout.sh` `fetch_origin` runs `git -C "$ck" fetch -q --prune origin` with no bound and no fallback. `fetch_origin` runs for every `task` and `scratch` call and for `fetch`, so one hung fetch stalls the whole call until the tool timeout. Issue #44 counts 6 hung `push`, `fetch`, or `ls-remote` calls; the push side is fixed. The existing fallback (use the code repo's own `refs/remotes/origin/*`) only runs when the fetch fails, never when it hangs. A stalled agent then read a stale `origin/main`. The cause is the missing bound and HTTPS retry in `fetch_origin`; no existing test or gate exercises a hanging origin, because the fixture origin is a local bare repo.

A checkout's `remote.origin.url` is the code repo's origin URL (`set_clone_config` copies `origin_url` from `load_context`), so the SSH-form check reads the same URL the code repo uses.

## Scope

- `scripts/checkout.sh` `fetch_origin`: run the origin fetch under `timeout --kill-after=5 <limit>` (as `scripts/push.sh` `attempt` does), so each attempt, first and retry alike, ends within limit + 5 seconds. The limit comes from a new env var `CODE_FACTORY_FETCH_TIMEOUT` (whole seconds, default 30). When the attempt times out (124, or 137 after the hard kill) or git exits 128, and origin's URL is scp-style `git@<host>:<owner>/<repo>` or `ssh://git@<host>[:<port>]/<owner>/<repo>`, retry once with an HTTPS URL for that fetch only (`url.<https>.insteadOf=<origin url>` plus `credential.helper=!gh auth git-credential`), without changing origin's configured URL. The retry is bounded the same way. Any other status (1, 2, ...), or a URL with no HTTPS form, goes straight to the existing fallback. When both attempts fail, the existing warn-and-use-last-fetched-refs path runs unchanged. (respec 1)
- Validate `CODE_FACTORY_FETCH_TIMEOUT` (unset means the default) as a whole number of seconds of at least 1, the same rule push.sh applies to `CODE_FACTORY_PUSH_TIMEOUT`. A bad value exits 2 through `die`, so the message carries the `checkout.sh:` prefix, names the variable, and quotes the bad value. Only `task`, `scratch`, and `fetch` (the commands that call `fetch_origin`) check it, and they do so before any fetch or clone, so no checkout or `.tmp-*` dir is created. `remove`, `clean`, and `convert` ignore the variable. (respec 1)
- Run both attempts with `GIT_TERMINAL_PROMPT=0` so a credential prompt cannot wait on a terminal; `timeout` bounds the rest. Do not set `GIT_SSH_COMMAND` or `core.sshCommand`: the user's own ssh command, and the tests' fake ssh, which is injected through `GIT_SSH_COMMAND`, must reach the fetch unchanged. No SSH `BatchMode` option is added. (respec 1)
- Reuse push.sh's SSH-to-HTTPS URL conversion (`https_form`) rather than writing a different one: share it (a sourced helper file) or keep one copy per script and say why in the report. The implementer picks. A sourced file must be found wherever the tests install the plugin scripts: check the fixture (`tests/acceptance/fixture.py`) and any test that copies only named scripts into a scratch plugin root. `push.sh` behavior and its tests stay as they are. (respec 1)
- Header comment of `scripts/checkout.sh`: document the env var, its default, the per-attempt bound, the retry and when it is made, and add the bad-`CODE_FACTORY_FETCH_TIMEOUT` case to the exit-2 entry of the exit-code list (no other exit code changes). `CHANGELOG.md` `## Unreleased`: add the entry. Grep docs (`docs/guide.md`, `README.md`, `references/`) for statements about checkout fetching or `CODE_FACTORY_PUSH_TIMEOUT` and update any the change makes untrue; at the base only `CHANGELOG.md` mentions `CODE_FACTORY_PUSH_TIMEOUT`. (respec 1)
- Tests in `tests/acceptance/test_checkout.py` on `CheckoutCase`, faking the transport as `tests/acceptance/test_push.py` does (git and timeout shims that log their arguments, ssh commands that hang or exit 255, `stub_gh`, a flag that makes the retry hang). Rule for existing tests: a test that fails a git fetch with `fail_git` or wraps git with `git_wrapper` keeps its assertions, since the fetch still reaches git with the same arguments; only an assertion on the exact process the fetch runs under changes for the `timeout` wrapper. Examples found: `OfflineAndFailureTest.test_unreachable_origin_warns_and_uses_code_repo_remote_refs` and `test_origin_fetch_failure_warns_and_uses_the_code_repos_origin_refs` (`fail_git("--prune")`). The implementer lists every test it edits. (respec 1)

**Out of scope:** `git push` (done in push.sh); `scripts/pull-main.sh` (already under `timeout`, no HTTPS retry; file separately if wanted); `scripts/discovery.sh` `due` fetch, `scripts/init-state.sh` `ls-remote` and `clone`, `scripts/migrate-state.sh` fetch; the `git fetch` commands in agent prompts; rewriting origin URLs persistently; SSH `BatchMode`.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] (respec 1) With an SSH origin whose transport hangs and whose HTTPS retry also hangs, `checkout.sh task`, `scratch`, and `fetch` each return, with the stale-refs warning, after at least 2 x `CODE_FACTORY_FETCH_TIMEOUT` (proving both attempts ran) and in under 2 x (`CODE_FACTORY_FETCH_TIMEOUT` + 5) seconds plus a start-up slack the test states. The test uses a short limit, as `test_push.py` `test_hanging_transport_is_killed_and_retried` does; at the base it hangs (bounded by the test's own timeout) and fails.
- [ ] When the SSH attempt times out or exits 128 and the HTTPS retry succeeds, the call succeeds with fresh origin refs and no stale-refs warning; origin's configured URL is unchanged afterward. A test covers both the timeout case and the exit-255 case and fails if the retry is not made.
- [ ] When the origin URL is not SSH-form (a local path, an `https://` URL), no retry is made and the existing fallback to the code repo's `refs/remotes/origin/*` with the warning runs as before. A test fails if an HTTPS retry is attempted for such a URL.
- [ ] (respec 1) When both attempts fail, the call falls back to the code repo's last-fetched origin refs with a `checkout.sh: warn:` line, as today; every existing test in `test_checkout.py` that asserts the stale-refs warning keeps its assertions.
- [ ] (respec 1) A bad `CODE_FACTORY_FETCH_TIMEOUT` (cases: non-numeric, zero, negative) given to `task`, `scratch`, or `fetch` exits 2 with a `checkout.sh:`-prefixed message naming the variable, before any fetch, with no checkout or `.tmp-*` dir created; the test asserts the exit code, the prefix, and that the git shim logged no fetch. The same bad value given to `remove` does not change its result; a test fails if `remove` refuses it.
- [ ] (respec 1) A first fetch that fails with a status other than 124, 137, or 128 is not retried: a table test with rows for exit 1 (via `fail_git`) and one other status (for example 2) fails if an HTTPS retry is logged for either row, and asserts the stale-refs fallback ran.
- [ ] (respec 1) Both fetch attempts run with `GIT_TERMINAL_PROMPT=0` set by the script, not by the test environment; the git shim records the variable per call, and the test fails if either attempt runs without it. A test also shows a user-set `GIT_SSH_COMMAND` reaches the fetch: the fake ssh it names is invoked (its log or exit status is observed), so the test fails if the script replaces the ssh command.
- [ ] `scripts/push.sh` behavior and `tests/acceptance/test_push.py` assertions are unchanged.
- [ ] (respec 1) The `scripts/checkout.sh` header documents `CODE_FACTORY_FETCH_TIMEOUT`, its default, the retry, and the bad-value case under exit 2. `commands.lint` and `commands.acceptance` pass; `CHANGELOG.md` `## Unreleased` states the new bound and env var.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-17

- Underspecified: the bad-timeout exit code and which subcommands check it; how SSH `BatchMode` would be set without overriding the user's or the tests' `GIT_SSH_COMMAND`; the hang criterion had no measurable bound.
- Changed: bad value exits 2 for `task`/`scratch`/`fetch` only; BatchMode dropped in favor of `GIT_TERMINAL_PROMPT=0` plus `timeout`, with criteria on both env behaviors; per-attempt `--kill-after=5` bound and an elapsed-time window for the double-hang test; non-retry statuses and stale-warning tests named as rules and cases.
- No branch work exists yet; nothing to keep or discard.

## Rework 1 - 2026-11-17 (review)

Review ENG-085-review-6 bounced tip 666dfe383389443af3a827a26e5ac4ada291a8ec. The fetch code has no defect; two blocking findings in the tests and the Bug record.

Findings:
1. No base-failure record: this is a Bug ticket, but the implementer report says the regression test was not run against the base. The `unbound2` mutation still bounds the first attempt and still retries, so it does not reproduce the base.
2. Dead test code in `tests/acceptance/test_checkout.py`: `FetchBoundTest.call()` (line 2172) is never called (two tests copy its task/scratch/fetch choice inline, lines 2190 and 2284); `remove_flag()` (line 2149) is never called; `write_exec`'s `.replace("\\\\n", "\\n")` (line 2142) changes nothing.

Required fixes:
- [x] In a scratch checkout of the base (`1d2460b`, `checkout.sh scratch regress-ENG-085`), run the branch's hang test and retry test from `test_checkout.py` against the base `scripts/checkout.sh` and record each failure in the report (expected: the hang test raises `subprocess.TimeoutExpired` after the fixture's 60 s limit; the retry test fails on its stale-warning or fetch-count assertion). Remove the scratch afterwards.
- [x] Delete `remove_flag()` and the no-op `.replace(...)` in `write_exec`; use `FetchBoundTest.call()` in both tests that copy its choice inline, or delete it.
- [x] Rerun `commands.lint` and `commands.acceptance`; behavior of `scripts/checkout.sh` stays unchanged.

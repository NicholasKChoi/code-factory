# ENG-085 implementer report (5)

- Ticket: ENG-085. Branch: eng-085-checkout-bound-fetch-https-fallback. Tip: 666dfe383389443af3a827a26e5ac4ada291a8ec (base main 1d2460b).
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-085-checkout-bound-fetch-https-fallback
- Status: needs_review

## Files touched
- scripts/checkout.sh: `check_fetch_limit`, `https_form` (copy of push.sh's), `fetch_attempt`, `fetch_origin` rewritten; `check_fetch_limit` called in `cmd_task`, `cmd_scratch`, `cmd_fetch` right after `load_context`; header documents env var, default, bound, retry, exit 2.
- tests/acceptance/test_checkout.py: new `FetchBoundTest` (9 tests) plus `import time`.
- CHANGELOG.md: Unreleased entry.

## Design choices
- https_form is a copy, not a sourced file: no fixture or scratch-plugin-root risk, push.sh untouched. Duplication is 14 lines.
- The retry's `insteadOf` value is read from the checkout's own `remote.origin.url` (what git actually fetches), read only after a 124/137/128 failure. It equals the code repo's origin URL by `set_clone_config`.
- An extra stderr line `checkout.sh: warn: fetch from origin failed in <ck> (status N); retrying over HTTPS` is printed before the retry.

## Tests
- Full acceptance: 386 pass. Bot unit: 83 pass (21 skipped, discord.py absent). test_checkout.py alone before adding tests: 159 pass.
- FetchBoundTest invariants: double hang (SSH and retry) returns with stale warning for task/scratch/fetch, 2 attempts, elapsed >= 2*limit-0.5 and < 2*(limit+5)+5; retry lands fresh refs for timeout and exit-255 rows, retry args carry https insteadOf and credential helper, origin URL unchanged in the checkout and code repo; no retry for https/file/local-path origins; no retry for statuses 1 and 2; both attempts have GIT_TERMINAL_PROMPT=0 (test env asserted not to set it); user's GIT_SSH_COMMAND fake ssh is invoked; timeout shim sees `--kill-after=5 30 git` default and `7` override; bad value (abc, 0, -1) x task/scratch/fetch exits 2 with prefix, variable name, quoted value, no fetch logged, no checkout or `.tmp-*`; `remove` ignores a bad value.
- Deviation: the non-retried-status rows use a git shim flag (statuses 1 and 2) instead of `fail_git`, because `fail_git` replaces the logging shim.
- Pre-existing tests edited: none. No assertion changed.

## Doc claims
- checkout.sh header paragraph "The origin fetch that task, scratch, and fetch make runs under `timeout`: ...": true per `fetch_attempt` / `fetch_origin`; `fetch_origin` is the only caller, from those three commands (clone_into_tmp for scratch/new task, reused task, fetch). Retry conditions match `fetch_origin` (124, 137, 128 and `https_form`).
- Exit 2 entry: "a bad CODE_FACTORY_FETCH_TIMEOUT given to task, scratch, or fetch (checked before any fetch or clone)": `check_fetch_limit` calls.
- CHANGELOG entry mirrors the above; reread against the diff.
- Docs grep (docs/guide.md, README.md, references/): no statement about checkout fetching or PUSH_TIMEOUT to update.

## Pinned outputs
none.

## Mutation checks (scripts/checkout.sh unless noted; all undone, final tree clean, committed code unmutated)
- Drop `GIT_TERMINAL_PROMPT=0`: prompts test fails (`PROMPT=unset`).
- Drop `--kill-after=5`: timeout default and override rows both fail. Default `:-30` -> 31: default row fails.
- Drop `rc == 128`: exit-255 row fails. Drop 124 and 137: timeout row fails.
- Retry URL forced wrong: both retry rows (https insteadOf assertion) and the https-origin no-retry row fail.
- Retry condition `true`: status 1 and 2 rows fail (2 != 1 fetch calls).
- Drop `-c credential.helper`: both retry rows fail. Retry persisting origin URL (`remote set-url`): origin-URL assertion fails in both rows.
- Add `GIT_SSH_COMMAND=ssh`: user-ssh test fails.
- Second attempt unbounded (60s): hang test errors for task, scratch, fetch. First-attempt limit 1: lower elapsed bound fails.
- Remove stale warning: hang test fails on warning assertion for all three kinds. Skip second attempt: hang test fails.
- Regex accepting 0, accepting `-1`, accepting `abc` (separately): the matching bad-value rows fail. Remove `check_fetch_limit` from each of cmd_task, cmd_scratch, cmd_fetch: that kind's rows fail. Add it to cmd_remove: remove test fails.
- Not failable: limit+4 on the bound (hang test upper bound 2*(limit+5)+5 is loose by design; the unbounded mutation is what it catches). The non-https rows `file://` and local path are covered by the same assertions as the https row (the https mutation fails only the https row; they are kept as distinct origin forms).

## Bug-regression
At the base, `fetch_origin` has no timeout; the hang test would run until the ssh sleep ends (60s, past the test's own bound). Not run in a scratch checkout against the base; the `unbound2` mutation (second attempt unbounded) reproduces the same failure mode.

## Build, lint
- `bash -n`, `py_compile`, `shellcheck -S warning` on checkout.sh: clean. No codegen/build configured.

## Invariant check
Merging stays gated: no PR step added. Rules agree across agents: no references/ file changed. push.sh and test_push.py untouched.

## Unverified assumptions added
None beyond the ticket's list (fakes: ssh shims that sleep or exit 255, git shim rewriting the `insteadOf` arg to the local origin, `gh` stub never called).

## Out-of-scope findings
None.

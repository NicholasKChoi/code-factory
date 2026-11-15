# ENG-021 implementer report 1

Status: needs_review
Branch: eng-021-push-over-https-fallback, tip d6f65ad262fda3298f452678e3b1b41947a862e4
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-021-push-over-https-fallback

## Files
- scripts/push.sh: new. Push under `timeout --kill-after=5 ${CODE_FACTORY_PUSH_TIMEOUT:-30}`; retry once over HTTPS on 124/137/128 for scp-style and ssh:// origins; other statuses and URL forms return as is.
- tests/acceptance/test_push.py: 9 cases (git and timeout PATH shims, ssh stubs, stub_gh).
- agents/tech-lead.md, agents/babysitter.md, agents/rebase.md, agents/debugger.md, pipelines/debug.md: bare pushes replaced with push.sh calls.
- docs/guide.md: one sentence on push.sh. CHANGELOG.md: Unreleased entry.

## Tests
- test_push: 9/9 pass. Bot unit: 71 OK (18 skipped, discord.py). Full acceptance: 243 OK (1 expected failure, pre-existing). Lint (bash -n, py_compile, shellcheck -S warning): 0.
- Build and codegen: empty in REPO.md.
- Invariants encoded: no retry on exit 1 (non-ff and failed lease, remote ref unchanged); retry pushes to `origin` with the push URL overridden (bare lease lands); port dropped, `.git` not doubled; non-SSH origins pushed once (128 returned); hang bounded to about 2x timeout.
- Pre-existing tests edited: none.

## Deviations
- Timeout also treated as retry trigger on exit 137 (kill-after hard kill), not only 124.
- A non-integer or zero `CODE_FACTORY_PUSH_TIMEOUT`, or a missing dir, exits 2 (input validation).
- The rejection test sets a global `url.<bare>.insteadOf=<ssh>` so the first attempt reaches origin and is rejected with 1 while origin's configured URL is still SSH-form. The script reads `remote.origin.url` raw (not `remote get-url`, which applies insteadOf).

## Doc claims
- push.sh header: "Exit status: the last attempt's." and the retry description; true per `attempt`/`rc2` flow. Exit 2 for argument errors is not in the header's exit line (minor).
- tech-lead.md step 3: "the script retries only a transport failure, over HTTPS, never a rejection" - push.sh: retry gated on rc 124/137/128.
- docs/guide.md: "Every such push goes through `scripts/push.sh`, which bounds it with a timeout and retries once over HTTPS when the SSH transport fails or hangs." Covers tech-lead and debugger pushes in that paragraph; the babysitter, rebase, and debug-pipeline pushes also use it.
- CHANGELOG entry: matches push.sh.

## Mutation checks (all undone; push.sh restored, tree clean)
- `$rc -eq 128` -> 999: test_bare_lease_push_lands_on_https_retry, test_https_conversion_forms failed.
- retry on 1: test_remote_rejection_exits_1_and_is_never_retried (both subtests) failed.
- drop credential.helper: test_unreachable_ssh_retries_over_https_and_lands failed.
- push to `$https_url` instead of origin: test_bare_lease_push_lands_on_https_retry (stale info) and the landing test failed.
- keep port: test_https_conversion_forms failed.
- remove `.git` strip: test_https_conversion_forms failed (doubled `.git`).
- default 60: test_default_timeout_is_30_seconds failed.
- remove timeout wrapper: errored (the timeout shim log is missing, hang test errored); the hang test did not hang.
- test_origin_without_https_form_is_pushed_once and the hang-time bounds were not mutated separately.

## Unverified assumptions added
None beyond the ticket's. Stand-ins: `gh auth git-credential` is never executed (the retry lands through the shim on a local bare repo); SSH failure is a stub exiting 255 or `exec sleep`.

## Out-of-scope findings
- manage.md state-branch pushes stay bare (out of scope per ticket).
- Untracked `/home/choin/git/code-factory/.claude/code-factory/mutate.py` is a scratch file I left in the factory dir; delete it.

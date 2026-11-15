# ENG-021 review 1

Verdict: REQUEST CHANGES
Branch: eng-021-push-over-https-fallback at d6f65ad262fda3298f452678e3b1b41947a862e4, diff `origin/main...HEAD` (not stacked). Full review (not delta mode).

## Blocking findings

1. scripts/push.sh:16 - contract (text) - The header says "Exit status: the last attempt's.", but the script exits 2 before any attempt when `CODE_FACTORY_PUSH_TIMEOUT` is not a whole number of seconds (line 22) or the checkout dir does not exist (line 23). It also exits 1 when no checkout dir is given, from `${1:?...}` at line 19 (checked: `bash scripts/push.sh` prints the usage and exits 1). Callers rely on this header to read the exit status, and 1 is also the status the header gives for a remote rejection. Direction: replace line 16 with this exact text:
   `# Exit status: the last attempt's; 2 when CODE_FACTORY_PUSH_TIMEOUT is not a whole number of seconds or the checkout dir does not exist, 1 when no checkout dir is given.`
   Facts kept: the exit status is the last attempt's whenever an attempt runs.
2. scripts/push.sh (file mode) - convention - The new script is committed as mode 100644. Every sibling in `scripts/` is 100755 (for example `git ls-files -s scripts/lock.sh` shows 100755), and the file has a `#!/usr/bin/env bash` shebang. Today's callers all use `bash .../push.sh`, so it works, but running `scripts/push.sh` directly fails with permission denied, and a maintainer will notice the different mode. Direction: `git update-index --chmod=+x scripts/push.sh` (or `chmod +x`) and commit.

## Spec gaps

None.

## Acceptance criteria

1. Reachable origin pushes once, no retry, branch at SHA: **pass**. `test_reachable_origin_pushes_once_with_no_retry` asserts one push call, no retry in the argv log, and origin's `topic` at the pushed SHA.
2. Exit 128 retried over HTTPS, logged argv shows the HTTPS push URL and the gh credential helper, retry lands: **pass**. `test_unreachable_ssh_retries_over_https_and_lands` asserts the `url.https://example.test/owner/repo.git.pushInsteadOf=<ssh>` and `credential.helper=!gh auth git-credential` args, `origin topic` as the last two args, the landed SHA, and that origin's URL is unchanged. Removing the fallback or dropping the helper fails it (the implementer's mutation record agrees).
3. Conversion forms, port dropped, no doubled `.git`: **pass**. `test_https_conversion_forms` covers six rows: scp and ssh://, each with and without `.git`, and ssh:// with port 2222. I also ran `https_form` over other forms: a trailing `/` is stripped, and paths deeper than owner/repo or with a non-`git` user get no fallback.
4. https://, file://, and local-path origins that fail with 128 are pushed once and return 128: **pass**. `test_origin_without_https_form_is_pushed_once`.
5. Remote rejections exit 1 and are never retried, and the lease case leaves the ref unchanged: **pass**. `test_remote_rejection_exits_1_and_is_never_retried` covers the non-fast-forward and failed-lease subtests. A global `insteadOf` routes the first attempt to the bare origin while the configured URL stays SSH-form, and the test asserts the origin ref is unchanged.
6. Bare `--force-with-lease=<ref>` lands on the HTTPS retry: **pass**. `test_bare_lease_push_lands_on_https_retry` first asserts the new SHA differs from the old one, then that origin moves to the new SHA. Pushing to the URL fails with stale info (implementer mutation).
7. A hung transport is killed and retried, and a hung retry ends within about 2x the timeout: **pass**. `test_hanging_transport_is_killed_and_retried` uses the `exec sleep` SSH stub and the shim hang mode with a 2 s timeout, bounds wall-clock time to [3.5, 7) s, and asserts both failures appear in stderr.
8. Default timeout is 30 s and the header names the variable: **pass**. `test_default_timeout_is_30_seconds` reads the `timeout` shim's argv, and header lines 7-8 name the variable.
9. Every code-branch push in the prompts goes through the script, and no bare `git push` line remains: **pass**. Changed: tech-lead.md:78, babysitter.md:45, rebase.md:40, debugger.md:49, debug.md:30. A grep of `agents/ commands/ pipelines/ docs/guide.md` for `git push` and `push origin` finds nothing else.
10. lint, unit, and acceptance pass: **pass** for lint (my run: exit 0 with shellcheck present) and unit (my run: 71 OK, 18 skipped). Acceptance: **unverified** by me, since review does not run it. The implementer records 243 OK, with 1 expected failure that predates this change, and test_push 9/9.
11. No INVARIANTS.md regressions: **pass** (see below).

Type Bug: the implementer's report has no run at the base. At the base `scripts/push.sh` does not exist, so every case fails there on bash exit 127, not on the assertion that names the bug, and no base run could show more than that. The mutation record stands in for it: removing the 128 trigger, retrying on 1, dropping the helper, and pushing to the URL each fail the named test. I accept this; it is noted, not blocking. The fix lands at the cause the ticket names: the pushes had no timeout and no HTTPS path.

Pre-existing tests edited: none, and `fixture.py` is unchanged.

## Invariants touched

- Rules agree across agents: **holds**. Every push statement now names the script. tech-lead's "Never force-push", "plain push", and "Never retry it with force" still agree, and the added note says the script retries only on a transport failure. One wording note below on rebase.md's description.
- Merging stays gated: **holds**. push.sh runs only `git push`, with no gh PR calls.
- Plugin paths stay portable: **holds**. All five call sites use `${CLAUDE_PLUGIN_ROOT}/scripts/push.sh`.
- State upgrades are never skipped: not touched (no REPO.md, template, or state format change).
- No owner answer is lost: not touched.

spec-checklist: Key surfaces unchanged, nothing out of scope (the state-branch push stays bare; `origin`'s configured URL is not changed, which the test asserts), and no invented constants (30 s is from the ticket). Naming is fine.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- scripts/push.sh:59 - Exit 137 (hit by the `--kill-after` hard kill) also triggers the retry. The ticket names only 124 and 128, but 137 is the same timeout case that the ticket's own `--kill-after` produces, and the header documents it. I accept it as a reasonable reading.
- scripts/push.sh:69-72 - `url.<https>.pushInsteadOf` has no effect when `remote.origin.pushurl` is set (git skips pushInsteadOf for an explicit pushurl), so the retry would go over SSH again. This is a rare setup, but reading `remote.origin.pushurl` first, or passing `-c remote.origin.pushurl=<https>`, would cover it.
- scripts/push.sh:69 - The retry does not set `GIT_TERMINAL_PROMPT=0`. When gh is not authenticated and a TTY exists, git prompts for a username until the timeout. The wait is bounded, but setting it for the retry would fail fast with git's own message.
- tests/acceptance/fixture.py:15 - `REMOVED_VARS` does not include `CODE_FACTORY_PUSH_TIMEOUT`, so `test_default_timeout_is_30_seconds` fails falsely for a developer who has it exported. Add it to the tuple.
- tests/acceptance/test_push.py:126-145 - The conversion test lets each retry make a real HTTPS connection attempt to `example.test` under the default 30 s timeout. That is fast where DNS returns NXDOMAIN, but each row can take 30 s on a network that drops DNS. `write_flag("retry-hangs")` with `CODE_FACTORY_PUSH_TIMEOUT=1`, or `land_on_origin()`, would keep it offline. The same block, `if os.path.exists(self.log): os.remove(self.log)`, is repeated in three loops and could be a `clear_log()` helper.
- agents/rebase.md:3 - The description says "Git and gh only". It now calls `push.sh`, a git wrapper, so the sentence is still close to true. Optionally change it to "Git, gh, and push.sh only".
- agents/tech-lead.md:78,84, agents/debugger.md:49, pipelines/debug.md:30, and docs/guide.md:142 now run past the ~100-column wrap of the surrounding prose. This is cosmetic.

## Coverage

- Reviewed: scripts/push.sh, tests/acceptance/test_push.py (against fixture.py and the exemplar test_lock.py), agents/tech-lead.md, agents/babysitter.md, agents/rebase.md, agents/debugger.md, pipelines/debug.md, docs/guide.md, and CHANGELOG.md.
- Ran: `commands.lint` (exit 0, shellcheck present), `commands.unit` (71 OK, 18 skipped), `bash scripts/push.sh` with no args (exits 1), and an `https_form` table over 11 URL forms.
- Not run: acceptance tests (the review role does not run them). There was no UI inspection: `commands.preview` is empty and the diff has no UI. LSP was not used (shell and prompt files). There is no REVIEW.md. REPO.md Review checklist: Every diff, Engine prompts, and Scripts were applied. The REPO.md and migration items do not apply, and the CHANGELOG entry is present.
- Leftover outside this branch: the implementer reports an untracked `/home/choin/git/code-factory/.claude/code-factory/mutate.py` in the factory dir that should be deleted.

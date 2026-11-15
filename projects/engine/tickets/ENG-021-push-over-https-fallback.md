# ENG-021: Push factory branches through a script that falls back to HTTPS when SSH hangs

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents (agents/tech-lead.md, agents/babysitter.md, agents/rebase.md, agents/debugger.md, pipelines/debug.md all state a push); Merging stays gated (the script only pushes or deletes a branch, never opens, un-drafts, or merges a PR); Plugin paths stay portable (every new call names the script as `${CLAUDE_PLUGIN_ROOT}/scripts/push.sh`)
- **Unverified assumptions**: `gh auth git-credential` supplies a token that `git push` accepts for an `https://<host>/<owner>/<repo>.git` URL; the host serves the same repo over HTTPS at the path its SSH URL names; in the sandbox that hangs, SSH either fails (git exit 128) or blocks until `timeout` kills it, rather than failing in a way git reports as exit 1
- **LOC estimate**: 90 (new scripts/push.sh about 70, prompt edits in four agents and one pipeline about 20)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md line 17 (standalone bug): `git push` over SSH hangs in the sandbox (ls-remote times out); the ENG-005 tech-lead pushed over HTTPS via `gh auth git-credential`; babysitter and rebase agents that push over SSH will likely hang too.

## Context

The code repo's `origin` is an SSH URL, and every agent that publishes or deletes a code branch runs a bare `git push origin ...`: `agents/tech-lead.md` (step 3), `agents/babysitter.md` (Mechanical fix), `agents/rebase.md` (step 4, `--force-with-lease`), `agents/debugger.md` (`debug/<id>`), and `pipelines/debug.md` (CONFIRMED route, `--delete debug/<id>`). In a sandbox where SSH to the host is blocked, these hang instead of failing, and the one run that worked (ENG-005 tech-lead) improvised an HTTPS push with `gh auth git-credential`. Nothing in the repo encodes that, so each agent must rediscover it or stall the manager.

### Cause

Not reproduced in the ticket author's session (SSH to the host works there); the hang depends on the reporter's sandbox. What is established from the code: no agent, pipeline, or script bounds a push with a timeout or has an HTTPS path (`git grep credential` finds nothing in `agents/`, `commands/`, `pipelines/`, `scripts/`), and `checkout.sh` `fetch_origin` already degrades when origin is unreachable but push has no equivalent.

Git separates the failure kinds by exit status, checked locally with git against a bare repo: an SSH transport that exits 255 makes `git push` exit 128; a transport that hangs is killed by `timeout`, which exits 124; a remote rejection (non-fast-forward, failed lease, delete of a missing ref, hook) exits 1. The fallback rule below rests on that split.

Also checked locally: `git push --force-with-lease=<ref>` with no expected value resolves the lease from the remote-tracking ref of the named remote. Pushed to a bare URL instead of `origin`, it is rejected as `stale info`. So the HTTPS retry must still push to the remote named `origin` (overriding its push URL for that one command), not to the URL as a positional argument, or rebase's lease push fails on every retry.

### Why gates missed it

No acceptance case exercises a push, and the fixture's origin is a local bare repo, so a transport failure never occurs in tests.

## Scope

- Add `scripts/push.sh` (usage header and `set -euo pipefail` like `scripts/discovery.sh`). Arguments: the checkout dir to push from, then the `git push` arguments after the remote, passed through unchanged (examples: `<branch>`, `HEAD:<head>`, `--force-with-lease=<child> HEAD:refs/heads/<child>`, `--delete debug/<id>`). It runs `git push origin <args>` in that dir under `timeout`.
  - Timeout: default 30 seconds, overridden by `CODE_FACTORY_PUSH_TIMEOUT` (named in the usage header, like the `CODE_FACTORY_DRIVE_*` variables in `scripts/drive-loop.sh`). The tests set it short. Use `timeout --kill-after` so a transport that ignores TERM is still killed.
  - Retry trigger: retry once over HTTPS only when the first attempt exits 124 (timed out) or git exits 128 (fatal: transport, connection, or SSH auth failure). Any other non-zero status, including exit 1 (remote rejection: non-fast-forward, failed lease, delete of a missing ref, hook decline), is returned as is with git's message, never retried. This keeps tech-lead's non-fast-forward stop and rebase's lease handling intact.
  - URL forms converted, each to `https://<host>/<owner>/<repo>.git`: scp-style `git@<host>:<owner>/<repo>` and `ssh://git@<host>[:<port>]/<owner>/<repo>`, each with or without a trailing `.git`. A port is dropped. Any other origin URL (`https://`, `http://`, `file://`, a local path, an unparseable form) gets no fallback: the script pushes once under the timeout and returns that status.
  - The retry pushes to the remote named `origin`, with its push URL overridden for that one command to the HTTPS form (for example `-c url.<https>.pushInsteadOf=<ssh url>`) and `-c credential.helper='!gh auth git-credential'`, so a bare `--force-with-lease=<ref>` still resolves against `origin/<ref>`. It runs under the same timeout. The script exits with the retry's status; on a failed retry its stderr names both attempts' failures. The script does not change `origin`'s configured URL.
- Replace each bare `git push` of a code branch with `bash ${CLAUDE_PLUGIN_ROOT}/scripts/push.sh <checkout dir> <args>`: `agents/tech-lead.md` step 3 (from the scratch), `agents/babysitter.md` Mechanical fix (from the babysit scratch), `agents/rebase.md` step 4 (from the rebase scratch, lease argument unchanged), `agents/debugger.md` (`debug/<id>` from its task checkout), and `pipelines/debug.md` CONFIRMED route, `git push origin --delete debug/<id>`, which runs from the `debug/<id>` task checkout before `checkout.sh remove`. Keep the surrounding prose ("plain push", "force-push", "Never retry it with force") consistent with the script call.
- Grep `agents/`, `commands/`, `pipelines/`, and `docs/guide.md` for any other statement of a code-branch push and update it. `docs/guide.md` (the paragraph on when tech-lead and the debugger push branches) is checked for a statement that branches are pushed with a bare `git push`; update any that becomes untrue.
- Add `tests/acceptance/test_push.py` on `fixture.py`, following `test_lock.py` (table cases over the script's exit codes). Test seams the cases use:
  - a `GIT_SSH_COMMAND` stub that exits 255 (unreachable) or hangs ignoring its arguments (hang), with origin's URL set to an SSH form. The hang stub replaces itself with the sleep (`exec sleep ...`), so the process `timeout` kills is the one holding the captured output pipe and no child keeps it open past the timeout;
  - (respec 3) a PATH shim `git` in the fixture's `bin` dir that first logs its original argv, then, when the case sets a landing target, replaces the HTTPS URL inside the config key of the `-c url.<https>.pushInsteadOf=<ssh url>` argument (the `url.<...>` subsection) with the local bare origin's path, leaving the value (origin's SSH URL) unchanged so it still matches origin's configured URL, and execs the real git with the rewritten argv. Git applies a push-URL rewrite once, so a separate `insteadOf` cannot redirect the retry's HTTPS URL; the shim is the only seam that lands the retry. The HTTPS URL and credential helper a case asserts are the ones in the logged argv, not the URL git finally pushes to;
  - (respec 3) a shim hang mode, set by the case: when its argv carries `pushInsteadOf` (the retry) and no landing target is set, the shim logs its argv and then execs `sleep` instead of git, so the retry hangs until `timeout` kills it;
  - the fixture's `stub_gh` for the credential helper.
- Add the CHANGELOG.md `## Unreleased` entry (no ticket ids). No REPO.md field or state format changes, so no migration.

**Out of scope:** the manager's state-branch push when `pushState` is true (`commands/manage.md` after each wave, `pipelines/milestone.md`, `commands/upgrade.md`, `commands/init.md`): it runs in the manager's own session and stays a bare push in this ticket; changing `origin`'s configured URL; installing credentials or authenticating `gh`; HTTPS fallback for fetches.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] A push to a reachable origin succeeds through the script on the first attempt, with no retry in the git argv log, and the branch is on origin at the pushed SHA.
- [ ] (respec 2) When an SSH-form origin's transport exits 255 (git exits 128), the script retries once over HTTPS; the shim's logged argv for the retry shows the HTTPS form of origin's URL as the push URL and sets the `gh auth git-credential` credential helper, and with the shim's landing target set the retry lands and the branch is on origin at the pushed SHA. A test fails if the fallback is removed or the helper is dropped.
- [ ] (respec 2) The HTTPS conversion covers scp-style and `ssh://` origins, with and without `.git`, and an `ssh://` origin with a port; each case's retry URL in the logged argv is `https://<host>/<owner>/<repo>.git` with no port. A test fails if the port is kept or `.git` is doubled.
- [ ] (respec 1) An origin that is `https://`, `file://`, or a local path, and fails with exit 128, is pushed once with no retry, and the script returns that status.
- [ ] (respec 1) A remote rejection exits 1 with git's message and is never retried: a non-fast-forward push without force, and a `--force-with-lease` push whose lease fails. A test fails if the script retries on exit 1, and the lease case shows the remote ref is unchanged.
- [ ] (respec 2) A rebase-style push with a bare `--force-with-lease=<ref>` whose lease holds succeeds on the HTTPS retry landed through the shim (the retry still resolves the lease against `origin/<ref>`), and origin's ref moves to the pushed SHA; a test fails if the retry pushes to the URL instead of the `origin` remote.
- [ ] (respec 3) A transport that hangs is killed after `CODE_FACTORY_PUSH_TIMEOUT` seconds, the retry runs, and when the retry also hangs the script exits non-zero within about twice the timeout, measured by the test's own wall clock around the captured run; the test uses the hanging `GIT_SSH_COMMAND` stub for the first attempt and the shim's hang mode with no landing target for the retry, sets a short timeout, and fails if the script waits on the hung transport.
- [ ] (respec 1) The default timeout is 30 seconds when `CODE_FACTORY_PUSH_TIMEOUT` is unset, and the usage header names the variable.
- [ ] (respec 1) Every code-branch push in the agent and pipeline prompts invokes the script, including `--delete debug/<id>` in `pipelines/debug.md`. Doc wording check: in `agents/`, `commands/`, `pipelines/`, and `docs/guide.md`, no line instructs a bare `git push`, except the state-branch pushes named in Out of scope.
- [ ] `commands.lint` and `commands.unit` and `commands.acceptance` pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-15

- Underspecified: the retry trigger (left as "confirm the failure mode"), the SSH-to-HTTPS URL forms (the cited `checkout.sh` `load_origin` derives nothing), the test seams for an unreachable or hanging SSH origin, and whether `pipelines/debug.md`'s `--delete debug/<id>` counts as a code-branch push.
- Changed: retry only on exit 124 or 128, never 1; 30 s default with `CODE_FACTORY_PUSH_TIMEOUT`; scp-style and `ssh://` (port dropped) converted, other forms no fallback; retry keeps the `origin` remote so a bare lease resolves; named seams (`GIT_SSH_COMMAND` stub, PATH shim `git` argv log, `stub_gh`, hanging transport); `pipelines/debug.md` added to Scope and the final grep criterion; the `pushState` question became an Out of scope note.
- No branch work exists yet; nothing to keep or discard.

## Re-spec 2 - 2026-11-15

- Underspecified: the landing seam (a global `insteadOf` onto the bare origin) cannot work, because git applies a push-URL rewrite once and the retry's `pushInsteadOf` already produced the HTTPS URL; a hang stub with a child process could hold the captured pipe past the timeout.
- Changed: the PATH shim `git` logs its original argv, then rewrites the `pushInsteadOf` value to the local bare path before exec; asserted HTTPS URLs are the logged ones; the global `insteadOf` suggestion is removed; the hang stub uses `exec sleep`. Criteria 2, 3, 6, 7 retagged.
- No branch work exists yet; nothing to keep or discard.

## Re-spec 3 - 2026-11-15

- Underspecified: the shim was told to rewrite the `pushInsteadOf` value, but the HTTPS URL is in the config key and the value (origin's SSH URL) must stay to match origin; criterion 7 had no seam to make the HTTPS retry hang.
- Changed: the shim swaps the HTTPS URL in the `url.<https>.pushInsteadOf` key for the bare repo's path and leaves the value unchanged; a shim hang mode execs `sleep` on the retry when no landing target is set, and criterion 7 uses it. Criterion 7 retagged.
- No branch work exists yet; nothing to keep or discard.

## Rework 1 - 2026-11-15 (review)

### Findings
- scripts/push.sh:16: header says exit status is the last attempt's, but it exits 2 on a bad CODE_FACTORY_PUSH_TIMEOUT or missing dir and 1 on no dir given.
- scripts/push.sh is mode 100644; every other script is 100755.

### Required fixes
- [ ] Replace line 16 with: # Exit status: the last attempt's; 2 when CODE_FACTORY_PUSH_TIMEOUT is not a whole number of seconds or the checkout dir does not exist, 1 when no checkout dir is given.
- [ ] git update-index --chmod=+x scripts/push.sh and commit.

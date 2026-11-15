# ENG-021 spec-gate 1

Verdict: NEEDS_SPEC

Base: origin/main (fetched). No Depends-on. Read-only checks only; no scratch checkout made.

## Gaps

1. Scope / Cause - The transport-failure trigger is undecided. The ticket says the "first scope item is to confirm the failure mode (hang vs fast error)", but no Scope bullet does this, and the Scope bullet says only "fails or times out because the transport is unreachable". An implementer has to guess how to tell a transport failure from a rejection, and every criterion depends on that. Proposed fix: decide the rule in the ticket, since git already separates the cases. Retry only when `timeout` exits 124, or git exits 128 (fatal, such as "Could not read from remote repository" or a connection error). A remote rejection exits 1 and is never retried. State the timeout default and an env override (for example `CF_PUSH_TIMEOUT`), because the hang test needs a short value. Drop the "confirm the failure mode" sentence, or make it a real Scope step with a recorded outcome.

2. Scope - "derived from origin's URL, host and repo as in `checkout.sh` `load_origin`" does not match the code. `load_origin` (checkout.sh:126) only runs `git remote get-url origin` and does no host/repo derivation. The implementer must invent the conversion. Proposed fix: list the forms to convert, each to `https://<host>/<owner>/<repo>.git`: `git@host:owner/repo(.git)`, `ssh://git@host[:port]/owner/repo(.git)`. Say what happens with a port: drop it. Say that any other form (https, `file://`, local path, unparseable) gets no fallback.

3. Acceptance criteria 2 and 5 - The tests cannot be built from the ticket. The fixture's origin is a local bare repo (the ticket says so), so there is no way to make an SSH-form origin "unreachable", to observe the HTTPS retry, or to observe the helper. There is no HTTPS server and no `gh`. The ticket does not say how the test fakes these. Proposed fix: name the seams. Options are a `GIT_SSH_COMMAND` stub that hangs or exits 255, a PATH shim `git` or `gh` that logs its argv, or a `url.<https-form>.insteadOf` mapping to a local bare repo so the retry actually lands. Then require the test to assert the retry's URL and `credential.helper` from the log. The ticket must also say whether the script takes a test hook (the env override from gap 1).

4. Acceptance criterion 7 vs Scope - `pipelines/debug.md:30` has `git push origin --delete debug/<id>`, a code-branch push (the delete is of the diagnostic branch the debugger pushed). Scope names four agent files plus a generic grep, and the criterion says "bare `git push origin` for a branch". It is unclear whether the delete counts, and the script's refspec passthrough makes it work. Proposed fix: name `pipelines/debug.md` in Scope and state that `--delete debug/<id>` goes through the script too. The criterion then checks that no `git push` remains in `agents/`, `commands/`, `pipelines/`, or `docs/guide.md` except the state-branch pushes that Out of scope names. Keep the check scoped to doc wording.

## Notes

- Other checks pass. The four named agent lines exist (tech-lead.md:71, babysitter.md:43, rebase.md:40, debugger.md:49). `test_lock.py` and `fixture.py` exist. Risk `standard` is fine: `push.sh` is not in `criticalPaths` and no `strongModelTriggers` item applies. The Invariants field is right. Unverified assumptions are listed, with the happy path covered. On merge `none` is fine.
- The open question about `pushState` is edge behavior and Out of scope already says what to do meanwhile, so it can stay. Optionally reword it as "state push is unchanged here".
- `timeout` kills only git. A hung `ssh` child may linger, so consider `timeout --kill-after` and say so.
- tech-lead.md step 3 and rebase.md say "plain push" and "force-push" in prose; keep those wordings consistent with the script call.
- Check the CHANGELOG entry wording does not name ticket ids (shipped-artifact hygiene).

# ENG-021 spec-gate 3

Verdict: NEEDS_SPEC

Base: origin/main (fetched). No Depends-on. Gate 2's gap is closed in principle (the shim seam). Two smaller gaps remain, both in the test seam. I ran git locally to check them.

## Gaps

1. Scope, test seams (second bullet) - the shim is told to rewrite "the value of the `url.<https>.pushInsteadOf` config argument". That is wrong. In `-c url.<https>.pushInsteadOf=<ssh url>` the HTTPS URL is in the key (the `url.<...>` subsection) and the value is origin's SSH URL, which must stay so it still matches origin's configured URL. I ran it against a bare repo:
   - `-c url.https://example.test/own/repo.git.pushInsteadOf=git@example.test:own/repo.git` pushed to the https URL and failed with "Could not resolve host".
   - `-c url./tmp/gt3/o.git.pushInsteadOf=git@example.test:own/repo.git` pushed to the bare repo and landed.
   An implementer who follows "rewrite the value" breaks the match and the push goes to the SSH URL again. Fix: say the shim replaces the HTTPS URL inside the config key (the subsection) with the bare repo's path and leaves the value unchanged.
2. Acceptance criterion 7 (hung retry) - no seam makes the retry hang. The `GIT_SSH_COMMAND` hang stub only affects SSH transports, and the retry is HTTPS. Unlanded, the retry to a fake host fails fast with exit 128 (checked above), so "the retry also hangs, script exits within about twice the timeout" cannot be tested as written. The implementer would guess. Fix: add a shim mode, set by the case, in which the shim execs `sleep` instead of git when its argv carries `pushInsteadOf` (the retry). State that this case sets no landing target.

## Verified

- The five push lines exist at origin/main: `agents/tech-lead.md:78`, `babysitter.md:45`, `debugger.md:49`, `rebase.md:40`, `pipelines/debug.md:30`. The grep over `agents/ commands/ pipelines/ docs/ scripts/` finds no other bare code-branch push.
- `fixture.py` has `stub_gh`, a `bin` dir first on PATH, and a bare origin; `test_lock.py` exists.
- Risk `standard` is right (`scripts/push.sh` is not in `criticalPaths`). Invariants, On merge `none`, and Unverified assumptions are adequate. There are no open questions. No schema library is needed. LOC is under 400. Criteria are behavioral, and the doc-wording grep is limited to prompts and docs. No migration is needed.
- The `-c ...pushInsteadOf` retry keeps the remote named `origin`, so a bare lease resolves against `origin/<ref>` (consistent with gate 2).

## Notes

- The default `stub_gh` exits 1. The landed-retry cases never reach the credential helper, so this is harmless. The helper assertion rests on the logged argv only, as the ticket says.
- Exit 128 also covers non-transport fatals, such as an invalid refspec. One extra retry is harmless.

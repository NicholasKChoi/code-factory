# ENG-021 spec-gate 2

Verdict: NEEDS_SPEC

Base: origin/main (fetched). No Depends-on. All four gaps from gate 1 are closed in the re-spec (retry rule, URL forms, test seams, `pipelines/debug.md`). One new gap, found by running git locally.

## Gaps

1. Scope, test seams (third bullet) and the HTTPS-retry criteria - the proposed seam does not work. The ticket says a case may map the HTTPS URL onto the local bare origin with an `insteadOf` in the fixture's global gitconfig, while the retry overrides the push URL with `-c url.<https>.pushInsteadOf=<ssh url>`. Git rewrites a push URL once: when a `pushInsteadOf` matches, the result is the https URL and `insteadOf` is not applied to it. I ran this against a bare repo with the global `insteadOf` and the `-c pushInsteadOf` described. The push went to `https://example.test/...`, failed with "Could not resolve host", and exited 128. The retry therefore never lands on the local bare origin. That breaks the criterion that a bare `--force-with-lease=<ref>` succeeds on the retry, the "branch on origin after retry" check, and the check that the lease resolves against `origin/<ref>`. An implementer building these tests would hit the failure and guess a workaround. Proposed fix: name a seam that works. Options:
   - The PATH shim `git` rewrites the `url.<https>.pushInsteadOf` argument to point at the local bare origin before it execs real git, and logs the original argv first. The shim then covers both the argv assertions and the landing.
   - A shim `git` that logs the argv and is only used for the URL and helper assertions, with the landing cases using a test-only override.
   Pick one in the ticket. State that the https URL asserted is the one in the logged argv, not the one git finally pushed to.

## Verified

- Git exit codes, run locally. An ssh stub exiting 255 makes `git push` exit 128. A missing src refspec exits 1. An invalid refspec exits 128. This matches the ticket's retry rule. The invalid-refspec case is a fatal 128 unrelated to transport, so it would retry once and fail again. That is harmless, and the Notes cover it.
- The five push lines named in Scope exist: `tech-lead.md:78`, `babysitter.md:45`, `debugger.md:49`, `rebase.md:40`, `pipelines/debug.md:30`. `docs/guide.md` has no bare `git push` statement, only a `--force` mention on line 244. `test_lock.py` and `fixture.py` exist. `fixture.py` has `stub_gh` and a `bin` dir at the front of PATH.
- Risk `standard` is right: `push.sh` is not in `criticalPaths`. Invariants, On merge `none`, and Unverified assumptions are fine. There are no open questions. No schema-library trigger applies. LOC is under 400.

## Notes

- A hang stub that spawns a child (`sleep`) can keep the captured stdout pipe open after `timeout` kills git. `subprocess.run` with `capture_output` then waits past the push timeout. Suggest the stub use `exec sleep`, so the stub process itself is the one `timeout` kills, or the test redirect the stub's output.
- Exit 128 also covers non-transport fatals such as an invalid refspec. A retry there is harmless. The ticket could say the first attempt's message is kept in the final stderr (it already does for a failed retry).

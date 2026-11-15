# ENG-021 spec-gate 4

Verdict: READY

Base: origin/main (fetched). No Depends-on.

Both gate-3 gaps are closed. The shim now swaps the HTTPS URL inside the `url.<...>.pushInsteadOf` key and leaves the value unchanged. The hung-retry case has a shim hang mode and no landing target.

## Verified

- The five push lines exist at origin/main: `agents/tech-lead.md:78`, `agents/babysitter.md:45`, `agents/debugger.md:49`, `agents/rebase.md:40`, `pipelines/debug.md:30`. A grep of `agents/ commands/ pipelines/ docs/ scripts/ references/` finds no other bare code-branch push.
- `docs/guide.md:141` describes the pushes without saying "bare git push". Scope already has the check-and-update step for it.
- The `pipelines/debug.md` delete runs before `checkout.sh remove`, and the debugger pushes from its task checkout, so the ticket's "run from the checkout" claims hold.
- Option placement is fine: `git push origin --force-with-lease=<child> HEAD:refs/heads/<child>` is valid with options after the remote.
- `fixture.py` has `stub_gh`, a `bin` dir first on PATH, and a bare origin. `test_lock.py` is the named exemplar and is in REPO.md exemplars.
- `commands.lint` covers `scripts/*.sh` with `bash -n` and shellcheck, so the new script is checked.
- Risk `standard` is right. Invariants and On merge `none` are fine. Unverified assumptions cover the happy path (credential helper, same repo over HTTPS) and the failure-mode split. There are no open questions, no schema library is needed, and LOC is under 400. No migration is needed (no REPO.md or state change). No other open ticket removes or replaces these prompts.
- Criteria are behavioral. The doc grep is limited to prompts and docs.

## Notes (non-blocking)

- The "default 30 seconds" criterion has no runtime test. A reviewer confirms it by reading the script and the usage header. That is acceptable.
- For the "https/file/local origin fails with 128" case, pick a setup that fails fast and offline: a nonexistent local path, or an unresolvable `.invalid` host. Avoid a real network call.
- Exit 128 also covers non-transport fatals such as an invalid refspec. One extra retry is harmless.
- With `--kill-after`, a process that needs KILL makes `timeout` exit 137, not 124. The `exec sleep` stubs honor TERM, so tests see 124. Real-world 137 is returned as is with no retry. Consider treating 137 as a timeout too, but this is not blocking.
- The default `stub_gh` exits 1. The landed-retry cases never reach the credential helper, so this is harmless.

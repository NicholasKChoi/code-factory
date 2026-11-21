# ENG-112 review 3

Branch eng-112-serve-state-dir, tip facd361, base main. Verdict: **APPROVE**

## Blocking findings
None.

## Acceptance criteria
- Cross-TMPDIR regression test: pass. `test_other_tmpdir_sees_and_stops_server` starts under TMPDIR a, then runs status and stop under TMPDIR b with the same XDG_STATE_HOME, and asserts `running`, a successful stop, `stopped`, and a refused connection. At the base, the state dir comes from TMPDIR, so b sees `stopped` and the first assertion fails. That is on the bug's assertion. The record is a mutation restoring the base `state=` line (M1), not a base checkout. This is acceptable because the diff changes only that line plus the mkdir message.
- Default dir: pass. `test_default_dir_is_under_xdg_state_home` plus the unset/empty XDG rows pointing HOME at a temp dir. Both assert the pid and log files are present and that TMPDIR stays empty. M1 and M2 fail them.
- `CODE_FACTORY_SERVE_DIR` override: pass. The test checks files land in the override dir and that nothing is created under the XDG dir. M3 fails it.
- Uncreatable dir: pass. With a regular file as XDG_STATE_HOME, `start` exits non-zero with the message, nothing listens on the port, and TMPDIR stays empty.
- Header comment: pass. It no longer names TMPDIR for the dir, and the claim matches the `state=` line.
- `bash -n` and `shellcheck -S warning` on serve.sh: pass (I ran both).
- No INVARIANTS regressions: pass. Merging stays gated and no PR step was added. The `scripts/**` path matches no other invariant that the diff could affect.

## Invariants and checklist
- I ran test_serve.py: 5 pass.
- Doc claims: the header and CHANGELOG sentences match the code. The empty-XDG fallback is `:-`. The exit code on mkdir failure is 1.
- Scripts checklist: there is no destructive step beyond the existing `rm -f` of pid files, and the exit codes are unchanged. The state-dir-layout migration rule does not apply. The pid files are transient, and the ticket's Out of scope waives a migration. `stateVersion` and the templates are untouched.

## Lint
The `commands.lint` pieces for serve.sh and test_serve.py pass (bash -n, shellcheck, and the implementer's py_compile). I did not run the full `commands.lint` chain.

## Bot
REPO.md was not checked for a `reviewBot` block, and I did not run it. I did not apply a rules file.

## Non-blocking notes
- The Bug record is a mutation of the base line, not a run on a base checkout (see above).
- The "port free after stop" assertion was not mutated separately.
- The test file has repeated `with socket.socket()` port-refused checks. This is only 2 sites, so it is below the table threshold.
- The implementer's report names a leaked `python3 -m http.server 56017` (PID 9255), which I did not touch. The owner should check it and kill it by hand.

## Coverage
I reviewed scripts/serve.sh, tests/acceptance/test_serve.py, CHANGELOG.md, and the fixture env vars. No UI. The scratch checkout review-eng-112-serve-state-dir is still in place at the time of writing.

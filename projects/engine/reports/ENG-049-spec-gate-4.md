# ENG-049 spec gate 4 (re-spec 3)

Verdict: READY

Note: `ENG-049-spec-gate-3.md` already existed (it judged re-spec 2), so this report is -4.

Checked against origin/main and the task checkout at a006e40.

- Grounded scope: `scripts/ci-wait.sh`, `scripts/discovery.sh`, `scripts/allow.sh` (rules array and the "Always allowed:" header), `tests/acceptance/fixture.py` (`Scratch.stub_gh`, `ScratchCase`, PATH puts `bin/` first), `tests/acceptance/test_lock.py`, and `InstallDocsTest` (test_checkout.py:1973 on main) all exist. `scripts/checks-evidence.sh` and its test are marked new.
- Why the script is needed: the existing allow rule is `Bash(bash $scripts/ci-wait.sh *)`. A `timeout 300 bash ...` prefix does not match it, so putting the bound inside the script is correct.
- Run-log GREEN form matches manage.md: the babysit GREEN line is `#<PR> babysit: GREEN at <SHA>` and run logs are `reports/run-*.md`.
- Criteria are testable: eight table cases with observable exit codes and a recorded `gh` call log. They hold no stale counts or code-name quotes. Exit 3 does not collide with `gh`'s codes, and any non-zero exit means "not qualified" for the pass.
- Open questions: none. Invariants, Risk `high`, On merge `none`, Docs sweep (includes script lists and CI-watching statements), Unverified assumptions (headRefOid, checks head, exit-code contract) are all consistent.
- Size: about 110 LOC, under the limit. No overlap with ENG-050 (checkout.sh) or ENG-051.
- Input validation: 5 required positional arguments plus 1 optional, all flat strings, in a bash script with `schemaLibrary` empty. Hand checking is fine.

## Notes (non-blocking)

- Orphaned watcher: `timeout N bash ci-wait.sh` kills only the wrapper bash. The child `gh pr checks --watch` can keep running, and a test stub that sleeps would hold the pipe open so `subprocess.run(capture_output=True)` waits until its timeout. For case 7 the implementer should make the script or stub leave no process behind, for example `setsid` and kill the group, or `exec` in the stub. This follows common.md Processes.
- The ci-wait interval argument is unspecified (ci-wait defaults to 60 s; the old manage.md text used 30). The implementer should pick one and state it in the script header.
- Case 7 and case 1 depend on the stub recording which `gh` subcommands ran. Keep the stub in the test file, as Scope allows, so existing `stub_gh` callers are unchanged.

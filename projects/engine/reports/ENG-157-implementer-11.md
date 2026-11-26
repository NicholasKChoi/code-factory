# ENG-157 implementer 11 (rework 1)

- Ticket ENG-157, branch eng-157-drive-pass-sandbox-network-allowlist, tip cdc1fa8d58637356c6684d1d270cfe79facb57d1 (unchanged, no new commit), checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-157-drive-pass-sandbox-network-allowlist
- Status: needs_review
- Files touched: none. The Rework 1 fix is a mutation record only (test-only, no script change); no assertion needed deletion or rewriting.

## Mutation checks

All breaks ran in the `mutate-ENG-157` scratch (`checkout.sh scratch`, no provisioning needed: stdlib python only). Run: `python3 tests/acceptance/test_allow.py`. Baseline in scratch: 4 tests OK. After each break, `git checkout -- scripts/allow.sh` and `git diff --exit-code` passed (reset confirmed).

`tests/acceptance/test_allow.py` line numbers below are the current file (the review's 73/98 are now 76/102).

| Item | Break in scripts/allow.sh | Failing assertion |
|------|---------------------------|-------------------|
| checkout.sh row of the flag loop | `if $with_network; then rules=(); fi` before the `--with-run` block | `test_without_the_flag_no_sandbox_key_and_flags_combine`: `'/scripts/checkout.sh ' not found in 'Bash(...run.sh *) ...'` (loop assertIn) |
| pr.sh row | `if $with_prs; then` replaced by `if false; then` | same test: `'/scripts/pr.sh ' not found in ...` |
| merge.sh row | `if $with_merge && ! $with_network; then` | same test: `'/scripts/merge.sh ' not found in ...` |
| flagless run `returncode == 0` (line 102) | dropped the `ALLOW_DOMAINS=$domains` prefix before `python3 -` | `test_allow.py` line 102: `AssertionError: 1 != 0 : ... KeyError: 'ALLOW_DOMAINS'` (the flagless run is the first run in that test, so it fails on its own assertion) |
| rerun `returncode == 0` (line 76) | after the last print: `if domains and not new_domains: sys.exit(1)` | `test_merge_keeps_existing_entries_and_a_rerun_adds_nothing` line 76: `AssertionError: 1 != 0`; only that test failed (the first run adds domains, so line 63 passes) |

Rejected-alternative breaks for the earlier assertions are in ENG-157-implementer-9.md and unchanged.

Tree record of the task checkout (`tree-record.sh`) before the scratch and after removing it: both `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, empty status listing; they match. Scratch removed.

## Other
- Codegen/build/lint/unit: not rerun, no file changed since the last pass.
- Doc claims, pinned outputs, unverified assumptions added, out-of-scope findings: none new (pre-existing allow.sh traceback on wrong-typed top level, `permissions`, `permissions.allow` noted in review 10 remains out of scope).
- Required-fixes box in the ticket not ticked by me (ticket file is the manager's to update); all five items are satisfied above.

# ENG-157 review 10

- Branch: eng-157-drive-pass-sandbox-network-allowlist, tip cdc1fa8d58637356c6684d1d270cfe79facb57d1
- Base: origin/main (full review, not delta)
- Verdict: **REQUEST CHANGES**

## Blocking findings

1. `tests/acceptance/test_allow.py:73, 98, 110-111` - test - These assertions in tests the implementer
   wrote have no failing break in any implementer report (ENG-157-implementer-9.md Mutation checks;
   the Bug regression record covers only assertions that fail at the base, where `--with-network` is
   an unknown flag):
   - The `checkout.sh`, `pr.sh` and `merge.sh` rows of the `for script in (...)` loop in
     `test_without_the_flag_no_sandbox_key_and_flags_combine`. Only the `run.sh` row has a break
     (A8c). A8c cannot simply be reused for `pr.sh` and `merge.sh`: those flags come after
     `--with-network` in the test's argv, so "network clears the flag" does not fail them.
   - `assertEqual(done.returncode, 0, ...)` for the flagless `--with-prs` run (line 98). This passes at
     the base, and no break is recorded.
   - `assertEqual(second.returncode, 0, ...)` for the rerun (line 73). No break is recorded.

   Why it matters: an item with no recorded failing break may be a check that cannot fail.

   Direction: run and record one break per item, each failing on that item's own assertion, or delete
   the assertion. Breaks that work:
   - `checkout.sh` row: in `scripts/allow.sh`, set `rules=()` when `$with_network`, before the
     `--with-run` block. Then `checkout.sh` disappears and the later groups stay.
   - `pr.sh` row: drop the `if $with_prs` block (allow.sh:83-85).
   - `merge.sh` row: make allow.sh:86 `if $with_merge && ! $with_network`.
   - Line 98: drop the `ALLOW_DOMAINS=$domains` prefix (allow.sh:103). `os.environ["ALLOW_DOMAINS"]`
     then raises KeyError and the run exits 1.
   - Line 73: add `if domains and not new_domains: sys.exit(1)` after the last print. The rerun then
     exits 1 even though its stdout is unchanged.

No other blocking findings.

## Spec gaps

None.

## Acceptance criteria

1. Pass: 8 hosts written, test compares literally, fails at base. `network_hosts` (allow.sh:87-96) is
   the one constant. `test_with_network_writes_exactly_the_host_set` compares the written list to
   `HOSTS` in the repo row and the `--user` row (HOME is overridden, so the file is fresh). The
   implementer's base run fails with "unknown flag", exit 2.
2. Pass: merge keeps every entry, no duplicate, rerun counts 0, rule line keeps its form. The merge
   test seeds `github.com`, other `sandbox` and `sandbox.network` keys, a top-level key and a rule.
   Replacing the array instead of merging fails the `domains(data)` equality (A4). The rerun's exact
   stdout is the two count lines, and the file is byte-identical afterwards.
3. Pass: wrong types exit non-zero and leave the file and no `.tmp`. The type check (allow.sh:110-119)
   runs before the `permissions` merge and before the tmp write. It covers 6 rows: null and string at
   each of the 3 levels. Byte equality on a file holding `permissions.allow: []` catches an added
   rule.
4. Pass: without the flag there is no `sandbox` key and no domain line; the python3 stub test is
   unchanged; flags combine. The argv is still `settings rules...` and the domains travel in an env
   var. `test_task_clones_migration.py:783` is unchanged. The combine assertions are sound, but see
   finding 1 for their mutation record.
5. Pass: a refused pass stops after one pass with exit 1, the stop line names
   `allow.sh --with-network`, and `rerun` is touched. In drive-loop.sh:491-496 the refused check
   sits after the usage-limit wait and before the retry decision. Row "refused tunnel in the result
   text stops after one pass" asserts `(1, 1)` and fails at the base with `(0, 2)`.
6. Pass: the string outside the result event is retried. `summarize` reads `r`, which is the last
   `result` event only (drive-loop.sh:253, 268-269). Rows cover a non-JSON line, a tool result,
   assistant text, an earlier result event, a line after the result event, and no result event. D2
   (whole-stream grep) fails all six.
7. Pass: the pre-existing failure cases keep their path. No pre-existing test case was edited. The
   STUB `result_text` default stays `headline %d`.
8. Pass: docs. init.md Permissions, guide.md:371-378 and manage.md:1227-1230 state the flag, the
   hosts, the egress cost and the proxy-refused stop. upgrade.md and manage.md Denied call are
   unchanged, as the ticket rules.
9. Pass: CHANGELOG. The entry matches the whole diff: the 8 hosts, the separate domain line,
   exit 1 with nothing written on a wrong type, opt-in, and the drive-loop stop.
10. Pass: `bash -n` and `shellcheck -S warning`. `commands.lint` exits 0 in the review scratch.
11. Pass: no INVARIANTS.md regressions (see below).

Bug record: the regression row fails at the base on the session-count tuple, the assertion that
names the bug, and D1 reproduces the base behaviour. The fix lands at the cause the Context names:
nothing wrote the allowlist (allow.sh), and the misleading retry (drive-loop.sh).

## Invariants

- Rules agree across agents: holds. I grepped agents/, commands/, pipelines/, references/ and docs/
  for the retry rule, `allowedDomains` and the printed allow.sh commands. Only manage.md:1227 states
  the failed-pass rule, and it is updated. The upgrade.md:45 flag list is unchanged, by the ticket's
  rule. `control.py:262` reads any `stopped` line generically, so the new stop line's form needs no
  reader change.
- Merging stays gated: holds. No gh calls are added.
- Plugin paths stay portable: holds. init.md uses `${CLAUDE_PLUGIN_ROOT}` only.
- State upgrades: not touched. There is no REPO.md or state format change.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this step was skipped.

## Non-blocking notes

- `test_allow.py` asserts `returncode == 0` with stderr as the message, where the sibling
  `test_checkout.py:2077` (InstallDocsTest) uses `check=True`. Either works; the explicit form gives a
  clearer failure.
- drive-loop.sh:491: the refused check runs before the `noplugin` check. A noplugin pass carries no
  model result, so the order makes no practical difference.
- Pre-existing, out of scope (also in the implementer's report): allow.sh crashes with a traceback
  when the top level, `permissions`, or `permissions.allow` has the wrong type.

## Coverage

- Reviewed in full: scripts/allow.sh, scripts/drive-loop.sh (summarize, the pass loop, the discovery
  read of summarize, which ignores the third line safely), tests/acceptance/test_allow.py,
  tests/acceptance/test_drive_loop.py, commands/init.md, commands/manage.md, docs/guide.md and
  CHANGELOG.md.
- Compared against: test_checkout.py InstallDocsTest, test_task_clones_migration.py:783,
  test_lock.py (exemplar), and the existing test_drive_loop.py tables.
- REPO.md Review checklist: I applied Every diff and Scripts. Engine prompts applies to the
  commands/ edits: the new steps are owner-facing init text plus a manage.md statement, with no new
  agent step.
- No REVIEW.md exists.
- UI inspection did not run: `commands.preview` is empty and there is no browser UI.
- Per the rules, I ran no acceptance tests.

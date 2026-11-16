# ENG-051 implementer report 2

- Ticket: ENG-051 (Chore, risk high). Re-spec 7 pass on the existing branch.
- Branch: eng-051-auto-upgrade-state-in-manager-pass, rebased onto origin/main ba7f9db (#105, #106 touched commands/manage.md; the rebase was clean).
- Tip: 7056786
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-051-auto-upgrade-state-in-manager-pass
- Own-commit check: skipped, because the checkout had no `origin/eng-051-...` ref. `checkout.sh task` printed `reused ... be09722` and exited 0. After that I ran `git fetch` and `git rebase origin/main` by hand, which rewrote the two earlier commits to 51148d9 and c8f933e.

## Files touched in this pass
- scripts/upgrade-plan.sh (new): the plan script. It runs state-version.sh, checks the repo guard through code-repo.sh and `lock.sh status`, and applies the `unattended: no` five-line rule. Exit codes are 0, 2, and 4.
- tests/acceptance/test_upgrade_plan.py (new): 8 cases plus 2 allow-rule cases.
- scripts/allow.sh: two base rules (state-version.sh, upgrade-plan.sh) and the header's "Always allowed" list.
- commands/manage.md: Load state Auto-upgrade steps 2 to 5 now call the script and re-run state-version.sh. The Fallback lists what each kind of stop names. The Handoffs list now points at the Fallback.
- commands/upgrade.md: "Writing a migration" now says upgrade-plan.sh applies the header rule.
- CHANGELOG.md: the entry now names the script and the allow rules.
- These stand from earlier commits: README.md, docs/guide.md, templates/REPO.md, migrations/007-upgrade-auto.md, tests/acceptance/test_upgrade_auto_migration.py.

## Tests
- `commands.lint`: OK. bash -n, py_compile and shellcheck -S warning are clean, upgrade-plan.sh included.
- `commands.unit`: 71 tests OK (18 skipped, no discord.py).
- `commands.acceptance`: 306 tests OK.
- What the cases in test_upgrade_plan.py check (each runs a copy of the script beside its own `migrations/` dir, with the state at stateVersion 0):
  - Stop rule: the first migration (no header) is listed, the second (`unattended: no`) prints as `stop`, and the third is not listed.
  - Five-line rule: an `unattended: no` on line 6 is runnable.
  - Output: only migration lines, no `current/target` line. The script exits 0 while state-version.sh exits 1.
  - Nothing pending: no output and exit 0.
  - Guard trips: a live same-repo lock of another project gives exit 4 and `held <project> mode milestone M1 phase building`, with no migration listed.
  - Guard ignores: this project's own lock, a lock on another repo, and a lapsed same-repo lock give exit 0 with the list. The test first asserts which locks are live.
  - Errors: one argument, three arguments, or no REPO.md each exit 2 with stderr and no migration listed. A failing `lock.sh status` (stubbed in the copy) exits 2 with no migration listed.
  - Allow: plain allow.sh adds both rules, and the header's Always-allowed list names both scripts.
- I edited no pre-existing test.

## Mutation checks
Each break was applied by a scratch script, the named test was run, and the file was restored. All of them failed on the behavior assertion:
- `upgrade-plan.sh` drop `break` after the stop line: stop-rule test, list assertion (the third migration was listed).
- `grep -q 'unattended: no'` changed to `grep -qv 'unattended: yes'` (missing header read as unsafe): stop-rule test, list assertion.
- `head -5` changed to `cat`: five-line test, list assertion.
- Drop the `current` line filter: output test, list assertion.
- Drop `1) ;;` (state-version exit 1 treated as an error): output test, `2 != 0` returncode assertion.
- `0) exit 0` changed to print `pending`: nothing-pending test, the tuple assertion.
- `sys.exit(4 if held else 0)` changed to `sys.exit(0)`: guard-trips test, `0 != 4`.
- Drop the `repo ==` condition: guard-ignores test, `4 != 0` (the other-repo holder was printed).
- Drop the `project !=` condition: guard-ignores test, `4 != 0` (its own lock was printed).
- `$# -ne 2` changed to `$# -lt 2`: errors test, the three-arguments subtest.
- Drop the `*)` error arm: errors test, the no-REPO.md subtest.
- `lock.sh status || true`: failed-lock-status test, `0 != 2`.
- allow.sh drop the upgrade-plan rule: allow test, assertIn on the rule.
- allow.sh header without the names: header test, assertIn `upgrade-plan`.
- The 007 case from the earlier pass fails at the base: no 007 file exists there, so setUp's `assertEqual(len(found), 1)` fails.

## Doc claims (this pass)
- upgrade-plan.sh header: "Pending migrations, their order, and their kinds come from state-version.sh". The script echoes state-version.sh's lines unchanged.
- Header: "The `current`/`target` line is not printed". Source: the `[[ $line == "current "* ]] && continue` filter.
- Header: "Exit 0: the plan (nothing printed when nothing is pending; the guard is then not checked)". Source: `0) exit 0 ;;` runs before the guard.
- Header: Exit 2 for a usage error, no REPO.md, or a failed state-version.sh, code-repo.sh, or lock.sh status. Source: the usage check, the `*)` arm, and the two `if !` guards. A malformed status line also exits 2 (python `sys.exit(2)`).
- Header: the `held <project> mode <mode> phase <phase>` format. Source: the python print.
- manage.md step 2: "act only on its exit code and lines". Step 3: "Run exactly the listed `<file>` lines ... Do not run a `stop` line's file or anything after it". These match the script output.
- manage.md step 4: the commit names the version state-version.sh reports as `current` (or REPO.md stateVersion) after the run.
- manage.md step 5: "A denied re-run counts as a `required` migration left." This is a fail-closed choice of mine. Ticket Scope 1 says a denial falls back, but does not say which kind a denied re-run counts as. Review should confirm it.
- manage.md Fallback bullets: a denied `.sh` migration names the file and `/code-factory:upgrade` from a normal shell; a denied script call names plain allow.sh. Source: ticket Scope 1 and Scope 9, Re-spec 7.
- allow.sh header: "the auto-upgrade's read-only state-version and upgrade-plan". Both scripts write nothing. upgrade-plan.sh calls only state-version.sh, code-repo.sh, `lock.sh status`, and head/grep.
- upgrade.md: "(`${CLAUDE_PLUGIN_ROOT}/scripts/upgrade-plan.sh` applies this rule)". Source: the head -5/grep loop.
- CHANGELOG lines describe the above.

## Codegen / build
Neither command is set in REPO.md.

## Invariant check
- State upgrades are never skipped: migration 007 and template stateVersion 7 stand.
- Rules agree across agents: manage.md does not restate the guard comparison or the five-line rule; it points at the script header. upgrade.md "Writing a migration" states the header rule and names the script. upgrade.md step 1's live-lock refusal is unchanged. init.md Permissions ("base, always: the read-only and bookkeeping scripts") stays true.
- Plugin paths stay portable: new manage.md and upgrade.md text uses `${CLAUDE_PLUGIN_ROOT}/...`.
- Merging stays gated: upgrade-plan.sh makes no gh call, and the new allow rules are scripts only.
- Lessons (fail closed): a failing `lock.sh status`, code-repo.sh, or state-version.sh exits 2, never a clear guard.

## Unverified assumptions added
None.

## Out-of-scope findings
- The first `state-version.sh` call in Load state, before any lock, can also be denied in a drive pass on a repo that has not re-run allow.sh. Today's text gives no rule for that denial; the ticket does not cover it.

## Status
needs_review

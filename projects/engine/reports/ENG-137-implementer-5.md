# ENG-137 implementer report 5

Ticket ENG-137, branch eng-137-drive-pass-babysit-ci-wait-foreground, tip 1cb56a95521333dd7346a9caa00f1ef53ba6b819 (base main b39335838741864378344cbf670d7d52f82f0569).
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-137-drive-pass-babysit-ci-wait-foreground

## Files
- commands/manage.md: Mode `babysit` wait rewritten (one rule for every start; background `ci-wait.sh` outside a drive pass, foreground `checks-evidence.sh` in one); Mode `drive` intro, Batch gate (both babysit starts) point to it; Auto-merge conditions and Head pin fixed for the drive pass (spec-gate note).
- CHANGELOG.md: one Unreleased entry.

## Prose-only Bug evidence (base b393358)
Base, commands/manage.md Mode babysit: "No model runs while CI is in flight. Wait with a background shell command, which notifies you when it exits:" with `ci-wait.sh ... # run_in_background`; restart: "then start `ci-wait.sh` again." Mode drive: "start babysitting (below) ... without blocking on it."
Changed: "In a drive pass (`CODE_FACTORY_DRIVE_PASS=1`), ... the wait is never a background command. Run it in the foreground, ... at the script's default bound (300 s, no bound argument) with the Bash tool timeout above it (6 minutes), and do not end the pass's turn while it runs" with the `checks-evidence.sh` call; "Exit 124 ... ends babysitting of that PR for this pass, on the first wait or any restart: record no GREEN and launch no babysitter"; "Anything else (in a drive pass, any exit but 0 and 124): launch one `code-factory:babysitter`"; restart: "then start the wait again (the same call as above)". The intro sentence says every start (first, each restart after a verdict, the update-push restart) is the same call. Outside a drive pass the background `ci-wait.sh` block and interval sentence are unchanged.

## Doc claims
- "The script polls every 30 s, so the interval above does not apply": scripts/checks-evidence.sh header ("ci-wait.sh polls every 30 seconds").
- "Exit 124 (still pending at the bound)": checks-evidence.sh header Exit 124.
- Auto-merge condition note "which judges the current head": checks-evidence.sh header ("The current head is the PR's headRefOid").

## Tests / mutation
No tests (prose only, none pin manage.md text). Lint stages (bash -n, py_compile, shellcheck -S warning) pass; `commands.unit` 114 tests OK (37 skipped, discord.py absent). No mutation checks, no scratch, no regress scratch (prose-only). Codegen/build not set.

## Invariants
Rules agree: other statements of the wait (Mode drive, Batch gate, Auto-merge condition and Head pin) updated; the open-PR pass "Skip in-flight babysitting", agents/babysitter.md, pipelines/standalone.md read and need no change. Merging gated: no new merge/PR/un-draft step; GREEN still merges only via Auto-merge. Plugin paths use `${CLAUDE_PLUGIN_ROOT}`.

## Unverified assumptions added
None.

## Out-of-scope findings
None.

Status: needs_review

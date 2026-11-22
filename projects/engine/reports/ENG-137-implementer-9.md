# ENG-137 implementer 9 (rework after Re-spec 2)

Ticket ENG-137, branch eng-137-drive-pass-babysit-ci-wait-foreground, tip 5b3b75b8b28758a0942ac4fc0262502655854de4 (on 1cb56a9; base main), checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-137-drive-pass-babysit-ci-wait-foreground. Status: needs_review. Not pushed.

## Files
- commands/manage.md: Mode drive intro keyed on `CODE_FACTORY_DRIVE_PASS=1`; open-PR pass step 2 aligned to that key (spec-gate note); Auto-merge checks bullet names all sources; permission paragraph names babysit's end-of-babysitting action; Mode babysit 124 sentence states the maxMergeRisk/requireChecks condition, plus a denial paragraph.
- commands/upgrade.md: Permissions check looks up `checks-evidence.sh` when maxMergeRisk is set or `babysit` is true (merge.sh and merge-message.sh stay maxMergeRisk-only; all three skipped when both are off); cost sentence names babysit's drive-pass CI wait.
- CHANGELOG.md: the one Unreleased entry updated (124 condition, denial, upgrade lookup).

## Tests
Prose-only. No tests added or edited; no mutation checks apply (no unit under test; no scratch made). `commands.lint`: exit 0 (shellcheck skipped if absent). `commands.unit`: 114 run, OK (37 skipped, discord.py absent). Build and codegen not set.

## Prose-only Bug record
Base (main, `git show main:commands/manage.md`): "Wait with a background shell command, which notifies you when it exits" with `ci-wait.sh ... # run_in_background`; restart "then start `ci-wait.sh` again"; Mode drive "without blocking on it". Base upgrade.md: "with `maxMergeRisk` empty those three lookups are skipped".
Changed: "In a drive pass (`CODE_FACTORY_DRIVE_PASS=1`) ... the wait is never a background command. Run it in the foreground ... at the script's default bound (300 s, no bound argument) with the Bash tool timeout above it (6 minutes)"; restart "then start the wait again (the same call as above)"; Mode drive intro "except in a pass run with `CODE_FACTORY_DRIVE_PASS=1` (each `drive-loop.sh` pass) ... a `drive once` typed in an interactive session, do not set it and wait in the background"; step 2 "A pass run with `CODE_FACTORY_DRIVE_PASS=1` (each `drive-loop.sh` pass) is a new session, so it skips none."; denial: "end babysitting for this pass: record no GREEN, launch no babysitter, and make no further `checks-evidence.sh` call for that PR or any PR above it in the stack."; upgrade: "when `maxMergeRisk` is empty but `babysit` is true, look up `checks-evidence.sh` alone".

## Doc claims
All verified against scripts/checks-evidence.sh (exit 0/124/other, default 300 s bound, polls 30 s) and allow.sh (grants the rule without a flag); the Auto-merge permission paragraph and open-PR step 3 give the "step 3 decides it alone" and `requireChecks`-false facts. Interactive path unchanged.

## Greps
Searched commands/, pipelines/, agents/, references/, docs/ for ci-wait, checks-evidence, run_in_background, babysit, CODE_FACTORY_DRIVE_PASS: no remaining contradiction (init.md, guide.md, babysitter.md read; unchanged).

## Invariants
Rules agree across agents: upheld (every drive-pass statement keyed on the variable; denial stated in both places). Merging stays gated: no PR open/un-draft/merge step added. Plugin paths stay `${CLAUDE_PLUGIN_ROOT}`. No new unverified assumptions. Own-commit check: no origin/<branch> ref existed, so skipped.

## Out-of-scope findings
none

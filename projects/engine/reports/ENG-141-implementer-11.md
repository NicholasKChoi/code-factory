# ENG-141 implementer-11 (Re-spec 3 pass)

Branch eng-141-merge-denial-handoff, tip eb0613be9149e4815aaabc504df474ee886e5582, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-141-merge-denial-handoff. Base origin/main ecfbf536c0b0ae0e3010f4746d7227a86db9807f.

## Files touched (commit eb0613b, on top of a833c8a)
- references/common.md: Shell commands gains a sentence under the "One plain command per call" bullet.
- commands/manage.md: Denied call rule: unreadable/missing settings file counts as no rule; flag list adds `--with-run`; present-rule handoff asks to report or run by hand (headless).
- CHANGELOG.md: Unreleased entry names the common.md pointer, the unreadable-file case, the report-or-run-by-hand wording, and `--with-run`.

## Base vs new prose (base SHA ecfbf53)
common.md Shell commands, base:
"- One plain command per call, or a short `&&` chain. No `{ ...; }` groups, subshells, `for`/`while` loops, or multi-line scripts. Put logic that needs them in a script file and run that file."
New (appended to that bullet): "A call of an allow-listed script (one `scripts/allow.sh` writes a rule for) is that one command alone in its own Bash call: no chaining, prefix, wrapping, or command substitution, or the allow rule does not match. `commands/manage.md` "Plugin script calls" lists the banned and allowed forms."
Scenario: commit a fix then push with push.sh. Base allows `git commit && bash push.sh`; new prose makes push.sh its own call.

manage.md Auto-merge paragraph, base (ecfbf53, lines 1507-1511):
"When the permission check denies `merge.sh` or `checks-evidence.sh`, stop merging ..., log an `issue:`, and put under Needs you ... the command that allows them (plain `allow.sh` grants the `checks-evidence.sh` rule; `--with-merge` adds `merge.sh`), to run in a normal shell: `bash ${CLAUDE_PLUGIN_ROOT}/scripts/allow.sh --with-merge [--user] <code repo>`. Name the PRs that qualified. ... do the same with `--with-prs`, which allows all three."
New Auto-merge: "When the permission check denies `merge.sh` or `checks-evidence.sh`, stop merging ..., log an `issue:`, and put under Needs you ... the handoff Plugin script calls, Denied call, gives for the denied script. Name the PRs that qualified. ... do the same for that script."
New Denied call rule (manage.md, Plugin script calls): reads both settings files for the current-path rule, a missing or unreadable file counting as absent. Present: "the handoff contains no `allow.sh` command. It says the rule exists and the call was denied anyway (the call's shape or the classifier), names the denied call as written, and asks the owner to report it or run the call by hand, since a headless pass has no way to get a call approved." Absent: allow.sh command with flag (none base, `--with-run` for `run.sh` and `serve.sh start`, `--with-prs`, `--with-merge`).
Scenario: merge.sh run denied with the current rule in settings.local.json: base hands off `allow.sh --with-merge` regardless; new prose gives the report-or-run-by-hand item with no allow.sh command.

## Tests and checks
Prose only, so no new tests and no mutation checks (none apply; no scratch created). Pre-existing tests unedited. I started `commands.acceptance` by mistake, did not let it finish, and stopped it; it is acceptance-test's to run. Lint (bash -n/py_compile/shellcheck) not run: no script or python files changed. Diff vs origin/main touches only prose and CHANGELOG (12 files, from the earlier commit plus this one).

## Doc claims
- common.md sentence: true per commands/manage.md "Plugin script calls" (Call shape, Banned list).
- manage.md `--with-run` flag list: matches scripts/allow.sh header lines 11-16 (`--with-run` allows run.sh and serve.sh start).

## Invariants
Rules agree across agents (common.md now points to manage.md); merging stays gated; plugin paths stay portable (`${CLAUDE_PLUGIN_ROOT}` only).

## Unverified assumptions added: none. Out-of-scope findings: none.

Status: needs_review

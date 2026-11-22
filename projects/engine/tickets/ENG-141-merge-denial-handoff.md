# ENG-141: Stop the merge-denial handoff from telling the owner to re-run allow.sh when the rule exists

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: high
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: the permission check matches an allow rule `Bash(bash <plugin root>/scripts/<script> *)` against a call that is that one command, with `${CLAUDE_PLUGIN_ROOT}` resolved to the same path (quoted or not) and shell variables or placeholders only among its arguments; it denies a compound call that contains the script (a `cd` or assignment before it, a variable as the command word, `;`/`&&`/`||`/pipe chaining, a trailing `echo` of the exit code, a command substitution in an argument) even when the rule is present; the auto-mode classifier can deny a call that an allow rule matches
- **LOC estimate**: 105 (prose only: `commands/manage.md` call-shape rule, denied-call rule, and the `lock.sh`/`graph.sh` shorthand sites, denied-call sites, and `ticket-lint.py` call; `references/common.md` Shell commands call-shape sentence; `pipelines/discovery.md` and `pipelines/debug.md` shorthand sites; `commands/drive.md`, `commands/file.md`, `commands/upgrade.md`, `commands/init.md` `locate.sh` blocks; `commands/upgrade.md` permissions-check match rule; `agents/babysitter.md` push example; `agents/spec-gate.md` and `agents/ticket.md` `ticket-lint.py` calls; `CHANGELOG.md` entry)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #188; discovery standalone 2026-11-21, report discovery/standalone-2026-11-21-14.md

## Context

A drive pass had the `merge.sh` allow rule present, yet `merge.sh run` was denied because the call was a compound shell line (a `cd`, variable assignments, `lock.sh`, `merge.sh run`, `echo rc=$?`) run with `dangerouslyDisableSandbox`; the manager then handed the owner `allow.sh --with-merge`, which cannot help. The cause is in prose: `commands/manage.md` Auto-merge (the paragraph beginning "When the permission check denies `merge.sh` or `checks-evidence.sh`") gives the `allow.sh` command with no check that the rule exists, the prompts' own examples (`$L`/`$G`/`$D` shorthands, `FACTORY_DIR=$(... locate.sh)`, `--spec "$(... code-repo.sh ...)"`) teach compound calls, and `references/common.md` Shell commands allows any "short `&&` chain"; no test caught it because prompt prose has no runnable test (CLAUDE.md bans wording tests). The change is prose only: it states the call shape the allow rules need where every agent reads it, makes every example follow it, and makes every denied-call handoff check for the rule first.

Docs: `docs/guide.md` Flow

## Scope

Terms used below: an **allow-listed script** is a script `scripts/allow.sh` writes a rule for under any flag (its `rules` array). The **current rule** for a script is the exact `permissions.allow` entry `allow.sh` would write for it now, with the current `${CLAUDE_PLUGIN_ROOT}` resolved (for example `Bash(bash <plugin root>/scripts/merge.sh *)`). An entry for the same script name under another path (an older install or plugin location) is not the current rule.

- **Call-shape rule**, stated in full once in `commands/manage.md` (its "Plugin script calls" section, beside the denied-call rule below), and pointed to elsewhere. A call of an allow-listed script is one command in its own Bash call: `bash` (or `python3` for the `.py` scripts) followed by `"${CLAUDE_PLUGIN_ROOT}/scripts/<script>"` and its arguments, and the exit code comes from the tool result.
  - Banned: a shell variable assigned to the script command and used as the command word (`L="bash .../lock.sh"` then `$L acquire`); the call inside an assignment or command substitution (`FACTORY_DIR=$(bash .../locate.sh)`); a command substitution anywhere in the call, including inside an argument (`--spec "$(bash .../code-repo.sh "$PROJECT_DIR")"`): the inner script is called on its own first and the path or value it prints is passed as a literal argument; anything before `bash`/`python3` in the same command (`cd`, an env assignment, `timeout`); joining it with another command by `;`, `&&`, `||`, or a pipe; a trailing `echo` of the exit code; `dangerouslyDisableSandbox`.
  - Allowed: `${CLAUDE_PLUGIN_ROOT}` in the script path; `$PROJECT_DIR`, `$FACTORY_DIR`, and `<placeholder>` arguments, which the manager writes as their values (shell variables do not carry between Bash calls).
  - Commands the owner runs in a normal shell (the `allow.sh` commands in `commands/init.md`, `commands/upgrade.md`, and the handoffs) are not plugin calls a pass makes and keep their `$(git rev-parse --show-toplevel)` argument.
- **`references/common.md` Shell commands** carries the rule for every agent, since only the manager reads `commands/manage.md` and agents make most allow-listed calls (`checkout.sh`, `push.sh`, `pr.sh`, `run.sh`). Its bullet allowing "One plain command per call, or a short `&&` chain" becomes untrue for allow-listed script calls: it gains a short statement that a call of an allow-listed script is that one command alone in its own Bash call (no chaining, prefix, wrapping, or command substitution), with a pointer to `commands/manage.md` "Plugin script calls" for the full banned and allowed forms. The banned-form list itself is not copied into common.md.
- **Make every example follow the call-shape rule.** On `origin/main` the violations are (examples found by search; the implementer re-searches `commands/`, `agents/`, `pipelines/`, `references/` for any call form the rule bans and fixes each):
  - `commands/manage.md` Manager lock block (`L=` then `$L acquire`) and every `$L ...` reference in the file (Load state, Fallback, Manager lock, Final summary, drive-loop notes). Each becomes the literal `bash "${CLAUDE_PLUGIN_ROOT}/scripts/lock.sh" <subcommand> ...` form; prose mentions may name the subcommand by the script (`lock.sh release`) instead of a shorthand.
  - `commands/manage.md` Graph block (`G=` then `$G ...`) and every `$G ...` reference in `commands/` and `pipelines/` (Reconcile's archive step, the drafted-row scan, `pipelines/debug.md`'s `$G add`). Same literal form for `graph.sh`, with the `TASK-GRAPH.md` path as its first argument.
  - `pipelines/discovery.md` block (`D=` then `$D ...`) and every `$D` reference there. Same literal form for `discovery.sh`.
  - The `FACTORY_DIR=$(bash "${CLAUDE_PLUGIN_ROOT}/scripts/locate.sh")` blocks in `commands/manage.md` Load state, `commands/drive.md`, `commands/file.md`, and `commands/upgrade.md`: `locate.sh` is called alone and `FACTORY_DIR` is the path it prints; any other script call in the same block (Load state's `state-version.sh`) is its own call.
  - `commands/init.md` step 1 block (`FACTORY_DIR=${ARGUMENTS:-$(bash .../locate.sh)}`): the prose checks the command's argument first. When a state-dir argument is given, `FACTORY_DIR` is that argument and `locate.sh` is not called; otherwise `locate.sh` is called on its own and `FACTORY_DIR` is the path it prints. The `init-state.sh` call that follows is its own call with that path written in.
  - The `ticket-lint.py` calls in `agents/spec-gate.md` (first step of its check), `agents/ticket.md` (Lint), and `commands/manage.md` (the ticket-lint call in its spec step), each with `--spec "$(bash .../code-repo.sh "$PROJECT_DIR")"`: `code-repo.sh` is called on its own first and the code repo path it prints is passed to `--spec` as a literal argument.
  - `agents/babysitter.md` fix-push example: `git commit ... && bash .../push.sh . HEAD:<head>` becomes the commit and then a separate `push.sh` call that passes the scratch checkout's path instead of relying on the working directory.
- **Denied-call rule**, stated once in `commands/manage.md`: when the permission check denies a call of an allow-listed script, read `permissions.allow` in `<code repo>/.claude/settings.local.json` and in `~/.claude/settings.json` (the two files `allow.sh` writes; a committed `.claude/settings.json` is intentionally not read, matching `commands/upgrade.md`'s permissions check) for the denied script's current rule before choosing the handoff.
  - A settings file that is missing or cannot be read counts as holding no rule.
  - Current rule absent from both: the handoff gives the `allow.sh` command with the flag that adds that script, the flags as `scripts/allow.sh` defines them (none for the base group, `--with-run` for `run.sh` and `serve.sh start`, `--with-prs` for `pr.sh`/`push.sh`/`rebase.sh`, `--with-merge` for `merge.sh`). A rule found only under another path counts as absent.
  - Current rule present: the handoff contains no `allow.sh` command; it says the rule exists and the call was denied anyway (the call's shape or the classifier), names the denied call as written, and, because a headless pass has no channel to get a call approved, asks the owner to report it or run the call by hand.
- **Point every denied-call site to the denied-call rule** instead of saying "plain `allow.sh`" or giving the `allow.sh` command itself. Each site keeps its own stop, log, and filing behavior. The sites on `origin/main` (the implementer re-searches for others):
  - `commands/manage.md` Load state, the outcome bullet for a denied first `state-version.sh` call.
  - `commands/manage.md` Load state Fallback, the bullet for a denied `upgrade-plan.sh` or `state-version.sh` call.
  - `commands/manage.md` Reconcile, the `pull-main.sh` "denied call or nonzero exit" sentence.
  - `commands/manage.md` Mode `drive` Handoffs, the "failed first `state-version.sh` call (plain `allow.sh` or the script's message)" mention.
  - `commands/manage.md` Auto-merge, the paragraph that begins "When the permission check denies `merge.sh` or `checks-evidence.sh`", and its `--with-prs` sentence for `pr.sh`, `push.sh`, and `rebase.sh`.
  - `commands/manage.md` the babysit drive-pass CI wait's denied `checks-evidence.sh` paragraph ("handle it as the end of Auto-merge does").
- `commands/upgrade.md` Permissions check: "a rule counts when any `permissions.allow` entry contains the script name (the path is not matched)" becomes the current-rule definition, so a rule under another path is reported missing and its `allow.sh` command printed. The `question-bot.sh start` special case stays (the current rule is the `start` entry).
- `CHANGELOG.md` `## Unreleased`: an entry stating the call-shape rule (in `commands/manage.md` and pointed to from `references/common.md`), the denied-call rule's rule check before an `allow.sh` handoff, and the permissions check's current-path match.

**Out of scope:** changing `scripts/allow.sh` output or header (existing acceptance tests pin its `added <n> rule(s)` line); `tests/acceptance/test_allow_coverage.py` (a separate ticket); the classifier's behavior itself; an allow rule for `code-repo.sh`, which `allow.sh` does not write today (its separate call may stop for approval, as the nested form can now); the `$B` (`bot/board.py`) shorthand in `commands/manage.md` and `pipelines/`, since `board.py` is not an allow-listed script and its `answer` call reads stdin through a pipe; any script or code change.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] (respec 3) Prose-only regression scenario: a drive pass's `merge.sh run` call is denied while the current-path `merge.sh` rule is in `<code repo>/.claude/settings.local.json`. The corrected prose produces a handoff item with no `allow.sh` command that says the rule exists and the call was denied anyway, names the denied call, and asks the owner to report it or run it by hand; the base prose hands off `allow.sh --with-merge` regardless of the rule. The implementer's report quotes the base `commands/manage.md` Auto-merge paragraph (file and base SHA) beside the changed denied-call rule and Auto-merge prose.
- [ ] (respec 3) Prose-only regression scenario: an agent that must commit a fix and then push it with `push.sh` follows `references/common.md` and makes the push its own Bash call, not a `&&` chain after the commit; the base common.md allows the chain. The implementer's report quotes the base common.md Shell commands bullet (file and base SHA) beside the changed one.
- [ ] No script, migration, or code changes, so pre-existing tests keep their assertions and pass unchanged.
- [ ] (respec 3) `commands/manage.md` has one denied-call rule: before choosing the handoff for a denied allow-listed script call, the manager reads both settings files for the denied script's current-path rule, a missing or unreadable file counting as no rule; with the rule present, the handoff contains no `allow.sh` command, says the rule exists, names the denied call, and asks the owner to report it or run it by hand, saying a headless pass cannot get it approved; with it absent, the handoff gives the `allow.sh` command with the flag that adds that script, and the flag list covers every flag `scripts/allow.sh` defines, `--with-run` included.
- [ ] (respec 3) `references/common.md` Shell commands states that a call of an allow-listed script is one command alone in its own Bash call and points to `commands/manage.md` "Plugin script calls"; its `&&`-chain allowance no longer covers allow-listed script calls.
- [ ] (respec 1) The denied-call rule counts a rule as present only when its path is the current plugin root's `scripts/<script>` path; a rule for the same script under another path gets the `allow.sh` handoff.
- [ ] (respec 1) Every denied-call site in `commands/manage.md` (Load state's first `state-version.sh` call, the Fallback's `upgrade-plan.sh`/`state-version.sh` bullet, Reconcile's `pull-main.sh` call, the Handoffs mention, Auto-merge's `merge.sh`/`checks-evidence.sh` paragraph and its `pr.sh`/`push.sh`/`rebase.sh` sentence, babysit's `checks-evidence.sh` paragraph) points to the denied-call rule, and none of them tells the manager to hand off an `allow.sh` command without it.
- [ ] (respec 1) `commands/upgrade.md`'s permissions check counts a rule only when it is the current-path rule, agreeing with the denied-call rule; a rule under another path is reported missing.
- [ ] (respec 1) `commands/manage.md` states the call-shape rule with both its banned forms (variable as command word, call inside an assignment or command substitution, `cd`/env/`timeout` prefix, `;`/`&&`/`||`/pipe chaining, trailing exit-code `echo`, `dangerouslyDisableSandbox`) and its allowed forms (`${CLAUDE_PLUGIN_ROOT}` in the path, `$PROJECT_DIR`/`$FACTORY_DIR`/placeholder arguments written as their values).
- [ ] (respec 2) No file in `commands/`, `agents/`, `pipelines/`, or `references/` defines or uses a shell-variable shorthand for an allow-listed script (no `L=`, `G=`, or `D=` definition and no `$L`, `$G`, or `$D` call), wraps an allow-listed script call in an assignment or command substitution, puts a command substitution in an allow-listed script call's arguments, or chains one with another command.
- [ ] (respec 2) `commands/manage.md`'s call-shape rule bans a command substitution inside an argument and says to call the inner script on its own and pass its printed value; the `ticket-lint.py` calls in `agents/spec-gate.md`, `agents/ticket.md`, and `commands/manage.md` get the code repo path from a separate `code-repo.sh` call.
- [ ] (respec 2) `commands/init.md` uses the state-dir argument as `FACTORY_DIR` when one is given, without calling `locate.sh`, and otherwise calls `locate.sh` on its own and uses the path it prints.
- [ ] (respec 3) `CHANGELOG.md` `## Unreleased` has an entry for the call-shape rule and its `references/common.md` pointer, the denied-call rule check, and the permissions check's current-path match.
- [ ] No prompt file contains an absolute plugin path.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-22

- Underspecified: the call-shape rule banned every shell variable (contradicting `${CLAUDE_PLUGIN_ROOT}` and `$PROJECT_DIR` arguments in every example), named only the lock block of the many `$L`/`$G`/`$D`/`locate.sh` sites, changed one of six denied-call statements, treated any same-named rule as present (suppressing `allow.sh` after a plugin path change), and phrased a criterion as verification steps.
- Changed: Scope now separates banned and allowed call forms, lists every shorthand and compound-call site, states the denied-call rule once with every site pointing to it, defines "present" as the current-path rule (also in `commands/upgrade.md`), and leaves `$B` out with a reason; criteria rewritten as outcomes; LOC 25 -> 80.
- No branch work exists yet.

## Re-spec 2 - 2026-11-22

- Underspecified: the call-shape rule was silent on a command substitution inside an argument (the `ticket-lint.py --spec "$(bash .../code-repo.sh ...)"` calls), `commands/init.md`'s `locate.sh` block with its argument override was not listed, and the `CHANGELOG.md` entry was not named.
- Changed: command substitution is banned anywhere in an allow-listed call, with the three `ticket-lint.py` sites split into a `code-repo.sh` call then a literal `--spec` path; `commands/init.md` checks its argument before calling `locate.sh` alone; CHANGELOG entry added to Scope; three criteria added and criterion on shorthands widened; LOC 80 -> 95.
- No branch work exists yet.

## Re-spec 3 - 2026-11-22

- Underspecified: the ticket was typed Chore though it changes owner-visible handoffs and `/code-factory:upgrade` output (source is GitHub issue #188, a defect), the call-shape rule lived only in `commands/manage.md` while `references/common.md` still allowed `&&` chains for every agent, the present-rule handoff asked for an approval a headless pass cannot get, and the flag list left out `--with-run`.
- Changed: retyped Bug (priority high, prose only, `Docs:` line, two regression scenarios with base-vs-changed prose records); `references/common.md` gains a short call-shape statement pointing to manage.md "Plugin script calls"; the present-rule handoff asks the owner to report the call or run it by hand; flag list follows `allow.sh` including `--with-run`; a missing or unreadable settings file counts as no rule; CHANGELOG entry names the common.md pointer; LOC 95 -> 105.
- Branch work at a833c8a stands; it needs the common.md sentence, the `--with-run` flag, the headless handoff wording, the unreadable-file case, the CHANGELOG update, and the base-vs-changed prose records in the report.

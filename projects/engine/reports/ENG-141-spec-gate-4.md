# ENG-141 spec gate (report 4)

Verdict: NEEDS_SPEC (two small gaps, no owner gaps)

ticket-lint: no errors or warnings. Read at origin/main.

## Earlier five gaps (report 2): all closed

1. Call-shape rule vs `${CLAUDE_PLUGIN_ROOT}`/`$PROJECT_DIR`: closed. Banned and allowed forms are separated.
2. `$L`/`$G`/`$D`/`locate.sh` sites: closed. The listed sites match origin/main (manage.md lock block at 111, graph block at 607, `$L` at 48/79/127-134/400/903/912/1148, `$G archive` at 969, debug.md `$G add`, discovery.md `D=` block at 21, locate.sh blocks in manage/drive/file/upgrade, babysitter.md:45).
3. Rule exceptions: closed. manage.md:32, 88-89, 967, 1053, 1509, 1593 and upgrade.md:38-46 are all listed and point to one denied-call rule.
4. Current-path rule: closed, including upgrade.md's permissions check.
5. Criteria as outcomes: closed.

## `$B` out of scope: confirmed

`scripts/allow.sh` has no rule for `bot/board.py` (its `rules` array lists only scripts/ entries; `question-bot.sh start` is the only bot rule). So `$B` is not an allow-listed script. Criterion 7 ("no `$L`, `$G`, `$D`, shorthand for an allow-listed script") is consistent with leaving `$B`.

## Gaps

1. **Scope / criteria (`commands/init.md` locate.sh call)** - `commands/init.md:13` is `FACTORY_DIR=${ARGUMENTS:-$(bash "${CLAUDE_PLUGIN_ROOT}/scripts/locate.sh")}`. It is a plugin call a pass-style Bash call makes, wrapped in an assignment and command substitution, and `locate.sh` is allow-listed (`Bash(bash $scripts/locate.sh)`, exact, no `*`). Scope lists the locate.sh blocks in manage, drive, file, upgrade but not init, and the criterion "no file in `commands/` ... wraps an allow-listed script call in an assignment or command substitution" would fail on it. The `ARGUMENTS` override means it cannot simply be split. An implementer must guess: rewrite it, or except it. Fix: add init.md to the locate.sh sites and say how (for example, call `locate.sh` alone unless `$ARGUMENTS` is given; with an argument use it as `FACTORY_DIR` without calling the script), or list it as an explicit exception with the reason.

2. **Scope / unverified assumption (command substitution inside an argument)** - `agents/spec-gate.md:38`, `agents/ticket.md:238` and `commands/manage.md:645` call the allow-listed `ticket-lint.py` with `--spec "$(bash ${CLAUDE_PLUGIN_ROOT}/scripts/code-repo.sh "$PROJECT_DIR")"`. `code-repo.sh` has no allow rule. The ticket's Allowed list names variables and placeholders as arguments but is silent on `$(...)` in an argument, and the Unverified assumption says "shell variables or placeholders only among its arguments". Criterion 7 bans "wraps an allow-listed script call in ... command substitution", which does not cover this nested form. The implementer has to guess whether to change these three sites. Fix: decide. Either ban command substitution in arguments and have the prompt call `code-repo.sh` as its own call first and pass the path as a literal argument (add the three sites and agents/ to the LOC line), or state it stays allowed and add it to the Allowed list and the Unverified assumption.

## Notes

- `agents/retro.md:49` already states a part of the call-shape rule for `drive-cost.py` ("no env, `timeout`, or variable prefix in front of `python3`"). It agrees with the new rule; consider pointing it at the rule or leaving it.
- CLAUDE.md requires a `CHANGELOG.md` `## Unreleased` entry; Scope does not mention it. The implementer will do it, but name it.
- "No prompt file contains an absolute plugin path" already holds at base; it is a guard and cannot fail now.
- Risk `standard`, On merge `none`, Depends on `none`, Diagrams: all fine for prose-only work.

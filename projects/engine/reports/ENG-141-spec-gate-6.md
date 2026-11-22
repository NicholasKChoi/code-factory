# ENG-141 spec gate (report 6)

Verdict: READY

ticket-lint: no errors or warnings. Read at origin/main (fetched).

## Earlier gaps (report 4): both closed

1. `commands/init.md` locate.sh block: closed. Scope now says to use the argument without calling `locate.sh`, else call it alone. Matches origin/main line 13.
2. Command substitution inside an argument: closed. Banned in the call-shape rule; the three `ticket-lint.py` sites (spec-gate.md:38, ticket.md:238, manage.md:645) are listed and match origin/main. The CHANGELOG entry is named.

## Checks

- Grounded scope: a grep of `commands/ agents/ pipelines/ references/` at origin/main finds every shorthand and compound site the ticket lists (`L=`/`G=`/`D=` blocks and `$L`/`$G`/`$D` uses, five `locate.sh` blocks, three `ticket-lint.py` calls, babysitter.md:45) and no other banned form. There are no env, `timeout`, `cd`, pipe, or exit-code `echo` prefixes on plugin calls elsewhere.
- Existing tests: `tests/acceptance/test_allow_coverage.py` (`test_every_prompt_call_is_allowed_or_exempt`, `test_exempt_entries_are_not_stale`) and `test_pass_context.py` scan prompt files for `${CLAUDE_PLUGIN_ROOT}/scripts/<name>` calls. The edit keeps these passing. Prose that names a subcommand without the plugin-root path is not collected. `init-state.sh` and `allow.sh` stay called in init.md and the handoffs, so the exemptions are not stale. The new standalone `code-repo.sh` calls need the rule ENG-142 adds, which is given.
- Denied-call and rule-exception sites: manage.md 32, 88-89, 967, 1053, 1509-1510, 1593 and upgrade.md's permissions check are all covered by the single denied-call rule plus the listed sites. No other statement of "plain allow.sh" exists in `commands/` (only manage.md).
- Risk standard, On merge none, Depends on none, Diagrams not required, Unverified assumptions listed: fine. No tests are asserted on wording, per CLAUDE.md.

## Notes (non-blocking)

- The denied-call rule's flag list (none, `--with-prs`, `--with-merge`) omits `--with-run`, which adds `run.sh` and `serve.sh start`. The listed sites never involve those, so nothing is ambiguous in practice. Mention `--with-run` in the rule when writing it.
- The criterion "No prompt file contains an absolute plugin path" already holds at base and cannot fail now; it is a guard.
- `agents/retro.md:49` already states part of the call-shape rule for `drive-cost.py`; it agrees with the new rule and may stay.

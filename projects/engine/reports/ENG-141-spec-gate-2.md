# ENG-141 spec gate (report 2)

Verdict: NEEDS_SPEC

ticket-lint printed no errors or warnings. Read at origin/main.

## Gaps

1. **Scope / Contracts (call-shape rule contradicts the prompts' own examples)** - The rule says "no shell variable", but `${CLAUDE_PLUGIN_ROOT}` is itself a shell variable in every script example. Many examples also pass `"$PROJECT_DIR"` or `$(git rev-parse ...)` as arguments (e.g. `rebase.sh "$PROJECT_DIR" ...` in the Rebases section). Followed literally, the rule means rewriting every example, or it gets ignored. The ticket's one concrete target is variable-prefixed calls (`L=...; $L acquire`). Fix: say what is banned (a variable assigned and then used as the command word, `cd`, `;`/`&&` chaining, a trailing `echo` of the exit code, `dangerouslyDisableSandbox`) and what stays allowed (`${CLAUDE_PLUGIN_ROOT}` and `$PROJECT_DIR`/`$FACTORY_DIR` as arguments). Or state whether the manager expands them to literal values before calling. The unverified assumption has to match whichever is chosen.

2. **Scope (the `$L`/`$G` rewrite sites are unlisted)** - On origin/main, `commands/manage.md` uses `$L` at about 17 places (lines 48, 79, 111-134, 400, 903, 912, 1148) and `$G archive` at line 970. `pipelines/debug.md` also has a variable-prefixed call. The ticket names only "the Manager lock block", and the LOC estimate of 25 does not cover this. Fix: Scope says every `$L ...` and `$G ...` call in `commands/` and `pipelines/` becomes the literal `bash "${CLAUDE_PLUGIN_ROOT}/scripts/lock.sh" ...` / `graph.sh ...` form. Or it says what replaces the variable (a defined shorthand is itself a variable-prefixed call). Raise the LOC estimate.

3. **Rule exceptions (item 17)** - "Rule present, so do not offer `allow.sh`" is an exception to the stated rule "denied call gives plain `allow.sh`". The ticket changes only the paragraph at manage.md ~1507 plus a vague "grep and fix each that disagrees". Other statements of that rule on origin/main:
   - manage.md:32 and 88-89 (denied `upgrade-plan.sh`/`state-version.sh`)
   - manage.md:967 (`pull-main.sh` denied)
   - manage.md:1593 (babysit `checks-evidence.sh` denied)
   - commands/upgrade.md:38-46

   A reader loading only one of them follows it. Fix: list these sites in Scope and say for each whether the rule-present branch applies or the plain `allow.sh` stays. If they delegate to the Auto-merge paragraph, say they point to it instead of restating it. The criteria should cover all of them, not just `merge.sh`/`checks-evidence.sh`.

4. **Grounded scope / correctness (which rule counts as "present")** - `allow.sh` writes rules containing the absolute plugin path (`Bash(bash $scripts/merge.sh *)`). After a plugin update or a different install path, an old rule for another path is "present" by script name but does not match the current `${CLAUDE_PLUGIN_ROOT}`. That is the case where `allow.sh` does help, and the ticket would suppress it. Fix: the rule counts as present only when its path is the current plugin root's `scripts/<script>` path (the string `allow.sh` would write now). Add that case as a criterion row. A rule found only in a differently-pathed entry gets the `allow.sh` handoff.

5. **Testable criteria** - Criterion 2's "base prose produces ..." and the "implementer's report quotes ..." lines are verification steps, not outcomes. Rewrite as: "manage.md's merge/checks-evidence denial paragraph tells the manager to read both settings files for the current-path rule of the denied script before choosing the handoff; with the rule present, the handoff contains no `allow.sh` command, says the rule exists, and names the denied call." Criterion 3 should be restated once Gap 1 is settled. Test-free prose, so searches over wording are acceptable here.

## Notes

- "No prompt file contains an absolute plugin path" already holds at base (grep of commands/agents/pipelines/references finds none). Keep it as a guard, but it cannot fail now.
- The two-file lookup misses a committed `.claude/settings.json`. Say so is intentional (allow.sh writes only the two files) or add it.
- Risk `standard` is fine: prose only, no `criticalPaths` symbol touched. Source report discovery/standalone-2026-11-21-14.md was not checked.

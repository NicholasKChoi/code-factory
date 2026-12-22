# ENG-310 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-310-migration-021-prune.md

Summary: "Migration 021 prunes stale `.sh` allow rules; `allow --prune`". Component migrations, Feature, M7, standard risk, about 100 LOC. It depends on ENG-309, ENG-267, ENG-268 and ENG-297. Scope has four parts:
- `allow.py --prune` in `scripts/allow.py`.
- `migrations/021-prune-sh-rules.py`, a `.py` migration with `required: no` and `unattended: yes`, using 020's settings-file selection (design Q3), 020's exit 3 with `normal-shell:` lines, and 020's unresolved-code-repo failure.
- The `templates/REPO.md` `stateVersion` bump.
- Tests: `test_allow.py` cases plus new `test_prune_sh_rules_migration.py`.

Risk standard, confirmed: no `criticalPaths` symbol is touched (`allow` is not listed) and no strongModelTrigger applies. The INVARIANTS "State upgrades are never skipped" entry is met by the migration plus the bump.

Decisions made in Scope (not stated in the design):
- `--prune` combined with any `--with-*` flag exits 2.
- `--prune` on an absent settings file exits 0 and creates nothing.
- Output is `<settings>: pruned N rule(s)` plus the removed rules. `--prune --print` lists the rules it would remove and writes nothing, which lets the migration skip writes when there is nothing to prune.
- `--prune` is pinned by plain `test_allow.py` tests, not the allow model, because the archived `.sh` impl has no `--prune`.
- The fallback "repo file when neither file holds a rule" makes a no-op for 021, since there is nothing to prune.

Diagram: one flowchart (migration, code-repo, allow, settings files).

Open questions: none.

Overlap: none that wastes work. Lint prints many `sibling-overlap` warnings against ENG-269 to ENG-307. They come from `commands/upgrade.md`, `README.md`, `allow.sh`/`allow.py`, `plugin.py` and `origin/main` appearing in Scope or Context text. All of those tickets are transitively upstream of ENG-309, which this ticket depends on, so they cannot run in parallel with it. Lint cannot see that because ENG-309 has no graph row yet. Other lint output:
- The `path:` errors are for files created by dependency tickets: `scripts/allow.py`, `migrations/020-python-allow-rules.py`, `migration-check.py`, `models/allow.json`, `test_allow_model.py`. They are not at the base by design.
- "Depends on ENG-309 has no graph row" will clear when the manager adds it.
- One `review-only` warning is on the docstring criterion, which is text no test can run.

Check: standard risk, so no low-risk self-check was run. Searches done: tests for `allow` flag sets and the unknown-flag case, and docs for statements `--prune` makes untrue (only `allow.py`'s "never removed" docstring sentence). No scratch checkout was made.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-310-migration-021-prune.md
risk: standard
questions: 0

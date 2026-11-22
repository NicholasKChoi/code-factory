# ENG-141 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-141-merge-denial-handoff.md

Chore, component commands, standard risk, ~25 LOC of prose, no dependencies, no open questions. Prose-only change:
(1) the Auto-merge permission paragraph in `commands/manage.md` checks the two settings files for the denied script's rule before offering `allow.sh`, and when the rule is present says so instead; (2) the one-literal-call-per-script rule (no cd, variable, chaining, exit-code echo, dangerouslyDisableSandbox) is stated once, and examples that violate it (the Manager lock `L=` block) and any other disagreeing prompt statements are fixed. The criterion names the concrete input scenario (rule present, merge.sh denied) and requires the base/changed prose record.

Excluded: `allow.sh` output change (acceptance tests in test_checkout.py and test_task_clones_migration.py pin the `added <n> rule(s)` line); test_allow_coverage.py (separate ticket).

No diagram. Overlap: none found with open tickets (not checked beyond the graph lint). Lint passes. Note: the issue's line numbers (~1446) differ from origin/main (~1507).

# ENG-302 ticket report

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-302-port-fold-knowledge.md

Summary: "Port fold-knowledge.sh to fold-knowledge.py", component scripts, Feature, M7 (M7.1, M7.2, M7.6), about 95 LOC (the existing heredoc becomes the module body, plus about 15 new lines), Depends on ENG-264, ENG-266, ENG-268. Risk standard, confirmed: fold-knowledge is not in `criticalPaths`, and no strongModelTriggers item applies. The state-upgrade invariant's Paths do not match it, and it changes no state format, so it is listed as adjacent only. Criteria cover:
- the model on both impls;
- append and create under the marker;
- CONTEXT routing by heading;
- empty-file deletion and idempotence;
- exit 1 cases;
- the .sh gone and the .py present;
- the docstring and shebang;
- prompt text;
- test_allow_coverage and test_load_budget staying green.

Findings from exploration:
- No `tests/acceptance/test_fold_knowledge.py` exists at the base, so the model is the script's only test. Scope item 1 lists the cases it must cover.
- The only callers are `commands/manage.md` Load state "Files" and the `commands/upgrade.md` allow-check list. There is no shell, Python, hook, or migration caller, and no message in another script names it (the implementer repeats the grep).
- `tests/acceptance/test_allow_coverage.py` holds a call line `bash ${CLAUDE_PLUGIN_ROOT}/scripts/fold-knowledge.sh` that is checked against the rules `allow` really prints. After the port `allow` emits no `.sh` rule, so that line must move to the `.py` form (unlike the lint-input strings ENG-269 leaves alone). Scope says so.

Diagrams: none (single component, no core loop).

Open questions: none.

Overlaps: ticket-lint shows only `sibling-overlap` warnings, against many port tickets. They name `commands/manage.md`, `commands/upgrade.md`, `tests/acceptance/test_allow_coverage.py`, `scripts/allow.sh`, and `README.md`. The plan's hub conflicts rule covers the first four (mechanical, rebase agent resolves; no edge added). For `README.md`, I found no mention of fold-knowledge there at the base. The warning comes from the generic prompt-doc rule in Scope, so the edit is empty in practice and no ordering is needed. No overlap with a ticket that deletes or replaces code this one changes.

Lint: the only errors, a missing invariant and a `.py` path not at the base, were fixed. Remaining output is the warnings above. The `code-repo.sh` call needed for the lint ran without trouble. No scratch checkout was made.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-302-port-fold-knowledge.md
risk: standard
questions: 0

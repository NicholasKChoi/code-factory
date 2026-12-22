# ENG-281 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-281-port-push.md

Summary: "Port push.sh to push.py", Feature, M7, component scripts, Risk standard (no criticalPaths symbol, no strongModelTriggers hit), about 80 lines of logic. Depends on ENG-264, ENG-266, ENG-268. Follows the port recipe: model on the live `.sh`, then `push.py`, then callers, then delete the `.sh`.

The criteria cover:
- the model on both impls;
- the retry rules (statuses 124, 137, 128; the HTTPS-form URL table);
- the `CODE_FACTORY_PUSH_TIMEOUT` check, including the trailing-newline case that a naive Python `$` would accept;
- the use of the real `timeout` and `git` found on `PATH`, so the existing shims still work;
- `rebase.sh` still force-pushing through the new call line;
- `run-pass.py` reaching `push.py` through `script_cmd`;
- the prompt and doc renames.

Callers switched:
- agents: babysitter, debugger, rebase, tech-lead;
- `pipelines/debug.md`;
- commands: init, manage, upgrade;
- `references/manage/prs.md`;
- `scripts/rebase.sh` (call line, fallback message, header);
- a comment in `scripts/checkout.sh`;
- `test_push.py` and the `test_allow_coverage.py` example.

Q1 applied: the `push.sh exited non-zero` fallback in `rebase.sh` becomes `push.py exited non-zero`. I grepped `scripts/`, `bot/`, and the tests and found no parser of it, so no dual-form parsing is needed.

Diagrams: none (single-component, no control loop).
Open questions: none.

Lint (ticket-lint --graph --spec): no errors except `Depends on ENG-268, which has no graph row`. ENG-268 is being written in parallel, so its row does not exist yet. The `critical-path` warning is not a risk problem: the only `scripts/checkout.sh` change is one comment line, and `read_rows`, `judge_checkout`, and `clear_scratch_path` are untouched.

Sibling-overlap warnings that stand:
- ENG-267 (allow): both edit lines in `commands/init.md`, `commands/manage.md`, `commands/upgrade.md`, and `test_allow_coverage.py`. These are different sentences, `commands/manage.md` and `commands/upgrade.md` are hub-style conflicts, and the plan sets no edge for them.
- ENG-282 (checkout model): it adds only tests, and this ticket edits one comment in the live `checkout.sh`. ENG-282 reads the file, so a merge conflict there would be trivial.
- The `origin/main` and `README.md` hits are tokens in prose, not overlapping files.

Scratch checkout: none made.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-281-port-push.md
risk: standard
questions: 0

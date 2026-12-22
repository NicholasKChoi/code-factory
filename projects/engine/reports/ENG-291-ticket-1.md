# ENG-291 ticket report

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-291-port-pass-context.md`

Title: Port pass-context to Python. Component scripts, Feature, M7, risk standard (not in `criticalPaths`, no strong-model trigger). About 90 LOC. Depends on ENG-264, ENG-266, ENG-268.

Summary: the ticket follows the port recipe: model and model test on the live `.sh`, then `scripts/pass-context.py`, then callers, then delete the `.sh`.
- Model cases: `off` variants, `ok`, `over` (including exactly at the cap), an unwritable marker, a missing stream, usage errors, and last-top-level-event context.
- Callers switched:
  - `agent-cap-guard.sh`'s call line and its header comments.
  - The six `commands/manage.md` call lines.
  - The `commands/upgrade.md` allow-check line.
  - The `drive-loop.sh` comments, and the stub in `test_drive_loop.py`.
  - `test_pass_context.py`, including `AllowRuleTest` and its exported helpers, which `test_agent_cap_guard.py` imports.
- Two quirks the ticket pins with criteria, because a Python rewrite breaks them by default:
  - The cap is valid only as ASCII digits with no trailing newline.
  - A bad cap is a usage error even when the stream env is empty.
- Q1: searched for lines naming `pass-context` in other scripts, parsers, bot, hook, docs, and templates. None found beyond the script's own usage and stderr lines. `agent-cap-guard.sh` discards that stderr. The ticket records the search.
- Diagrams: none (single component).
- Open questions: none.
- Overlap: nothing another ticket deletes or replaces.

Lint: `ticket-lint.py --graph --spec` gives no errors. It gives only `sibling-overlap` warnings. They stand, and the dependency edges are not added:
- Hub files `commands/manage.md` and `commands/upgrade.md` (plan: the rebase agent resolves conflicts there).
- Comment-only or call-line edits in `scripts/drive-loop.sh` and `tests/acceptance/test_drive_loop.py`, in different lines from the sibling tickets' edits.
- `agent-cap-guard.sh` with ENG-271: ENG-271 does not edit that file. Its Scope only says that file's port edits the guard's header mention.

The recipe's `pass-context` row lists base only as its dependency, so the edges stay as the plan has them.

Scratch checkouts: none made.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-291-port-pass-context.md
risk: standard
questions: 0

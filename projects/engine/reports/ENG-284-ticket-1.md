# ENG-284 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-284-port-rebase.md

Summary: "Port rebase.sh to rebase.py" (Feature, M7, scripts, risk high, ~420 lines of business logic, kept as one ticket: one replay-and-push state machine whose cleanup and `action:` line span every path). Depends on ENG-264, 266, 268, 273, 281, 283. Scope: model and model test first (on the live `.sh`), then `scripts/rebase.py` with the base header, then callers (agents/rebase.md, tech-lead.md, init.md, manage.md, upgrade.md allow-check text, references/manage/prs.md and rework.md, docs/guide.md, the `rebases.py` docstring, tests `test_rebase.py`, `test_rebases.py` stub, `test_allow_coverage.py`), then delete the `.sh`. There is no shell caller of `rebase.sh`. Q1 applied: callee names in its messages become `.py`; `rebases.py`'s head-record parser already accepts both forms through ENG-265. Criteria cover the exit codes and `action:` table via the model, no push before the full stack check, the lease push, verify, conflict abort, the fork-form refusals, SIGTERM cleanup, the head record, message names, and the docstring check.

Diagram: state diagram of the replay loop (included).

Open questions: none.

Lint (ticket-lint --graph --spec): clean except
- `path:` messages for `rebase.py` (and the callee ports' `push.py` and `checkout.py`): these files do not exist at origin/main because this ticket creates them or a dependency does. Ticket text says "new file".
- `depends:` ENG-268, 273, 283 have no graph row yet (the manager writes them).
- `loc` warning at 420: the estimate says why it is one unit.
- `sibling-overlap` against ENG-267 (init.md, manage.md, upgrade.md, guide.md, test_allow_coverage.py) and ENG-282: left standing. They are hub files (the plan's hub conflicts, the rebase agent resolves them), and ENG-267 is a base dependency that lands before every port. ENG-282's overlap is only the checkout.py name in prose, since ENG-283 already depends on it.

Overlaps with other tickets: none that work gets thrown away.

No scratch checkout was made.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-284-port-rebase.md
risk: high
questions: 0

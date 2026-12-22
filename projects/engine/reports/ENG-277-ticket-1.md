# ENG-277 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-277-port-merge-message.md

Summary: "Port merge-message.sh to merge-message.py". Type Feature, M7, component scripts, risk standard (no criticalPaths symbol, no strongModelTriggers hit; the script only reads a PR and writes a message file). The LOC estimate is 200, from the embedded Python body builder plus the argument checks and the `next` call. It depends on ENG-264, 266, 268 and 270. The ticket has 11 criteria: the model passes on both impls, with every exit code and every `<step> failed` line covered by a transition. The existing test cases are unchanged. Usage errors and the `next` call (through `script_cmd`, with the stub, failure, and no-path cases) are covered. The write failure and the `merge.sh` caller are covered, and so are the prompt call lines and the deleted `.sh`.

Scope covers:
- The model JSON and its test, written first.
- `merge-message.py`.
- Caller switches: `commands/manage.md` (2 statements), `commands/upgrade.md` (3 statements in the allow-check list), `scripts/merge.sh` (2 call lines, the docstring, and 2 fallback texts), and `tests/acceptance/test_merge_message.py` (script path, copy and stub, header test, allow test).
- Deleting the `.sh`.

I found no other `merge-message` mention in docs, README, templates, bot, or other tests. I found no parser of the `next.sh exited` or the `merge.sh` fallback texts, and the ticket tells the implementer to repeat the search.

Q1 handling: the `next.sh exited` and `next.sh printed no path` messages become `next.py ...`. I could not read ENG-270's ticket, so I did not know whether it already edits those message words in `merge-message.sh`. The model pattern for those lines therefore accepts both names when the base `.sh` still prints `next.sh`. Otherwise the archived original and the new `.py` would disagree.

Diagrams: none (single-component, not a core loop).

Open questions: none.

Lint (`ticket-lint.py --graph --spec`): no errors after one fix (Invariants line). Warnings left:
- `sibling-overlap` with ENG-267: both name `commands/manage.md`, `commands/upgrade.md`, `allow.*`, `test_allow_coverage.py`, and `test_merge_message.py`. ENG-277 depends on ENG-268, which depends on ENG-267 (plan: E depends on D), so the order is transitive. The manager's Depends-on list is kept. The shared files are hub files (manage.md, upgrade.md allow-check list, allow tables) that the rebase agent resolves.
- `sibling-overlap` with ENG-282 on `README.md`: that is the generic README search, and this ticket edits no README text unless a match turns up.
- `path` warnings for `merge-message.py`, the model JSON, and the model test: all are new files, and the ticket says so.
- `depends` warnings for ENG-268 and ENG-270: no graph rows yet, since they are being written in parallel.
- `review-only` on the criterion that the prompts contain no remaining `merge-message.sh`. It is a prompt-text criterion, which keeps its review-checked form.

No scratch checkout was made. Nothing was run beyond the lint and reading `origin/main`.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-277-port-merge-message.md
risk: standard
questions: 0

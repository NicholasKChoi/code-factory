# ENG-324 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-324-document-rebase-py-gh-failure-cause.md

Summary: Docs ticket, component scripts, Milestone none, Risk low (guide.md is the only doc CONTEXT.md names authoritative, and the ticket does not touch it). It adds one claim to the module docstring of `scripts/rebase.py`, which describes `Rebase.list_prs`. A failed `gh pr list` reports outcome `failed` with cause `gh pr list: ` plus one line, taken from the first non-empty of gh's stderr, gh's stdout, then `exited non-zero`, never joined. About 6 lines, no code. Depends on ENG-323 (it rewrites the same function and fixes the behavior being documented). ENG-323 depends on ENG-284 and ENG-320. No decision is needed, since ENG-323's Scope states the rule.

Docs searched (docs/, README.md, agents/, commands/, pipelines/, references/, the header): no doc describes the failure cause. The only hits are the gh command lines in `agents/rebase.md` and `commands/init.md`, which describe other calls. The missing claim goes in the `rebase.py` header, next to its `<outcome> <child>: <cause>` and exit 1 `gh` entries.

Diagrams: none (single-component, no diagram).

Open questions: none.

Overlap: ENG-323 edits `list_prs` code and ENG-324 edits the docstring of the same file, so ENG-324 depends on ENG-323.

Lint (`ticket-lint.py --graph --spec`) leaves two items:
- Error: `scripts/rebase.py` does not exist at origin/main. It is added by ENG-284 (in_review, branch eng-284-port-rebase), and the ticket depends on it through ENG-323. This is expected until ENG-284 integrates, so a re-lint after that should pass.
- Warning `review-only` on the first criterion: the target is docstring text no test can run, so the review-checked form is allowed.

Item 1 note: I fixed the Invariants field to name "Rules agree across agents" and "Plugin paths stay portable".

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-324-document-rebase-py-gh-failure-cause.md
risk: low
questions: 0

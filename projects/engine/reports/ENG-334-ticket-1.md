# ENG-334 ticket report

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-334-pr-comments-trusted-authors.md`

Summary: "Read PR comments through ghapi.pages and keep only trusted authors". A Feature in the scripts component, Milestone M8, risk standard, about 150 lines of business logic. It depends on ENG-330 (`trust.py`, `ghapi.pages`, the extended `ghstub`) and ENG-331.

The ticket covers these points:
- `pr-comments.py` keeps its JSON keys, drops `gh --paginate --jq`, and uses one `Trust` per run.
- It prints a `{pr, kind: untrusted, count}` line per PR only when something was left out.
- Exit codes are 0, 1 and 2. They replace 127 and the passed-through gh code.
- The `pr-comments.json` model and `test_pr_comments_model.py` are re-derived for the REST stub.
- `test_retro_gather.py` needs its fake `gh` to answer comment endpoints with lists, because `ghapi.pages` rejects the object it answers today. It also needs the copied scripts to include what `pr-comments.py` now imports.
- `agents/retro.md` source 3 and the `retro-gather.py` header say untrusted comments are counted, not listed.

Diagram: a Mermaid flowchart, because the change crosses GitHub, `ghapi`, `trust` and `retro-gather`. No state-machine diagram.

Open questions: none.

Overlap and lint:
- `ticket-lint.py` warned `sibling-overlap` with ENG-331 on `agents/retro.md`, `scripts/retro-gather.py`, `tests/acceptance/test_retro_gather.py` and `tests/acceptance/models/retro-gather.json`. I resolved it by adding ENG-331 to Depends on. No warning is left standing.
- One `review-only` warning remains, on the `agents/retro.md` and script-header wording criterion. That is text no test can run, so it keeps its review-checked form.

Type: launch Type was Feature or Chore. I wrote a Feature, because the new `untrusted` count line and the dropped lines change what the retro sees.

Note: the design's Criteria map names `test_pr_comments_model.py`, not a new `test_pr_comments.py`. I added `test_pr_comments.py` for the trust cases and left the model for the exit and command sequence.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-334-pr-comments-trusted-authors.md
risk: standard
questions: 0

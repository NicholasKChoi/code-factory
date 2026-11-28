# ENG-166 ticket report

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-166-rebase-footer-keeps-pr-body.md

Title: Keep the PR body above the stack footer when rebase bookkeeping rewrites the footer. Bug, component scripts, Priority high, Risk standard, about 60 LOC, Depends on none, On merge none. Lint passes with `--spec`.

Root cause: `agents/rebase.md` Bookkeeping step 2 already says to replace only the block from the marker to the end of the body. The read, splice, temp file and PATCH are done by hand by a low-effort model, so a missed read or splice sends the footer alone as the body. No script or test owns the rule. This follows the CLAUDE.md and common.md rule that a mechanical step moves into a tested script.

Fix: a new `pr.sh footer <repo> <pr> <marker> <footer-file>` subcommand. It keeps everything above the marker, appends when the marker is missing, and sends no PATCH on a failed read. The prose then calls it. `allow.sh` needs no change, because `pr.sh` is already covered by `--with-prs`.

Criteria: a regression test that fails at the base, plus cases for no marker, a repeated marker, a failed read versus an empty body, an invalid footer file, and a marker with regex characters.

Diagrams: none. No sibling overlap.

Open questions: none. Nothing was run beyond the lint.

## Proposed docs item

None. `Docs:` names `docs/guide.md`.

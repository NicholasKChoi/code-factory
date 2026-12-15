# ENG-227 ticket report 5 (re-spec 2)

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-227-footer-waiting.md`

The spec-gate report's one `[mechanical]` gap is fixed.
- The design and the plan now state the new contract: `footer <FACTORY_DIR> [--disconnected]` prints the full label or nothing. I edited them directly: the design's usage block, `footer` paragraph and failure-table rows, and the plan's outline F and Design question 9.
- Ticket Scope has a new section listing those design and plan sites, each by the statement that was untrue.
- Scope and criterion 10 now say that a failed `lock.sh status` call in `poll` skips the footer call and keeps the resting label.
- `## Re-spec 2` is appended.

Lint: the one remaining path message is `scripts/drive-end.py`, which ENG-225 adds. Two `review-only` warnings stand: criterion 10 (hook wiring, no TS harness) and the guide prose criterion. The `sibling-overlap` warnings are unchanged from report 3, including the ordering of ENG-226 against ENG-227 for `scripts/drive-end.py`.

Open questions: 0.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-227-footer-waiting.md
risk: standard
questions: 0

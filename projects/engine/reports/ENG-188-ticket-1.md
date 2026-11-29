# ENG-188 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-188-guide-document-pass-driver-script.md

Docs ticket (Type as launched), component scripts, Milestone none, Risk low, about 0 LOC (docs only), Depends on none. It fixes three passages of `docs/guide.md`: the Flow intro ("fresh `claude -p` passes"), the `LOOP` row of the component table (add `scripts/run-pass.py` and `passDriver`, with when the script runs and the needs-manager fallback), and the `driveOnAnswer` drive paragraph (add the `passDriver` field, its default, and which passes stay sessions). The claims are grounded in the header of `scripts/drive-loop.sh` and `scripts/run-pass.py` and in `templates/REPO.md`.

Overlap with ENG-187: it edits the drive paragraph's foreground-agent sentences. This ticket's Scope and criteria exclude those lines, so the scopes are disjoint and there is no Depends on. Whichever merges second may need a rebase of `docs/guide.md`, since both edit the same paragraph area.

Diagrams: none (single-component, no diagram required).
Open questions: none.

Lint: `ticket-lint.py --spec` reports one warning (review-only criteria), which stands because the ticket is a Docs ticket and the criteria are on doc text. The Invariants field was corrected to name `Merging stays gated`, as lint required for `scripts/drive-loop.sh`.

Low-risk self-check (spec-gate items 1-15, 17): not run item by item. Docs and tests were searched: `docs/` and `README.md` hold no other `passDriver` or `run-pass` mention, and no test asserts guide wording.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-188-guide-document-pass-driver-script.md
risk: low
questions: 0

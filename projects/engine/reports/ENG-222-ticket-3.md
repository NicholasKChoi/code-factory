# ENG-222 ticket author (report 3, re-spec 1)

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-222-link-py-urls.md`

## Summary

ENG-222, "Add link.py to build PR, preview, code, and state-file URLs" (component scripts, M5, standard risk, about 180 LOC, no dependencies). I folded in both spec gaps from `reports/ENG-222-spec-gate-2.md`:

- Gap 1 (untagged, about the line check). The ticket said "at most the file's line count" but never said how a final newline or an empty file counts. The design does not fix this either. Scope now gives the rule: lines are numbered the way the host's blob view numbers them, a final `\n` does not start a new line, a last line with no final `\n` still counts, an empty file has no valid line, and the count comes from the blob at the resolved SHA. Criterion 3 (`code`, respec 1) now names the boundary cases: the last line and the line after it, a file with no final newline, and `#L1` on an empty file. Each case comes with the wrong implementation its test must catch. Criterion 6 (`state`, respec 1) now uses the same rule, with a last-line case and a one-past case. I added the host's line numbering to Unverified assumptions. No other criterion depended on the line count.
- Gap 2 (mechanical). Criterion 13 (respec 1) now requires `tests/acceptance/test_link.py` to assert `os.access(..., os.X_OK)` on `scripts/link.py`. Only the header prose is still checked by review.

I appended a `## Re-spec 1 - 2026-12-13` section. Re-spec mode does not change the earlier search results: no test pins the full `allow.sh` rule set, and `commands/upgrade.md` is the only doc that becomes untrue.

Diagrams: none (the ticket says one component, outside the core control loop).

Open questions: none.

## Lint

`ticket-lint.py --graph ... --spec /home/choin/git/code-factory origin/main <ticket>` printed no errors and one warning: `sibling-overlap` with ENG-223 on `templates/REPO.md`. I left the warning in place. ENG-222's Scope only mentions that the test's scratch `REPO.md` starts from the template. It never edits `templates/REPO.md`, while ENG-223 bumps `stateVersion` there. The two can run in parallel, and spec-gate report 2 came to the same conclusion.

## Overlap

There is no overlap beyond the warning above. ENG-224 depends on ENG-222, as the graph already shows.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-222-link-py-urls.md
risk: standard
questions: 0

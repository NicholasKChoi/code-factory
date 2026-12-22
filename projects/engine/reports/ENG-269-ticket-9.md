# ENG-269 ticket 9 (re-spec 4)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-269-port-code-repo.md

## Summary

ENG-269, "Port code-repo.sh to code-repo.py" (scripts, M7, risk high, about 20 business-logic lines), now depends on ENG-264, ENG-266, ENG-268 and ENG-312. This re-spec fixes the one gap from spec-gate 8: the merge order with ENG-312. The order is already settled. ENG-312 is `integrated` (ARCHIVE.md, commit f04bd5d at origin/main), so it merges first, and this port comes after it.

At the base, ENG-312's `docs/guide.md` "Where state lives" paragraph calls the script "the plugin's `code-repo` script" and gives it no file extension. So the guide does not name `code-repo.sh`, and the existing "no statement names `code-repo.sh`" criterion holds at the end state.

What changed:
- **Depends on:** ENG-312 is added.
- **Scope item 3:** a new bullet names the guide paragraph and the claims it makes:
  - the resolution order (the `code-factory.repo` config first, then the common-dir parent);
  - on failure, empty stdout with git's fatal text on stderr;
  - a non-zero exit.

  The implementer checks those claims against `code-repo.py` and fixes any the port makes untrue. If the paragraph gains a file name for the script, that name is `code-repo.py`. The paragraph's mentions of `init-state.sh` and `checkout.sh` stay; those scripts' own ports change them.
- **Criteria:** a new review-checked criterion (respec 4) covers the guide paragraph.
- **Rework history:** `## Re-spec 4 - 2026-12-22` is appended.

Nothing else changed. The rest of Scope and the criteria stand. No branch work exists.

## Diagrams

None. The ticket keeps its "no diagram required" sentence.

## Graph

TASK-GRAPH.md is not edited; the ticket agent writes only the ticket and its report. The ENG-269 row's Depends-on column should gain ENG-312 when the manager syncs the row. ENG-312 is integrated, so this adds no wait.

## Lint

I ran `code-repo.sh`, then `ticket-lint.py --graph ... --spec /home/choin/git/code-factory origin/main <ticket>`. It reported no errors. Every warning is `sibling-overlap`:
- **New this pass: `docs/guide.md` with ENG-285 and ENG-305.** These can run in parallel. ENG-305 edits the guide's question-bot footer row and bot-control and service blocks, a different section from "Where state lives". ENG-285 names the guide only in a rebase note. ENG-269's guide edit happens only if a statement turns out untrue, which is likely none.
- **The rest:** these are the same as spec-gate 8 assessed. They are single-line call-name edits in shared prompt files, tests and scripts, and they rebase mechanically.

## Self-check

The ticket is `high`, so it skips the item 1-15/17 self-check; spec-gate runs it. I ran the item 2/11/17 searches again over `docs/` and `README.md` at origin/main. The only `code-repo` mention there is `docs/guide.md:157`, which has no `.sh`. The prompt mentions are the same four files Scope already lists.

## Open questions

none

## Overlap

ENG-312 is resolved by the dependency. There is no other new overlap.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-269-port-code-repo.md
risk: high
questions: 0

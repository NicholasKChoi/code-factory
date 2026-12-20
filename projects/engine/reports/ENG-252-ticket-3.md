# ENG-252 ticket report 3 (re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-252-merge-qualify-open-automerge-py.md

Read at origin/main 2489f11. ENG-246 (`state.py`) has no branch tip, so its end state comes from its ticket.

## Summary

ENG-252, "Add merge.sh qualify and merge.sh open (scripts/automerge.py) to decide Auto-merge qualification". Component scripts, Risk high, about 300 business-logic lines, Depends on ENG-246. The criteria cover: the order of the exit checks; the merge-risk read; class order; the `stale-body.sh check` laziness, output parse, and detail rule; `stack`; the pin source per caller; the `<checks>` classes; that exit 3 prints the same line `merge.sh decline` prints, including under the repeat rule; that nothing is merged or readied; `open` listing and its decline-line text; `run`/`decline`/`refresh` unchanged; the manage.md section rewrite with its byte bound; citations still resolving; and the Stale PR body and guide doc sites. Diagram: the existing component flowchart, with its stale-body edge relabelled.

## Spec gaps folded in

1. Decline-line text for `open`: `declines.py` stays unchanged. `automerge.py` reads the line itself: the last `needs-you: #<pr> not auto-merged:` line in `declines.latest`'s read order, printed from `needs-you:` to the right-stripped end. That covers an `HH:MM ` prefix, other leading text, and no prefix. New criterion: a prefixed line and an unprefixed line print the same, and the later of two lines wins.
2. `gate` detail when `stale-body.sh check` fails: the first non-empty stderr line, else the first non-empty stdout line, else a fixed text naming the exit (or that it could not start), stripped to one line. Criterion 4 tests the fallbacks and the multi-line case.
3. Exit order: usage errors, then `maxMergeRisk` (unknown value exits 2; empty or absent exits 4), then `requireChecks` (true/false; absent or empty reads true; anything else exits 2) and the checks-form match, then the state reads. Criterion 1 has a row for each case in both `maxMergeRisk` states.
4. [mechanical] Citations: the end-state section must name the checks condition, the `stale-body` and `stack` conditions, "its conditions", and the Decline line class for a checks exit. Scope lists the citing sites as examples (babysit On GREEN, the Rebases `babysit-start.sh` bullet, Open-PR pass step 3, `scripts/checks-evidence.sh` line 2). New review-read criterion. The pattern search also found the Stale PR body "Auto-merge considering a PR" bullet, which this change makes untrue (the manager no longer runs the check or maps its lines), so it is in Scope. So is the `docs/guide.md` `PR` row's `merge.sh` entry.
5. [mechanical] Usage example dropped. Scope records that no existing test pins the `merge.sh` usage or subcommand list (`test_merge.py` only asserts `usage:` in stderr). The `run`/`decline`/`refresh` criterion says no assertion is edited unless one is found to pin that list.
6. Byte target: the Auto-merge section, from `### Auto-merge` to the next `###` (10,381 bytes at base), must be at most 6,000 bytes. The design target is 4.5 KB. The implementer reports the before and after counts.
7. ENG-250/ENG-252 Head pin overlap: **resolved by dropping the site from ENG-250**, which was smaller than adding a dependency (a dependency would serialize two high tickets). I removed the "Auto-merge Head pin ... check its wording" site from ENG-250's list of untrue statements. Its Out of scope now says Auto-merge text including **Head pin** belongs to ENG-252 and that ENG-250 keeps the **Recorded PR head** label. ENG-252's Scope now owns the Head pin text and checks that its "(Recorded PR head, Batch gate)" cross-reference resolves (criterion 14). ENG-250's file had been rewritten by a concurrent re-spec at 13:39 (it now has `## Re-spec 1`). Both of my edits went into that new version and it still lints clean, but the manager should confirm no later ENG-250 re-spec puts the site back.

## Other cause fixed

`stale-body.sh check` exits 3 for an unsaved item (`open #<n> unsaved`) as well as for a stale body. Today's rule counts unsaved as `gate`, and the old ticket classed every exit 3 as `stale-body`. Scope now parses stdout: an unsaved line gives `gate`, also when a stale-body line is printed too, and otherwise the class is `stale-body`. None of the script's stdout reaches `qualify`'s stdout (spec-gate's note). Criterion 4 covers both. The pin-source criterion now also has spec-gate's suggested row: an `open-pr` exit 124 line `not qualified at <sha>` must give `checks-pending`.

## Lint

`ticket-lint.py --graph ... --spec /home/choin/git/code-factory origin/main` exits 0. Two path errors (`automerge.py` not at base) were fixed by marking those lines as about the new file. Warnings still standing:
- `review-only` on criteria 14 and 15: both cover prose (manage.md, the `docs/guide.md` row, a comment in `checks-evidence.sh`) that no test can run.
- `sibling-overlap` with ENG-247 to ENG-257: these name `commands/manage.md` and `docs/guide.md` (hubFiles in REPO.md, mechanical rebase), `README.md` or `checkpoint.json`/`TASK-GRAPH.md` (cited, not edited), exemplar and test files cited as models (`test_lock.py`, `test_allow_coverage.py`), `scripts/declines.py` (named here only as unchanged and imported), and `scripts/merge.sh` (ENG-257 only cites its header). The edited manage.md passages are different from the siblings' passages: ENG-250 has step 1 and Recorded PR head, ENG-247 steps 2 to 4, ENG-256 the callers, which already depends on this ticket.

## Open questions

none

## Overlap

ENG-250, resolved as above. ENG-256 already depends on ENG-252 and treats the Stale PR body bullet as true after this change, which matches the new Scope.

## Verdict

verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-252-merge-qualify-open-automerge-py.md
risk: high
questions: 0

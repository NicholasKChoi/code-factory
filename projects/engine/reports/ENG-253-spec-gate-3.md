# ENG-253 spec-gate report (3)

Checked at `origin/main`. The Depends-on ENG-246 is a draft with no branch tip yet, so `state.graph` and the `backlog.py` allow rule were read from its ticket and `design/M6.md` Contracts.

## Lint
- Errors: none.
- Path warnings: `FACTORY_DIR/projects/` is a runtime directory, not a repo path. `scripts/backlog.py` is new, and the ticket says so.
- `sibling-overlap` warnings against ENG-247 to ENG-257: the shared files are `commands/manage.md`, `scripts/next.py`, `scripts/run-pass.py`, `docs/guide.md` and the allow tests. The siblings edit other manage.md sections (ENG-249 and ENG-257 list Backlog intake as out of scope). In `next.py` and `run-pass.py`, ENG-253 touches only the `TAG` constant and its one use. These can run in parallel, and a rebase resolves the textual overlap. ENG-258 depends on every sibling.

## Checks
1. **Grounded scope.** Passes. `next.py` has `TAG` at line 107 and its use at line 343. `run-pass.py` has `TAG` at line 151 and its use at line 655. `bot/board.py` has `list` and `get`. The graph has `ticket` and `title` columns. The `Backlog intake` section exists in manage.md. Statements of the match rule exist at `pipelines/discovery.md` step 2, `pipelines/standalone.md` line 30, `agents/discovery.md` line 17 and `pipelines/retro.md` Apply. The count line is at manage.md line 506 only.
2. **Testable criteria.** Passes. The criteria assert printed lines and exit codes. The set-completeness and stale-number rules are not triggered. Existing tag tests (`test_next.py` rows 51 to 95, `test_run_pass.py` rows 333 to 358) are covered by the "keep their assertions" rule.
3. **Open questions.** None.
4. **Invariants.** Named.
5. **Contracts.** Match the `design/M6.md` `scripts/backlog.py` Contracts. The `backlog.py` name and its allow rule are carried by ENG-246 after its re-spec.
6. **Size.** About 230 LOC, under the limit.
8. **Decisions.** The ticket agrees with the design. DQ5 and DQ6 are settled in the ticket.
9. **On merge.** `none`, in the right form.
10. **Risk.** `standard` is right. `scripts/backlog.py` is not in `criticalPaths`.
11. **Docs.** The doc search is stated, and mine found no further stale doc.
12. **Input validation.** Does not apply. The inputs are CLI arguments of 6 or fewer fields.
13. **Correct as written.** The quoted facts match the code. Both readers scan only lines starting `- `, so the start-or-first-line rule changes nothing observable.
14. **Throwaway work.** None. No sibling rewrites the Backlog intake section or `TAG`.
15. **Unverified assumptions.** The permission classifier is listed.
16. **Hotspots.** Not required at `standard`.
17. **Rule exceptions.** None added.

## Notes (non-blocking)
- Criterion 7, first half: a multi-line bullet whose second line holds a tag already counts as untagged at the base, since both readers iterate lines. It is a regression guard and cannot fail unless the implementer feeds joined bullets to `tag()`. The "existing rows unchanged" half is the real check.
- Unspecified edge: a non-zero exit from the `board.py list` or `get` subprocess. The ticket's "unreadable state file" exit-2 rule plausibly covers it, so an implementer should exit 2 with nothing on stdout.

## Verdict
verdict: READY

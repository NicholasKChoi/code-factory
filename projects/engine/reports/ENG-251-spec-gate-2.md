# ENG-251 spec gate (round 2)

Read at `origin/main`. `scripts/state.py` does not exist there yet; its contract was read from ENG-246 (a declared dependency), which matches the names ENG-251 uses (`graph`, `update_checkpoint`, `StateError`, `mdtable.TableError`; `TableError` exists in `scripts/mdtable.py`).

Lint: no errors. Warnings judged: the sibling-overlap warnings are all on `commands/manage.md`, `docs/guide.md`, and other shared files. ENG-249, ENG-254 and ENG-256 explicitly put Rebases out of their Scope, and ENG-257 and ENG-258 depend on ENG-251, so the edits fall in different sections. The `review-only` and `code-search` warnings (criteria 6 and 7) are on manage.md prose and header-comment wording, which no test can run, so they are acceptable.

## Checks passed

- Grounding: `rebase.sh` exit paths, `stop()`, `cleanup`, and the `trap 'exit 1' INT TERM` path exist as described. `test_rebase.py` has `RebaseCase`, `RebaseTest`, and `ForkTest`. `test_allow_coverage.py` line 163 collects the `rebase.sh` call shape.
- Mapping table matches `design/M6.md` `scripts/rebase.sh` (changed), cell for cell. Contracts match ENG-246.
- Open questions: none. Risk `high` is right: it is a force-push script and a checkpoint write.
- Hotspots: the head write after the push, the partial-push case, the write-failure path that leaves the exit code and `action:` line unchanged, byte-identical output without `--caller`, and `action:` after `cleanup:` and on a signal each have a failing test named. Nothing is left to reviewer reading except manage.md prose, whose decision lives in the script.
- Existing tests: nothing in `tests/` other than `test_rebase.py` and `test_allow_coverage.py` depends on the `rebase.sh` output or the Rebases wording, so no further test is affected.

## Notes

- The EXIT trap is installed after argument validation today. For usage errors after `--caller` is parsed to print `action: needs-you`, the implementer has to install the action-printing trap earlier. Criterion 2 covers it with a test, so this is not a gap.
- `commands/manage.md` Babysitting step ("after its last record of tips (the script's `pushed` lines ...)") sits inside Rebases and needs rewording once the script records heads. Scope "all of it" covers it.
- `rebase.sh` can no longer be used with `--caller` and any other form unnoticed. Gap 2 below fixes that.

## Spec gaps

- Docs (Scope, "Docs and comments the change makes untrue") - `commands/manage.md` **Recorded PR head** paragraph (about line 1814, outside Rebases) still says to write the head "after each rebase of the PR's branch (Rebases: each tip `rebase.sh` prints, and each tip the rebase agent reports)". It becomes untrue because the script now records the printed tips. It is not in the ticket's search results, and Scope limits the manage.md edit to Rebases. An implementer following Scope literally leaves it stale. - Add that paragraph to Scope as a second `commands/manage.md` site, and state that the `rebase.sh` tips are removed from its list, leaving the tips the rebase agent reports. Its sentence "`merge.sh refresh` (`run` step 0.5) writes it itself" should also name `rebase.sh --caller`. [mechanical]
- Scope, `--caller` behind - the table maps `behind` to `resync <branch>` and `rebase-agent one-pr <branch>` "(the one child)", but `--caller behind` is not tied to the fork form or to a single child. With a hex `<old-tip>`, or with several children, `<branch>` is undefined and the implementer must guess (first child, last child, or a usage error). - Add to Scope which inputs `--caller behind` accepts (for example, a usage error unless the call is the fork form with one child, or `<branch>` is the first child), plus a test row for that case.
- Scope and criterion 4, head record - only an empty `pr` cell is named. The graph `pr` cell can hold other non-PR text (`babysit-start.sh` expects a bare number), and writing `openPRs.<text>.headSha` would corrupt `checkpoint.json` keys. An implementer guesses whether a non-numeric cell counts as "no PR". - State that a `pr` cell that is not a bare PR number (digits only) is treated like an empty cell (stderr line, no write), and add it to the no-write test row.

## Verdict
verdict: NEEDS_SPEC
gaps: 3 owner=0 mechanical=1

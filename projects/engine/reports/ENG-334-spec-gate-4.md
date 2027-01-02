# ENG-334 spec gate (4)

Read at `origin/main`. ENG-330 and ENG-331 are not integrated, so `ghapi.pages`, `trust.py`, and the ghstub additions are not at the base. I took their shape from design M8 C1/C2. Lint gave one warning, `review-only` on criterion 8. That criterion covers prose in `agents/retro.md` and a script header, which no test can run, so review-confirmation stands.

The one gap in spec-gate-2 (assertions on the `pr-comments` source content) is closed. Scope and criterion 7 now name it and the example test.

Checked and fine:
- **Grounding.** Every named file exists at the base: `pr-comments.py`, `agents/retro.md` source 3, the `retro-gather.py` header row, `models/pr-comments.json`, `test_pr_comments_model.py`, and `test_retro_gather.py`. `RetroCase.setUp` copies the fixed script list the ticket describes. `test_retro_gather_model.py` uses the real plugin root, so it needs no copy-list change.
- **Content assertions.** Only `test_union_of_graph_and_merged_prs_each_fetched_once` asserts the fake's echoed object text. The stub test is unaffected.
- **Failure cases.** `gather-failed-gh`, `FailureTest`, and the model's `input_gather_failed_gh` fail at `ghapi.list_prs` in `collect_pr_comments`, before `pr-comments.py` runs. Their expected text (`BOOM`, `exit=[13]`) does not depend on the new exit code.
- **Contracts.** The output keys, exit codes, and the `untrusted` line match design M8 C2.
- **Risk.** `standard` is right. No `criticalPaths` symbol is touched.
- **Other items.** Dependencies, Invariants, On merge, Diagrams, and the lack of throwaway overlap are fine. ENG-336 depends on this ticket and does not rewrite its code.

Notes (non-blocking):
- The `retro-gather` fake `gh` echoes an object for every `repos/*` argument. The reviews and issue-comments endpoints, and any permission call `Trust` makes, also need list or permission answers. Use an author association `Trust` accepts without a call where possible.
- The ghstub wording ("only for what ENG-330 did not add") depends on ENG-330, which is still `needs_spec`. Re-check it if ENG-330's ghstub additions change.

## Verdict
verdict: READY

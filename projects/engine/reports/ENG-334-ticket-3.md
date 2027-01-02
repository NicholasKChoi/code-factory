# ENG-334 ticket report (re-spec 1)

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-334-pr-comments-trusted-authors.md`

Fixed the one `[mechanical]` gap from spec-gate-2.

- **Scope, `test_retro_gather.py` rule.** It now also covers assertions on the content of the `pr-comments` source. Those are rewritten to the lines the new script prints for the fake's list answers. The named example is `test_union_of_graph_and_merged_prs_each_fetched_once`, which today finds the fake's echoed object text in the source. The fake's answers must carry an author `Trust` accepts wherever a test expects a line.
- **Criterion 7.** Tagged `(respec 1)`. It now requires the source-content assertions to match what the real script prints.
- **Pattern search.** I searched `test_retro_gather.py` for other assertions on the source content. Only that one test asserts content taken from the fake's echo. The stub test `test_a_pr_comments_py_alone_runs_and_its_output_is_the_source` stubs `pr-comments.py`, so it is unaffected.
- **History.** Appended `## Re-spec 1`.
- **Lint.** It printed one warning, `review-only` on criterion 8. That criterion covers prose in `agents/retro.md` and a script header, which no test can run, so it stands.
- **Tooling.** I did not re-run the findings' re-exploration, since mechanical gaps skip it. I did not read the ENG-330 ghstub changes.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-334-pr-comments-trusted-authors.md
risk: standard
questions: 0

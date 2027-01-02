# ENG-334 spec gate

Read at `origin/main`. ENG-330 and ENG-331 are not integrated, so `ghapi.pages`, `trust.py`, and the ghstub additions are not in the base. I took their shape from the ENG-330 ticket and design C1/C2. Lint gave one warning, `review-only` on criterion 8. That is prose in `agents/retro.md` and a script header, which no test can run, so it stays review-confirmed.

Checked and fine:
- **Scope grounding.** `scripts/pr-comments.py`, `agents/retro.md` source 3, the `retro-gather.py` header row, `models/pr-comments.json`, `test_pr_comments_model.py`, and `test_retro_gather.py` all exist at the base.
- **Quoted details.** The ticket's "today" claims match the base: exits `[0,1,7]`, 127 for a missing gh, the keys and key order, and `retro-gather.py` treating any non-zero exit as failed.
- **Retro-gather failure cases.** `gather-failed-gh` and `test_a_failed_source_leaves_the_others_complete` fail at `ghapi.list_prs`, before `pr-comments.py` runs. They do not depend on the new exit code.
- **Other checks.** Risk `standard` is right, because no `criticalPaths` symbol is touched. The Depends-on list, Invariants, On merge, and Diagrams are fine. There is no throwaway overlap with ENG-336.

Notes (non-blocking):
- The `retro-gather` fake `gh` answers every `repos/*` argument the same way, so `pulls/<n>/reviews` and `issues/<n>/comments` also need list answers. Criterion 7's "comment endpoints" covers them, but the implementer should apply it to all three.
- "Extend ghstub only for what ENG-330 did not add" depends on ENG-330, which is still `needs_spec`. If its ghstub additions change, this wording needs a re-check.

## Spec gaps

- Scope, `test_retro_gather.py` rule - `test_union_of_graph_and_merged_prs_each_fetched_once` asserts `'{"endpoint": "repos/owner/name/pulls/20/comments"}'` is in the `pr-comments` source, which is the fake gh's object answer echoed through the old `--jq` pipeline. With list answers and the new script, that text never appears, and the criterion only covers assertions on the endpoints fetched. The implementer must guess what this assertion becomes. `comment_fetches` (`endswith("/comments")`) is also the helper the rule's "page-parameter form" note affects. Fix: add to the rule that any assertion on the content of the `pr-comments` source is rewritten to the lines the new script prints for the fake's list answers, naming that test. The fix is adding a site to Scope's list and a criterion for a case Scope already covers. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=1

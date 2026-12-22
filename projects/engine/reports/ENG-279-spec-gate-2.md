# ENG-279 spec-gate report 2

Read at `origin/main` (c4a1099). ticket-lint exited 0: sibling-overlap warnings only, plus one review-only warning on line 74.

## Notes

- **Sibling overlaps.** Most are hub files (`commands/manage.md`, `commands/upgrade.md`, `commands/init.md`), which conflict mechanically. ENG-278, ENG-277 and ENG-273 overlap on real content, so state an order or say why they can run in parallel:
  - ENG-278 names `scripts/pr.sh` and `next.sh` in its Scope.
  - ENG-277 names `next.py`, `next.sh` and `test_merge_message.py`.
  - ENG-273 names `rebases.py`, `test_allow.py` and `test_checkout.py`.
- **Stale docs.** The base grep for `pr.sh` finds these hits outside the frozen migration scripts, and all are covered by Scope:
  - `agents/rebase.md`, `agents/tech-lead.md`
  - `commands/init.md`, `commands/manage.md`, `commands/upgrade.md`
  - `references/manage/prs.md`
  - `scripts/rebases.py` (module docstring), `scripts/stale-body.sh` (header)
  - `test_allow.py:116`, `test_checkout.py:2086`, `test_pr.py:13`
  - `test_python_allow_rules_migration.py` names `pr.sh` in rule strings that belong to the frozen migration. Leave it alone, and say so in Scope.
- Risk `standard` is consistent: `pr.sh` is not in `criticalPaths`.
- The `create`-is-the-only-PR-opener invariant is covered by the `--draft` gh-log test.

## Spec gaps

- Context / Scope 2 / Depends on - The ticket says "the base already holds the end state of ENG-270 (`next.sh` retired, `pr.sh` calling `next.py`)" and that "the base has `next.py` only". At `origin/main`, ENG-270 is `needs_spec` with no branch, and `scripts/next.sh` still exists. `scripts/pr.sh` line 239 still runs `bash "$here/next.sh"` and prints `unsaved (next.sh exit <c>)`. `scripts/next.py` exists, but its docstring says callers run it through `next.sh`. An implementer would not know whether the live `.sh` the model runs prints `next.sh`, and the `.py` spelling rule would be wrong until ENG-270 lands. There is no dependency branch tip to read either. Fix: either gate ENG-279 on ENG-270 being integrated and re-verify the Context and Scope 2 claims against the integrated base, or reword the Context to say "once ENG-270 lands", and remove the "base has `next.py` only" claim.
- Acceptance criteria 11 (line 74) - "`origin.commit` is the PR's base tip" is met only by reviewer reading ("review checks the base"). The checker only proves the commit holds `origin.path`. Proposed fix: a test or checker assertion that `origin.commit` is an ancestor of the PR's base. If that cannot be tested, state that the criterion is a reviewer check and let the test cover only "holds `scripts/pr.sh`". [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 2 owner=0 mechanical=1

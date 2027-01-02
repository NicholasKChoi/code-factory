# ENG-330 review 8

- Branch: eng-330-trust-rule-issue-readers, tip d66c60ecd57ab20dc42676e54c80f0e02228160f (the same tip review-6 bounced).
- Base: origin/main. Mode: this rerun follows my own bounce, and the rework changed only a report. So I checked only that the Required fix landed verbatim and that nothing else changed.
- I made no scratch checkout, because the tip did not change and no code needed reading again. I ran the mutation-record check read-only against the task checkout at /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-330-trust-rule-issue-readers. HEAD there is d66c60ec and the working tree is clean.

## Blocking findings

None.

## Required fix from review-6

- tests/acceptance/test_trust.py:109: landed verbatim. implementer-7's Mutation checks hold `| claim tests/acceptance/test_trust.py:109 a failing listing raises | T listing GhError swallowed (found = []) | tests/acceptance/test_trust.py:111 |`. Line 111 is the `with self.assertRaises(ghapi.GhError):` assertion that checks this claim. The recorded failure is `AssertionError: GhError not raised`, the test's own check, not a setup error. The break ran at d66c60ec.
- Nothing else changed. The tip is still d66c60ec, the rework made no commit, and the rest of implementer-7's table is carried over from implementer-5 at the same tip and hash.

## Mutation record check

- `mutation-items.py check <task checkout> origin/main ENG-330-implementer-5.md ENG-330-implementer-7.md`: exit 0, no lines printed. Every item has an item row, and the newest report's hash is current. No acceptance-test report of ENG-330 exists, so I used neither `--skip-hash` nor `--skip-item`.

## Acceptance criteria

Criteria 1 to 15: pass. None is tagged `(rework N)` or `(respec N)`, and the code and tests did not change since review-6, so each verdict and its evidence in ENG-330-review-6.md stands.

## Invariants touched

Unchanged from review-6. Rules agree across agents: holds. Merging stays gated: holds. Plugin paths stay portable: holds. State upgrades are never skipped: not touched.

## Bot reconciliation

- REPO.md has no `reviewBot` block, so no bot ran.

## Non-blocking notes

- The review-6 notes stand: `ghapi.list_open_issues` has no production callers left, the wording of `uncovered`'s left-out count, the watermark race in agents/discovery.md, and `shlex.quote` on the plugin path in run-pass.py.

## Coverage

- Reviewed: implementer-7's Mutation checks and its Required-fix record, and tests/acceptance/test_trust.py:105-112 at the tip. Everything else was covered in review-6 at this same tip.
- Lint was not run again: no code changed since review-6 ran it clean at this tip.
- UI inspection: not run. There is no browser UI and `commands.preview` is empty.
- I ran no acceptance tests.

## Verdict
verdict: APPROVE
tip: d66c60ecd57ab20dc42676e54c80f0e02228160f

# PR 57 babysitter tick 1

Verdict: **ESCALATE**

PR: NicholasKChoi/code-factory #57, branch `eng-026-gitattributes-changelog-union`, draft, open.
Head SHA: `b04e26037c8430dc3878461f48e7d534c2a58dff` (matches expected).
Rerun tally: none (no reruns made).

## Failing check

- Job: `check` / step "Acceptance tests", run 43773629253
  (https://github.com/NicholasKChoi/code-factory/actions/runs/43773629253/job/132994819119)
- Test: `tests/acceptance/test_checkout.py`, `InstallDocsTest.test_changelog_unreleased_mentions_checkout_sh`
  (line 1577 in the CI log) asserts `"scripts/checkout.sh"` is in the Unreleased section.
- Also failing: `ScratchDocsTest.test_changelog_unreleased_mentions_scratch_and_clean`
  (line 1548), same root cause. Result: 234 tests, failures=2, expected failures=1.

## Signature and cause

Both tests extract the Unreleased section with
`text.split("## Unreleased")[1].split("\n## ")[0]`. The new bullet added by this PR to `CHANGELOG.md`
line 3 contains the literal text `## Unreleased` (inside backticks: "...add a bullet under `## Unreleased`...").
The first split therefore cuts the file at that bullet, and the extracted "section" is only the
first ~103 characters of the file's Unreleased area:

```
'\n\n- A root `.gitattributes` sets `CHANGELOG.md merge=union`, so branches that each add a bullet under `'
```

Replaying the extraction on the head's `CHANGELOG.md` gives length 103 and `'scripts/checkout.sh' in u == False`,
which reproduces the CI failure exactly. The rest of the Unreleased section (which does contain
`scripts/checkout.sh` and the scratch/clean text) is never searched.

The defect is tied to the diff: the bullet text added by this PR breaks the test's section parser.
It is not flake or infra. The CI failure is deterministic.

## Classification

Scoped code defect tied to the diff, not mechanical. The fix is a content or test edit (reword the
new bullet so it does not contain `## Unreleased`, or change how the test finds the section). Both
are logic or test-assertion edits, so the babysitter does not apply them. Note that the repo's
`.gitattributes` bullet is the only `## Unreleased` mention added by this PR; the other Unreleased
bullets do not contain it.

## Suggested owner action

Reword the bullet in `CHANGELOG.md` (for example, "under the Unreleased heading") so the literal
`## Unreleased` string is gone, or make the test split on `\n## Unreleased\n`. Either change is an
implementer-level edit. No mechanical fix was attempted, and no scratch checkout was created.

Remaining checks: none in the failed run other than the two above. Head SHA unchanged since the run.

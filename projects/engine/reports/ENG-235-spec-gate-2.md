# ENG-235 spec-gate

Checked at origin/main. The base step 1 quote matches `agents/babysitter.md`: "Not open, not a draft, or a head SHA different from the expected one: report it and stop."

## Notes

- Lint raised one warning, `review-only` on criterion 1. The ticket is a prose-only Bug on an agent prompt that no test can run, so a reviewer-confirmed criterion is allowed. The warning is not a gap.
- The scope and criteria stay behavioral. They name no function, count, or dictated wording.
- No exception clause is added, so item 17 does not apply.
- The only other "draft" statements in `agents/babysitter.md` are the frontmatter description ("one open draft PR") and "never un-drafts". Both agree with the rewording.
- `docs/guide.md` describes the babysitter as classifying a red CI run, which stays true.
- Unverified assumptions lists the haiku-model reading, which is the only external behavior.
- There is no open question and no dependency.

## Verdict
verdict: READY

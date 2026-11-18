# ENG-087 review 8 (delta, text-only rework)

Branch eng-087-implementer-runs-own-acceptance-specs, tip 29a8f3b7d74aeaa0f813834ca1b80a85036cbf04, checked against bounced tip 7a7a94b.

## Verdict: APPROVE

The diff since 7a7a94b is three one-hunk text edits, and nothing else changed.

## Required fixes (review-6)
1. references/common.md:134-135: "because a criterion names it" is gone. The text now reads "added or edited:", which matches agents/implementer.md:77-78. Landed verbatim.
2. commands/manage.md:603-605: the reason now reads "acceptance-test covers the criteria they leave uncovered and reruns them with the touched component's existing specs, so a skipped one leaves those unverified." Landed verbatim. The never-skip rule and the "Launch it on those specs" sentence are unchanged.
3. agents/acceptance-test.md:53: now reads "Cover exactly, leaving out what the spec files in Load item 4 already cover:". Landed verbatim. The numbered items are unchanged.

## Consistency (common.md, manage.md, implementer.md, acceptance-test.md)
- common.md and implementer.md both say "added or edited", with no criterion qualifier.
- The manage.md reason matches the acceptance-test.md Run section (the diff's specs plus the touched component's existing tests). It no longer claims a full-suite run, so it does not conflict with the Out of scope line at acceptance-test.md:63 ("full-suite runs").
- acceptance-test.md Write now agrees with Load item 4.
- I found no new contradiction.

## Non-blocking
- commands/manage.md:604-605: the second replaced line is very long (~140 columns) because the replacement was applied verbatim. Rewrap it on the next pass, along with the other wrap notes in review-6.
- common.md:134-135: the first line is now short and the next is ragged. This is cosmetic.

## Coverage
I read the full delta and the surrounding text of the three files. I did not re-review the rest of the branch (delta mode). I ran no lint, because the change is prose only and no script changed.

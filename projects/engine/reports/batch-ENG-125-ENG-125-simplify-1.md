# ENG-125 simplify report

Loaded common.md, LESSONS.md, and the styleSources list. Invoked /simplify via the Skill tool on branch eng-125-mutation-checks-in-scratch-checkout (diff HEAD~1..HEAD, prose only).

I read the diff myself instead of launching the four review agents. The only finding was reuse/simplification: the five mutation-scratch steps were copied word for word into agents/implementer.md and agents/acceptance-test.md.

Fix: the steps now live once in references/common.md (Tests section). Each agent keeps a one-line pointer. The blocked-verdict difference (`blocked` for the implementer, BLOCKER for acceptance-test) is stated in the common.md step 3. The report-format bullets in each agent are unchanged. The CHANGELOG entry still matches the branch.

Nothing was skipped. No tests were run because the change is prose only. Nothing was pushed.

simplify-proof: eng-125-mutation-checks-in-scratch-checkout commit 413a26677cf1cbf101e09c403ddaba6ec7cc8f52

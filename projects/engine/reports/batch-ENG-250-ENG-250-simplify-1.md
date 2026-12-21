# Batch gate simplify: ENG-250

Loaded common.md, styleSources (CLAUDE.md, references/common.md, commands/upgrade.md), and LESSONS.md. Invoked /simplify on the checkout eng-250-batch-py-batch-gate-step-1 (diff HEAD~2..HEAD: scripts/batch.py, tests/acceptance/test_batch.py, manage.md, tech-lead.md, upgrade.md, guide.md). I did not launch the skill's four review agents. I read scripts/batch.py in full for reuse, simplification, efficiency, and altitude. I found nothing worth changing: the header contract is stated once, the helpers each have several callers, and git is probed once per task through a cache. The one small duplication is the rev-parse probe in `pre_call`, and a helper for it would not be shorter, so I left it. test_batch.py: 13 tests, OK. No commit; the tree is clean.

- simplify-proof: eng-250-batch-py-batch-gate-step-1 no-change /simplify reviewed the batch.py diff for reuse, simplification, efficiency, and altitude, and found nothing to trim.

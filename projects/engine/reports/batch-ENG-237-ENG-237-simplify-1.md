# Simplify: batch ENG-237-ENG-237

Ran /simplify (4 cleanup agents: reuse, simplification, efficiency, altitude) on eng-237-rebase-conflicting-milestone-prs.

Applied (tests/acceptance/test_rebase.py): the milestone loop now runs only where the outcome depends on the milestone (the success cases and the conflict case). The two-rows and stacked-PR tests drop the loop, since the script no longer reads the milestone there. 24 tests in test_rebase.py pass.

Skipped: wrapping the remaining milestone loops in a helper (only the two cases remain, so little would be saved). Manage.md line reflow and README wording unification: prose touching rule sentences, left alone. The merge.sh `milestone none` check belongs to a different feature (refresh), not changed.

simplify-proof: eng-237-rebase-conflicting-milestone-prs commit 0f98626728c8a4c94e5bdf870930e947118a6548

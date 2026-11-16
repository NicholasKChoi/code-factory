# PR 92 rebase

Branch eng-045-agent-task-sync-own-commit-check rebased onto origin/main (a83cad3), fork point 4e8a59d.
Force-pushed with lease. PR base stays main. Nothing merged. No stack, so no footer change.

New head: b33fc99 (was 63a5156). Own commits: 2 (59eaeff, b33fc99), verified by git log origin/main..HEAD.

Conflict: commands/manage.md, one hunk in the checkout.sh task sync paragraph (about line 770).
Main added text on the exit 4 causes (local rewrite, or an earlier call that stopped before reconciling);
the branch replaced the pre-call record definition with a pointer to references/common.md Checkouts.
Resolution keeps both: main's cause text, then the branch's shortened pre-call record sentence.
CHANGELOG.md auto-merged. No builds or tests run; CI validates.

GitHub's headRefOid read 63a5156 right after the push (probably lag); the push output showed b33fc99.

# Simplify batch ENG-051, ENG-060 (ENG-061 skipped, low risk)

Loaded common.md, LESSONS.md (destructive-check fail-closed rule, scripts/migrations only), style sources.

- eng-051-auto-upgrade-state-in-manager-pass: no change, tip 7056786. Reviewed the diff (manage.md auto-upgrade, upgrade-plan.sh, migration 007, allow.sh, template); no further trim worth making. Unit tests: 71 ok (18 skipped, discord.py). bash -n ok.
- eng-060-batch-gate-recheck-simplify-rewrite: new tip a5c97f5 (was 01c52cd). Rewrapped an overlong line in agents/tech-lead.md; shortened the human-stop parenthetical in manage.md Batch gate step 4, which repeated what step 2 and the opening of step 4 already say. Unit tests: 71 ok. Prose only.

Nothing pushed.

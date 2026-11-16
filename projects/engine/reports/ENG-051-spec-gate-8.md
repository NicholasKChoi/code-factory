# ENG-051 spec gate 8

Verdict: READY

I read the ticket after Re-spec 7 and checked it against gate 7's two gaps. I also spot-checked the base (`origin/main` at ba7f9db) for the files and behaviors the ticket quotes. The first two items below are re-read in the ticket text. The rest were checked against the base files.

## Gate 7 gaps

1. Denial wording: closed. Scope 1 (Plan) and Scope 9 now split two cases. A denied `upgrade-plan.sh` or `state-version.sh` names plain `allow.sh`. A denied `.sh` migration names the migration file and sends the owner to `/code-factory:upgrade` in a normal shell, because no allow command cures it.
2. Allow-rules criterion: closed. The "no rule for migrations; an acceptance case asserts none" clause is gone. The criterion now asks only for the two added rules, the header's "Always allowed" list, and a test on the `test_checks_evidence.py` pattern.

## Checked at the base

- `scripts/allow.sh` base rule group lists neither `state-version.sh` nor an `upgrade-plan.sh`, and its header's "Always allowed" list matches what Scope 9 says to extend. Grounded.
- `scripts/state-version.sh` matches Scope 8: the `head -5 | grep 'required: yes'` rule, the `current <n> target <m>` first line, and exit 0 / 1 / 2 are as quoted. Pending lines are `<realpath> required|optional`.
- `scripts/lock.sh` matches Context: per-project locks, `status` with no argument, a lease-based live check, and a re-acquire that only updates the mode. A drive pass's release is left to the loop (`CODE_FACTORY_DRIVE_PASS`).
- `commands/upgrade.md` matches the ticket's quotes: the "A drive pass never runs it" sentence, step 1's live-lock refusal, step 2, and step 3's `git -C "$FACTORY_DIR" add -A`. The "Writing a migration" section has no `unattended:` header today, so Scope 3 adds it.
- `commands/manage.md` Load state has the required-blocks / optional-nags text the ticket replaces.
- `templates/REPO.md` has `stateVersion: 6` and no `upgrade:` block. `migrations/` ends at 006, so 007 is free.
- The Risk `high` call stands: it touches state migration, locking, and `allow.sh` permission rules.

## Notes (non-blocking)

- Scope 7 does not list the allow-rule test, though the criterion requires it. The criterion is explicit enough for an implementer.
- Gate 6's optional note stands. Unverified assumptions is `none`, but a headless pass sees a denied Bash call as an actionable tool error. The ticket treats the denial as a stop, so this is a low risk.
- The base moved after the ticket's branch point (#105, #106 touched `commands/manage.md`). Rebase conflicts in manage.md are possible but are not a spec gap.
- Type Chore with Milestone none is flagged in the ticket already and was not flagged here, as instructed.

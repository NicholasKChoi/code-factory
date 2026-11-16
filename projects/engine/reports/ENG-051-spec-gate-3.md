# ENG-051 spec gate 3

Verdict: NEEDS_SPEC

Read at origin/main: commands/manage.md, commands/upgrade.md, scripts/lock.sh, scripts/state-version.sh, templates/REPO.md, migrations/, tests/acceptance. Type Chore with Milestone none is not flagged, as instructed.

## Gaps

1. **Scope 1 / Fallback, criteria 3 and 7, diagram - the lock is never released on the new blocked path** - Today `blocked: state upgrade required` and the "tell the user to run `/code-factory:upgrade`" stop happen before the lock is taken. After this change the same stop happens after the lock is acquired (the fallback after a stop, a repo-guard skip, or a failed unattended migration). The ticket only releases the lock for `next`'s "No active milestone" stop. `commands/upgrade.md` step 1 (kept by Scope 3) refuses to run under a live manager lock whose `repo` is this repo. So an interactive pass that falls back to "run `/code-factory:upgrade`" and ends holding its lock sends the owner to a command that refuses until the lease lapses. An implementer would guess whether to release. Proposed fix: add to Scope 1 Fallback, to the criteria, and to the diagram (C2 to X edge): a pass that ends on the fallback with `required` left runs `$L release $PROJECT_DIR` before it ends `blocked: state upgrade required` (a drive-loop pass leaves the release to the loop, as lock.sh does). The same rule applies to the repo-guard skip and the exit 3 stop. Add the criterion: after such a stop `lock.sh status` shows no lock for this project (from a non-drive-loop session).

## Checked and fine

- Grounded scope: manage.md Load state, Manager lock, Mode: next ("No active milestone: take no lock"), Commits read-only note, and Legacy handoff paragraph exist. upgrade.md has the quoted header sentence, step 1 refusal, step 2, step 3 `add -A`, and Writing a migration. lock.sh acquire/status output carries `project`, `slug`, `repo`, `mode`, `phase`. state-version.sh matches `required: yes` in the first five lines only, so an `unattended:` header does not disturb it.
- Existing tests: the template-version test compares against the highest migration number (no hardcoded 6) and the 005 assertions use `stateVersion: 4`. The test_checkout.py and 005 `/code-factory:upgrade` stderr assertions are unaffected. No test reads manage.md, upgrade.md, README, or guide text. The CHANGELOG test only needs a `005` mention in Unreleased.
- No other open ticket (ENG-050, 054, 056) touches manage.md Load state or upgrade.md. No throwaway overlap.
- Invariants, On merge `none`, Open questions `none`, and the validation rule (no new input structure) are fine. Risk high is at least as strong as needed. The 007 test is a rule ("one below 007's number"), not a pinned number. The new `lock.sh status` repo-guard dependency is verified against the code, so Unverified assumptions `none` holds.

## Notes

- The state dir is committed from a pass that may run under the sandbox. Step 3 and 005's exit 3 already cover the blocked case, so nothing to add.
- Criterion 1 "a message naming the version reached" holds because step 3's message is `upgrade state to v<n>`. Keep it by pointing at step 3 and not restating the message.

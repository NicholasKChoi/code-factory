# ENG-028 spec gate 2

Verdict: READY

Gate 1's gap (Scope said Actions plus other CI configs, while the criterion said to match the Actions-only `babysit` default) is closed. Scope and criterion 4 now both use one Actions-only definition stated once in init.md. I confirmed the `babysit` bullet at origin/main `commands/init.md` lines 75-76 is Actions-only, and the `autoMerge` bullet is at lines 77-78. The Confirm section (line 125) prints each value with its source. `requireChecks` appears only in `templates/REPO.md:77` and `commands/manage.md:797`. `scripts/ci-wait.sh` header states that no checks means a non-zero exit. The other checks pass: Risk low, no migration, Unverified assumptions none, Invariants named, size about 10 lines.

## Notes (non-blocking)

- Actions-only detection will warn on a repo whose checks come from another CI (CircleCI posts GitHub checks). The warning text should say "no GitHub Actions workflows found", not "no CI". The owner is asked rather than overridden, so the cost is small, and this is the owner's chosen definition.
- Say that REPO.md keeps `requireChecks: true` (the template default) until the owner answers in the Confirm reply.

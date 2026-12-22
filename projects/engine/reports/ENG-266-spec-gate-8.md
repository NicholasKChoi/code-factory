# ENG-266 spec gate (report 8)

Read at origin/main (ENG-265 integrated). `code-repo.sh` and `ticket-lint.py` printed no errors or warnings (rc 0).

## Re-spec 2 check

- The failed-release end waits `CODE_FACTORY_LOCK_LEASE` seconds after stopping the renewer, then writes the request. This is a tested rule. Criterion 5 reads the lock state at the moment the request appears (`manager=held` fails it), so it fails if the wait is dropped. It also fails if a failed `release` stops the end path. It requires that a successful `release` writes with no wait.
- A lapsed lease is what `lock` treats as free: `lock.sh` ties liveness to `CODE_FACTORY_LOCK_LEASE` (default 60). Waiting one full lease after the last renewal is enough, so the bot's restart does not meet `HELD drive`.
- The wait is local to the end path. It does not touch the bot or `--from-answer` handling, so no other statement of a rule needs editing (item 17: no exception clause added).
- Re-spec 1 items are unchanged and still hold, as in report 4. The preflight is before `code-repo.sh`. Every check path is under the absolute `plugin_root`. The restart resolves its argv and has a failure branch. Each hotspot has a failing-test criterion: release failure (5), restart failure (9), no downgrade of a full request (4), no lock or request at the preflight (1), per-session hooks (11), per-call lock resolution (7).

## Notes

- The implementer should read `CODE_FACTORY_LOCK_LEASE` the way `lock` does (a positive integer, else 60), so a bad value waits the same time `lock` assumes.
- The preflight must test `plugin.py` before it asks `plugin.py` to resolve `lock` and the guards.
- The criterion 10 test needs a guard against restart recursion.

## Verdict
verdict: READY

# Batch ENG-289 / ENG-293 simplify 4

## Restore
- eng-293-port-discovery was stacked on eng-289-port-lock. Ran `git rebase --onto origin/main eng-289-port-lock eng-293-port-discovery` in its checkout. It succeeded: the branch now has 4 commits on top of origin/main (87df98d6), tip e2ec5dd5. merge-base with origin/main is 87df98d6, so it is no longer stacked on eng-289.

## Skipped trims
- eng-293-port-discovery: skip, as the manager directed. It was rebased onto origin/main only.

## Trim eng-289-port-lock
- `/simplify` was invoked with the Skill tool. The Agent tool was unavailable, so it ran as a single-pass inline review, not the 4-agent fan-out.
- I reviewed the diff of scripts/lock.py against origin/main. Nothing was worth changing:
  - `Locks.__init__` parses `CODE_FACTORY_LOCK_LEASE` separately from `positive_int`. The two differ in exit code (1 against 2) and in accepted values, and the old script's behavior is pinned by tests. Merging them would change behavior, so I skipped it.
  - The other helpers each have more than one call site.
- No commit was made. The tip stays 5b88453.
- No unit tests were run, because nothing changed.

simplify-proof: eng-289-port-lock no-change /simplify ran a single-pass inline review (Agent tool unavailable) of eng-289-port-lock's lock.py diff and found nothing to change without altering behavior.

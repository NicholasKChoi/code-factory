# ENG-289 research 4 (depth frame)

**Question**: When ENG-289 deletes scripts/lock.sh, should the manager replace it with scripts/lock.py in REPO.md criticalPaths after merge?

**Options**
- A - On merge, manager edits REPO.md criticalPaths: scripts/lock.sh -> scripts/lock.py - keeps lock code under the critical-path review rules, one line of state edit after merge - none known.
- B - Owner names which paths apply (drop it, or add more such as the test) - more control, costs an owner reply and blocks the re-spec.

**Recommendation**: A. It keeps the protection the entry exists for, and the ticket's On merge field already carries the manager's state-file edit. No flaw seen at frame depth. The caller's note says the manager applies it, so the REPO.md format is unchanged and no migration applies (unverified: nothing read beyond the source).

**Unknowns**: whether other criticalPaths entries name .sh files this milestone's other port tickets also delete (not checked at frame depth).

**Sources**: projects/engine/reports/ENG-289-spec-gate-2.md (fourth gap in Spec gaps); decided.sh output for ENG-289 (design M7: ports keep every quirk; lock races stay in test_lock.py).

**Board item** (ready to file)

```
$B add
## Q?: Keep lock-script protection after the rewrite? Yes: the new lock.py replaces lock.sh on the critical-path list
kind: decision
blocks: ENG-289
options: A) Swap lock.sh for lock.py on the critical-path list after merge: same extra review care, no new work | B) Drop it or list other files: you name them, and the ticket waits on your reply
recommendation: A: the lock code is still the same risky code, and the manager can apply the swap right after merge
research: reports/ENG-289-research-4.md
links: https://github.com/NicholasKChoi/code-factory/blob/2e4da67114ef535c01ccffbcc59d7812ecafb830/projects/engine/reports/ENG-289-spec-gate-2.md

Only you can say which files stay under the extra-care list; the rewrite of the lock script (ENG-289) cannot be re-specified until it is settled. The rewrite deletes the old lock.sh file, which the list still names.
Decided so far: Ports keep every quirk of the old shell scripts; bugs found go to the backlog.
Decided so far: Two scripts grabbing the lock at once stay covered by the existing lock tests, not the new models.
```

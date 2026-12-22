# Backlog triage research 6 (depth frame)

Three untagged BACKLOG.md bullets (lines 23-25), one grouped item each. No facts gathered beyond the bullets (frame). Format follows backlog-triage-research-5.md.

## Question
Per bullet: keep only its defects as tickets, triage each, or drop all?

## Options (every item)
A) Keep defects only - B) Triage each - C) Drop all.

## Recommendation
- ENG-280 (defect, wrong exit and message): A, standalone bug, Low.
- ENG-278 (defect, crash): A, standalone bug, Low.
- ENG-306: two entries. Fixture limitation is a test-helper note that harms nothing (nit, drop). drive-cost.py crash on a project with no reports dir is a defect (failing action): A, standalone bug, Medium.

## Unknowns
- Whether the ported scripts' current behavior still matches the bullets (not rechecked at frame).

## Sources
- /home/choin/git/code-factory/.claude/code-factory/BACKLOG.md:23-25
- decided.py output (exit 0) for ENG-280, ENG-278, ENG-306: ports keep every `.sh` quirk and bugs go to the backlog (M7 design).

## Board items

## Q<n>: ENG-280 follow-ups: 1 items
kind: decision
blocks: ENG-280
options: A) Keep defects only: file the 1 bug as a standalone ticket | B) Triage each: I pick per entry | C) Drop all: nothing is filed
recommendation: A: wrong exit code and message on bad input, small fix; standalone bug, Low
research: reports/backlog-triage-research-6.md

You decide whether this small defect is worth a ticket; nothing else waits on it.
Decided so far: The script ports kept every old shell quirk on purpose, and bugs found were sent to the backlog.
- Defect (recommend standalone bug, Low): the merge script rejects a merge-message trailer containing a line feed but not one containing a carriage return, so that input ends as a "declined, merge-failed" message with exit 3 instead of a plain usage error with exit 2. Harm: a confusing message on bad input only.

## Q<n>: ENG-278 follow-ups: 1 items
kind: decision
blocks: ENG-278
options: A) Keep defects only: file the 1 bug as a standalone ticket | B) Triage each: I pick per entry | C) Drop all: nothing is filed
recommendation: A: a crash on bad input, small fix; standalone bug, Low
research: reports/backlog-triage-research-6.md

You decide whether this small defect is worth a ticket; nothing else waits on it.
Decided so far: The script ports kept every old shell quirk on purpose, and bugs found were sent to the backlog.
- Defect (recommend standalone bug, Low): the stale-body check crashes with exit 1 and a traceback when its repo argument has no slash, instead of a usage error. Harm: only a mistyped call.

## Q<n>: ENG-306 follow-ups: 1 items
kind: decision
blocks: ENG-306
options: A) Keep defects only: file the drive-cost bug, drop the test-helper note | B) Triage each: I pick per entry | C) Drop all: nothing is filed
recommendation: A: the drive-cost crash breaks a real action in new projects; standalone bug, Medium. The test-helper note harms nothing
research: reports/backlog-triage-research-6.md

You decide which of these 2 entries deserve a ticket; nothing else waits on it.
- Defect (recommend standalone bug, Medium): the drive-cost script exits 1 ("cannot list reports") for a project with no reports folder, so the first retro gather in a fresh project reports "source cost failed".
- Nit (recommend drop): the acceptance-test helper that unpacks old shell scripts extracts only the scripts folder, so a ported script whose old shell version needs a sibling folder must override one path. Harm: a note for future porters only.

# ENG-161 re-spec report

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-161-log-names-seconds-exclusive.md. Lint exit 0.

1. Fallback is now a counter suffix on the same second's name (terminates under a frozen clock). Scope requires that readers (`control.py` DRIVE_LOG, `drive-cost.py` LOG_NAME) accept it and that it sorts after the unsuffixed name and in counter order; the suffix form is left to the implementer (a note warns `-` sorts before `.`). New criterion: both readers find a fallback log and the sort rule holds.
2. Criterion 1 now fixes the clock with a `date` shim on PATH, pre-creates the name and then the first fallback name, and requires a new file each time, existing logs byte-identical, and termination.

Added `## Re-spec 1`. Mechanical gaps: no re-exploration done.

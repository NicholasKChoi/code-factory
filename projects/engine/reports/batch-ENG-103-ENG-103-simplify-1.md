# Simplify pass, batch ENG-103

Read references/common.md, LESSONS.md, and the styleSources. Invoked /simplify (Skill tool: "Launching skill: simplify") in the task checkout. The diff is prompt and doc markdown only (commands/drive.md, commands/file.md, manage.md, README, guide, CHANGELOG), so I applied the four angles by hand without spawning agents.

Fixed:
- docs/guide.md: dropped "A request does not start a drive at once." (restated the preceding sentence).
- commands/file.md: rewrapped a stray short line.

Skipped: the duplicated project-resolution block in file.md and drive.md (each command file must stand alone; no shared include mechanism exists). No tests run (markdown only).

simplify-proof: eng-103-session-file-and-drive-commands commit b14f3eb1c58815bea5fc849a316878f0d6549f23

Final branch tip: b14f3eb1c58815bea5fc849a316878f0d6549f23 (on eng-103-session-file-and-drive-commands). Nothing pushed.

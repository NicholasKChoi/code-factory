# ENG-133 follow-ups: research (frame)

Question: what to do with the 1 follow-up from the ENG-133 review. Source: review ENG-133 (frame depth, nothing gathered).

## Board item (board.py add arguments)

question= "Fix a minor safety nit in the context-cap marker write? It can overwrite a file via a symlink"
kind= decision
blocks= none
options= "A) Keep defects only: skip this nit, nothing changes | B) Triage each: review the nit as its own ticket | C) Drop all: discard it"
recommendation= "A: no wrong behavior in practice; the marker sits in your own state folder and the drive loop never follows a symlink"

body lines:
You decide whether a no-harm nit is worth a ticket; nothing else waits on this.
- When the context-cap checkpoint writes its marker file, it follows a symlink left at that path and overwrites the target. Only someone with write access to your own state folder could plant one, and the drive loop never creates or follows one. Low impact.

## Notes
- Source file: scripts/pass-context.sh, the marker write `open(stream + ".cap", "w")`. Not re-verified at frame depth.
- A fix, if wanted, would be to refuse a symlink at the marker path or write via a temp file and rename.

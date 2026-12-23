# Triage ENG-288 follow-ups (1 item), research, depth frame

**Question**: keep, triage, or drop the one untagged ENG-288 follow-up: `scripts/serve.py` `main` prints a `mkdir: cannot create directory ...` line before its own `cannot create state dir` line when the state dir cannot be created (model transition `blocked-state-dir`).

**Classification**: nit. The action still fails with the right exit and its own diagnostic; the extra line is a leftover of the old `serve.sh` (`mkdir -p` printed it) that the port kept on purpose. Nothing is wrong, unsafe, or a wrong result. Nothing gathered beyond the item text (frame).

## Options
- A) Keep defects only - the item is not a defect, so nothing stays - the nit is dropped, same as C here - none.
- B) Triage each - one item, so same as A or C - costs an extra owner round trip - none.
- C) Drop all - delete the item - the duplicate diagnostic line stays until someone touches `serve.py` - none.

## Recommendation
C: it is a nit (extra wording on an error path, no behavior wrong). Owner attention is expensive (memory note), so ask for one tap.

## Unknowns
Not verified in code (frame depth): that the line appears only when the state dir cannot be created.

## Sources
BACKLOG.md line 24 (as passed by the manager).

## Board item (ready for `board.py add`)

    ## Q?: ENG-288 follow-ups 1/1: drop this cosmetic leftover? Yes: removed from backlog
    kind: confirmation
    blocks: backlog
    options: A) Drop it: a duplicate error line is not worth a ticket | B) Keep it: fix it as a small chore
    recommendation: A: harmless wording on an error path, the failure itself is handled correctly

    You decide whether a cosmetic leftover is worth a ticket; nothing else waits on this.
    - When the server script cannot create its state folder, it prints two error lines instead of one (the system's `mkdir` message, then its own). The failure and exit are correct. Nit.

(No `blocks` id, so no decided.py call and no `Decided so far:` lines. No links: frame depth makes no code link, and the item names no pr or state file.)

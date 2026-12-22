# ENG-296 research 2 (depth frame)

**Question**: How does the migrate-state model cover exit 3 (mount-point `<dir>/.git`) when every model must be total and a port adds no env var?

**What changes**: whether the model's `exits` includes 3, whether CI needs user namespaces, and whether `migrate-state.py` gets a new documented test env var. Only ENG-296 waits.

## Options
- A, real bind mount: the model builds the mount with `unshare -rm` and `mount --bind`. The test fails (not skips) where that is unavailable. Tradeoff: fully total and equivalent on both impls, but a runner or sandbox without user namespaces goes red. Conflicts: none, but common.md's no-skip rule means no fallback. Also, a read-only parent breaks `mktemp` first (exit 1, not 3).
- B, impossible plus `.py`-only test (ticket author's pick): the model lists 3 in `exits` and marks the mount state `impossible` with why "needs a real mount". `test_migrate_state.py` covers exit 3 on the `.py` only, through a new documented env var for the mount table. Tradeoff: runs anywhere, but the archived `.sh` is never checked on exit 3. Conflicts: bends "models are total" (needs `impossible` read as allowing this reason) and "no new env var".
- C, drop exit 3 from required exits: smallest. Tradeoff: the documented exit has no model coverage, and the `rm`-failure half of exit 3 may also go unpinned. Conflicts: weakens "models are total".

## Recommendation
B, per the ticket author: it keeps CI green on any runner and keeps the check on the `.py`, the code that ships. Only the owner can say which of the two rules to bend. A is the purist choice if CI is known to allow user namespaces (unverified).

## Unknowns
- Whether CI runners and the factory sandbox allow `unshare -rm` (not checked; frame depth, no experiments).
- Whether the totality rule accepts an `impossible` reason of "needs a real mount" (design/M7.md totality section, `Totality` paragraph, says only a non-empty `why`, so it appears to).

## Sources
- projects/engine/tickets/ENG-296-port-migrate-state.md (Open questions, Scope item 1 and 2)
- projects/engine/design/M7.md (Totality paragraph; Owner decisions)
- decided.sh output for ENG-296: ports keep every `.sh` quirk; models live as JSON; stdlib-only Python.

## Board item

## Q?: Exit 3 test for the state-dir migrator: test it only on the new Python version?
kind: decision
blocks: ENG-296
options: A) Real mount in the test: full check of old and new, but CI goes red if the runner lacks user namespaces | B) Test the new version only, with a new test-only setting for the mount list: runs anywhere, old script's exit 3 unchecked | C) Drop exit 3 from the check: simplest, that exit is untested
recommendation: B: it stays green on any runner and checks the code that ships
research: reports/ENG-296-research-2.md
links: https://github.com/NicholasKChoi/code-factory/blob/a2bd4dfaf5345dafca753a37516900253a237c54/projects/engine/tickets/ENG-296-port-migrate-state.md

You decide which of two earlier rules to bend (every check is complete; ports add no new settings), or neither, at the price of CI risk. The conversion script's "can't remove the .git file" exit needs a real mount to reproduce, which needs root or a user namespace. The port ticket waits on this; nothing else does.
Decided so far: Ports keep every quirk of the old shell script, and bugs go to the backlog.
Decided so far: Each old script is checked against its port through a formal model.
- A: builds a real bind mount; a runner without it fails the test rather than skipping.
- B: marks that state "impossible: needs a real mount" in the model and adds one documented test-only setting for the mount list to the new script.
- C: the model no longer requires exit 3.

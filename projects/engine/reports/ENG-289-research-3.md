# ENG-289 research 3 (depth frame)

Question: how closely must the Python lock script match the shell script's error text when the lock file is unusable or the lease setting is malformed?

Options
- A) Exit code 1 must match; stderr only names the lock path (and the bad setting for a lease); tests record exit code and stdout only. Cheap; stderr text is not pinned. Fits the design rule that ports keep quirks, since bash's own text cannot be reproduced.
- B) Match stderr byte for byte. Impossible: the .sh message is bash's own, with script path and line number, and the bad-lease case is a Python traceback.

Recommendation: A. No flaw found in the gate's proposed fix.

Unknowns: none checked (frame depth; no repo or web reads). Links: none built (frame, source names no pr).

Sources: projects/engine/reports/ENG-289-spec-gate-2.md (third gap in Spec gaps); decided.sh output for ENG-289.

## Board item (ready to file)

    $B add
    ## Q?: Lock script errors: only match the exit code, not the error text? Yes: the Python port words errors its own way
    kind: decision
    blocks: ENG-289
    options: A) Match exit code only: error text names the lock path or bad setting but can differ from today | B) Match error text exactly: not possible, the old text is bash's own
    recommendation: A: exit code 1 matches today; exact old text cannot be reproduced in Python
    research: reports/ENG-289-research-3.md

    Only you can say how much a changed error message is acceptable; the Python port of the lock script waits on this.
    Decided so far: ports keep every old script quirk, but bugs found go to the backlog.
    - Unusable lock file today: bash prints its own message with a script path and line number, which Python cannot copy.
    - Bad lease setting today: a Python traceback, exit 1. The port would print a short error naming the setting, exit 1.
    - Under A, tests check exit code and normal output only, never error text.

    ### Answer

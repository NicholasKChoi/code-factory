# ENG-296 research 5 (depth frame)

Question: how should the migrate-state port's test model handle exit 3 (refuse when the directory is a mount), which the model checker rejects because no transition uses it?

Source: reports/ENG-296-spec-gate-4.md, first gap (cites modelcheck.py base lines 230-232: "exit code 3 is used by no transition").

## Options
- (a) Drop 3 from `exits`, put the mount state in `initial`, cover it with `impossible {from: mount, input: *}` ("needs a real mount"), reword criterion 6. Cost: small, ticket-only. Rules out: modelling exit 3 as a transition; the seam tests for mountinfo still cover it. Conflicts: none found.
- (b) Add the modelcheck.py rule change and a test_modelcheck.py case to the ticket's Scope. Cost: touches an integrated, high-risk checker; widens the ticket and its review. Rules out nothing; lets every later port list unreachable exits. Conflicts: none, but adds risk to a checker every port relies on.

## Recommendation
(a). Same coverage, no change to the shared checker. If later ports hit the same rule, raise (b) as its own ticket. Flaw check at frame depth: none seen; I did not read modelcheck.py (frame gathers nothing new).

## Unknowns
- Whether `impossible {from: mount, input: *}` is accepted by modelcheck.py for a state in `initial`: taken from the spec-gate report, not verified.

## Sources
- /home/choin/git/code-factory/.claude/code-factory/projects/engine/reports/ENG-296-spec-gate-4.md (Spec gaps, first item)
- decided.sh ENG-296 output (no entry bears on this question, so no Decided so far lines)

## Board item (ready to file)

    $B add ## Q?: Skip the real-mount case in the state-migration test model? Yes: the checker stays untouched
    kind: decision
    blocks: ENG-296
    options: A) Skip it: the mount refusal is tested by a stand-in mount table only, checker untouched | B) Change the model checker so it accepts an exit with no path to it: a wider, riskier ticket
    recommendation: A: same protection, and the shared checker that all script ports rely on stays as is
    research: reports/ENG-296-research-5.md
    links: https://github.com/NicholasKChoi/code-factory/blob/2e4da67114ef535c01ccffbcc59d7812ecafb830/projects/engine/reports/ENG-296-spec-gate-4.md

    Only you can pick between a smaller ticket and a checker change that every later port depends on; the Python port of the state-migration script (ENG-296) cannot be re-specified until you answer.
    - The port must refuse to run when the directory is a mount, and a real mount cannot be built in a test.
    - A: the test model leaves that case out and a fake mount table covers it. B: the checker learns to allow it, which adds work and risk to a tool already in use.

# ENG-217 implementer report

- Ticket ENG-217, branch eng-217-own-code-defects-block, tip 286086129b5c3f90db3e5198adfbf196d6f139a3
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-217-own-code-defects-block
- Base: origin/main a35f027 (ENG-213 and ENG-214 already integrated there).

## Files touched
- agents/review.md: Bar paragraph added after the first paragraph (reproduced defect in a line the diff adds or changes is a blocking `correctness` finding; direction adds `criterion: new:`; a note only for untouched code or an unreproduced suspicion).
- agents/implementer.md: Implement bullet rewritten; report bullet "Out-of-scope findings" split into a defects-fixed line and an out-of-scope line limited to code the diff does not touch.

## Tests
Prose-only change; no tests added or edited. Unit suite (`python3 -m unittest discover -s bot/tests`): 155 run, OK, 61 skipped (discord.py absent locally). `bash -n scripts/*.sh` passed. No script, test, or lint rule changed.

## Doc claims
- review.md Bar: "A defect you reproduce ... in a line the diff adds or changes is a blocking `correctness` finding ... A non-blocking note is only for code the diff does not touch, or a suspicion you could not reproduce." The existing first Bar sentence ("Unsure means a non-blocking note") stays true for the unreproduced case.
- implementer.md: "A defect in code this ticket adds or changes is not out of scope: fix it and cover it with a test. A bug in code the diff does not touch goes in your report under Out-of-scope findings." and the report bullets "Defects fixed in code this ticket adds or changes: file, the case, the test." / "Out-of-scope findings: only defects in code the diff does not touch." Both files draw the same boundary.

## Mutation checks
Not applicable: no test, row, or assertion added or changed (prose only).

## Codegen, build, lint
Codegen and build are unset. The full `commands.lint` run printed nothing (no failure); `bash -n` was checked separately.

## Invariant check
Rules agree across agents: both files use the same boundary. Plugin paths portable: no path added. Merging stays gated: no PR step touched.

## Unverified assumptions added
None.

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: 286086129b5c3f90db3e5198adfbf196d6f139a3

# ENG-090 review 6 (delta, text-only rework)

Verdict: APPROVE

Tip 28be8bc, against 230563b (review-4). The only change is `agents/designer.md:49-52` (3 lines replaced; no other file touched).

- Required fix from review-4 finding 1 landed verbatim (modulo line wrapping): "Find callers by reading the code, not from memory of how the contract is usually called: grep the name across the repo, including every launch site (a command, agent, pipeline, or script that invokes it), and include first-run and error paths that run before state exists."
- Facts kept: reading the code, not memory; grep the name; launch sites; the four launcher kinds; first-run and error paths before state exists. The plugin-directory limit is gone.
- Grammar: reads correctly. "Memory" is no longer something to include.
- Agreement: `agents/planner.md:39` (input a caller does not have), `templates/DESIGN.md:18-21` (caller or launch site, inputs each has, rule for a lacking input), and `agents/designer.md:100-101` (Check line) state the same case. None of them names plugin directories. CHANGELOG line 5-6 ("found by reading the code") still matches.

No other findings.

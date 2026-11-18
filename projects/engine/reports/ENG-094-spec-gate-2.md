# ENG-094 spec gate (report 2)

**Verdict: NEEDS_SPEC**

Read at origin/main: scripts/simplify-proof.sh, tests/acceptance/test_simplify_proof.py, CHANGELOG.md.

## Gaps

1. Correct as written (item 13), Context and Scope test rows: the ticket says a line `simplify-proof: a skill ``` (a lone backtick) "is accepted" today. It is not. I ran the PROOF regex on that line. The lazy `(.*?)` group matches empty and the trailing `` `? `` eats the backtick, so the value is `''` and the existing `m.group(3).strip()` check already drops it. The same holds for empty and whitespace-only values. So the "empty", "whitespace-only" and single-backtick rows hold at the base and no setup can make them fail. Only values with a nonempty non-alphanumeric remainder fail at base, for example two backticks (value is one backtick), `...`, `-`, or `` ` `` plus text-free punctuation. An implementer reading the ticket would expect the lone-backtick row to be the motivating failing case, and it is not.
   Proposed fix:
   - Correct the Context paragraph: empty and whitespace-only values are already dropped, and the gap is a nonempty value with no alphanumeric character (for example `...`, or a doubled backtick that leaves one backtick).
   - Make the failing rows of the table punctuation-only values (`...`, a doubled backtick), for `skill` and `no-change`.
   - Keep the empty, whitespace-only and single-backtick rows only as guard rows, if wanted, labelled as already holding.
   - State in the first criterion that the test fails if the alphanumeric check is removed, which only the punctuation rows prove.

## Checked and fine

- Grounded scope: the parse (`PROOF`, `proofs`) and `verified` exist as described.
- The header parse in the test (`header_exits`, which reads the `# Exits:` line and splits on `set -euo`) survives a header edit, provided the `Exits:` line is kept.
- Invariants: no conflict. The script stays read-only on report and git refs.
- Contracts, dependencies, size, diagrams, On merge (`none`), Risk `standard` (the script is not in criticalPaths), docs and unverified assumptions: no issues.
- Existing tests use real text in `skill` and `no-change` values, so their assertions are unaffected.
- No throwaway-work overlap found. I did not read TASK-GRAPH.md for other open tickets on this script.
- Open question: the owner question is explicitly out of scope and the ticket says what to do meanwhile.

## Notes

- Criterion 3 (a content-free `skill` line beside a valid `commit` line passes) already holds at the base. It is a fine regression guard but not a mutation target.
- "No alphanumeric character" should say whether Unicode letters count. Python `str.isalnum` or `\w` minus underscore is the natural reading, so a one-clause statement would remove the guess.

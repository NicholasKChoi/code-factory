# ENG-130 simplify pass 1

Branch eng-130-board-questions-link-code-permalinks, tip fecb52e. Diff under review: agents/research.md (new permalink paragraph) and the CHANGELOG entry.

Loaded common.md, LESSONS.md, and the styleSources. Ran /simplify with four angle agents (reuse, simplification, efficiency, altitude).

Findings, all skipped:
- Simplification: shorten "does not promise to render it" and join two sentences. Skipped: negligible gain, and it touches rule sentences.
- Efficiency: fetch once per pass, and `git show origin/<base>:<path>` instead of rev-parse then show. Skipped: changes the pinned-SHA procedure; the SHA must come from the same ref the line was confirmed at.
- Altitude: move the permalink build into a script under scripts/. Skipped: new script plus tests is outside this diff's scope; raised as a possible follow-up only.
- Reuse: clean. The line-wrap nit was not acted on.
- CHANGELOG: clean.

No commit made. Nothing pushed.

simplify-proof: eng-130-board-questions-link-code-permalinks no-change /simplify ran with four review agents on this branch and changed nothing.

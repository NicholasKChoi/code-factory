# ENG-035 review 2 (delta, tip 15b44fa; previously bounced 27aa2e9)

Verdict: APPROVE

Delta `27aa2e9..15b44fa` touches only the `agents/tech-lead.md` paragraph (lines ~139-155).

Required fixes:
- Sentence replaced verbatim: "Read a status from the ticket's row in `$PROJECT_DIR/TASK-GRAPH.md` (`bash ${CLAUDE_PLUGIN_ROOT}/scripts/graph.sh $PROJECT_DIR/TASK-GRAPH.md get <id>`), else from its row in the `ARCHIVE.md` beside the graph (`get` does not read it; read the file directly)." Landed. The only difference is a line break inside the code span after `bash`, which is cosmetic.
- Paragraph re-wrapped: every line in the paragraph is 100 columns or fewer. The 125-column line (line 78) is pre-existing and outside the paragraph.
- Wording is otherwise unchanged apart from the re-wrap (checked against the diff). Nothing else in the branch changed since 27aa2e9.

Acceptance criteria 1 and 9 (failed only on this finding): now pass. Criteria 2-8 passed in review 1 and are untouched.

No blocking findings. No non-blocking notes.

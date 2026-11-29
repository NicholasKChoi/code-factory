# ENG-175 ticket report 3 (re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-175-board-decided-so-far.md

## Summary

Re-spec of "Board items carry what the owner already decided about the same ticket or milestone" (Bug, scripts, standalone, standard risk, ~110 LOC, no dependencies). I folded in all four spec gaps from ENG-175-spec-gate-2:

- **Design source (untagged gap).** I checked `templates/DESIGN.md` and `agents/designer.md` at origin/main. `## Owner decisions` holds choices that are still open, so the source is now `## Defaults`, the choices the design settled. Scope states how to split entries: a top-level `- ` bullet starts an entry, indented continuation lines are joined to it, and comment lines are skipped. M1, M2 and M3 wrap their Defaults bullets. Open Owner decisions are not printed under any label, and Out of scope now says so. Criteria 1-2 and the Diagram are rewritten to match, and criterion 1 now covers a wrapped entry, the template comment, and an open Owner decisions entry.
- **Docs sites ([mechanical]).** I dropped the false claim about the guide. Scope now names three sites in `docs/guide.md`:
  - the Agents table's research row;
  - the "Answering questions from Discord" section;
  - the prose under "Files behind the boxes". Research drafts items for every box that asks the owner, so `decided.sh` goes beside the scripts not tied to one box, not in a single box row.

  `README.md` "research drafts each question you answer" stays true and is left unchanged. The `Docs:` line and criterion 8 are updated.
- **Import and tokenization ([mechanical]).** The heredoc puts `../bot`, relative to the script's directory, on `sys.path` and uses `board.parse`; `scripts/control.py` already imports `board` this way. Each `blocks` value is split on commas, and each part's first whitespace-delimited token is matched exactly. Criterion 3 adds a case with several ids in `blocks`.
- **Empty `blocks` ([mechanical]).** When `blocks` names no id, the agent skips the call and writes no `Decided so far` lines. This is now in Scope and criterion 7.

Searches:
- **Docs:** I searched `docs/guide.md` and `README.md` for research and the script tables. The three sites above are all there is.
- **Tests:** spec-gate 2's search still holds. No test pins the whole `allow.sh` rule list.
- **Agent rule:** the only other statement of the research agent's rule is `templates/QUESTIONS.md`, and it is already in Scope.

Diagram: kept the flowchart, with the design node changed to Defaults.

Open questions: none.

Overlap: none found.

Lint: 0 errors, 2 warnings, both `review-only`, on criteria 7 and 8. They stand because both criteria cover prompt, template and doc text that no test can run.

Self-check of spec-gate items 1-15 and 17: skipped, because the ticket is `standard` risk and spec-gate runs it.

## Verdict

verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-175-board-decided-so-far.md
risk: standard
questions: 0

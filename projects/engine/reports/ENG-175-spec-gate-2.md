# ENG-175 spec-gate report 2

Lint: 0 errors, 1 warning (criterion 7, review-only). The warning is acceptable: it covers prompt and template text no test can run, which item 2 allows.

## Notes

- Items 3, 4, 5, 7, 8, 9, 10, 12, 14, 15, 16 and 17 are fine. The ticket is `standard` risk and carries no hotspot duty.
- Item 11 and the allow lists check out. `allow.sh` has its header list and rules. `commands/init.md:177` and `commands/upgrade.md:38,47,57` name `discovery.sh`, so those are the sites to extend. The research prompt calls `decided.sh` as `bash "${CLAUDE_PLUGIN_ROOT}/scripts/decided.sh" ...`, which `test_allow_coverage.py` collects.
- Item 2 test search: no test pins the whole `allow.sh` rule list. The ticket's claim holds. `test_allow_coverage.py` only checks that every prompt call is covered by a rule.

## Spec gaps

- Scope "Design decisions" / criteria 1-2 / Diagram - The source is wrong. `## Owner decisions` in a design doc holds choices still open: `templates/DESIGN.md` says "Only choices the doc leaves open ... Removed once answered", and `agents/designer.md` says the same. Printing them as "what the owner already decided" shows undecided questions as settled, the opposite of the ticket's purpose. The template also does not say the entries are numbered (M2.md happens to number them). The implementer would guess the section and the entry-splitting rule. Fix: name the real source of settled design choices (`## Defaults`, one line each: what was picked and the alternative given up), say whether open Owner decisions are excluded or get a distinct source label, state the entry-splitting rule for the chosen section, and rewrite criteria 1-2 and the Diagram to match.
- Scope "Docs" / criterion 8 - `docs/guide.md` has no statement that a research agent drafts items from the question and its research alone. "Answering questions from Discord" (line 318) never describes the research agent or the item shape. The only research mentions are the agent table row (line 289) and README.md line 48 ("research drafts each question you answer"). The implementer cannot tell which statement to fix, and criterion 8 can pass trivially. Fix: name the actual sites, the guide's research agent-table row and the "Answering questions from Discord" section (to say items carry `Decided so far` lines from `decided.sh`), the scripts-by-box table (around lines 140-155) with the box row `decided.sh` joins, and README.md line 48 if it should change; drop the false claim. [mechanical]
- Scope "Answered board items" / criterion 3 - The ticket says to reuse `bot/board.py`'s parser, but `decided.sh` is a bash script with a python heredoc, and it does not say how the heredoc imports `bot/board.py`. The implementer would guess a `sys.path` insert. Also unstated: `blocks` values are glossed (`ENG-175 (title)`), so "whole id token" needs a stated tokenization. Fix: state the import location (relative to the script's own directory, `../bot`) and the tokenization rule (split on commas, then take the first whitespace-delimited token) in Scope. [mechanical]
- Scope "agents/research.md" - It does not say what the agent does for an item whose `blocks` is empty. The script requires at least one id (exit 2), so the agent would guess between skipping the call and passing `backlog`. Fix: add that with no `blocks` ids the agent skips the call and writes no `Decided so far` lines, and add that case to the criterion on `research.md` and `templates/QUESTIONS.md`. [mechanical]

## Verdict

verdict: NEEDS_SPEC
gaps: 4 owner=0 mechanical=3

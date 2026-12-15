# ENG-224 implementer report 7 (Rework 1, text only)

- Ticket ENG-224, branch eng-224-filers-add-links, tip 1d585e910b5e1fbb29da0040bca5393919f35f25 (on top of 551784b), checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-224-filers-add-links
- Own-commit check: checkout.sh task left the tip at 551784b, so no check was needed.

## Files touched
- templates/QUESTIONS.md:48 - the sentence now ends "exits 3 like any missing file, so the mistake looks like an ordinary leave-out."
- docs/guide.md:341 - the sentence now reads "the research report's link is usually absent, because the manager files the item before the state is pushed and does not add the link later."

Both fixes use the replacement text from the ticket verbatim. The ticket's two Required-fixes boxes are ticked.

## Tests
- `python3 -m unittest discover -s tests/acceptance -p test_allow_coverage.py`: 19 tests, OK. No `link.py` call changed.
- No test, row, or assertion was added or changed, so there is nothing to mutation-check.
- Codegen, build, and lint do not apply to a two-line prose edit.

## Doc claims
- The QUESTIONS.md sentence is true because `link.py state` exits 3 for a missing file. That behavior is from ENG-222's script; I did not reread `scripts/link.py` this pass.
- The guide sentence matches the ticket's Filing text: the report is not pushed until the state commit, and no re-link is done after it.

## Invariant check
Rules agree across agents: the edit only restates an existing exit-3 behavior. No other invariant is touched.

## Verdict
verdict: needs_review
tip: 1d585e910b5e1fbb29da0040bca5393919f35f25

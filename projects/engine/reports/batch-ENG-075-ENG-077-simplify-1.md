# Simplify batch ENG-075 / ENG-077

- ENG-075: skipped (low risk).
- ENG-076 (eng-076-prose-only-bug-pointer): c56bfff -> 7c156a7. Rewrapped the three new prose sentences (agents/implementer.md, agents/review.md, agents/ticket.md) to the surrounding 100-column wrap. No wording change.
- ENG-077 (eng-077-next-report-agent-name): baacdb3 -> 2df98c4. Removed a stray blank line in the CHANGELOG Unreleased entry (neighbouring bullets have none). Code and tests left as is.
- Tests: test_next.py acceptance run, only to confirm the script is unaffected; no browser/e2e. Nothing pushed.

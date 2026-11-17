# Backlog triage research 4 (frame depth)

Filed two board items from the last two BACKLOG.md bullets. No new facts gathered; evidence is as given by the manager.

- Q74: scripts called by prompts (next.sh, fold-knowledge.sh, question-bot.sh, discovery.sh, push.sh) have no allow.sh rule. Evidence: tests/acceptance/test_allow_coverage.py exempt table (ENG-065 implementer). Recommendation B (standalone chore); some may be deliberate.
- Q75: the test's prefix check only catches `timeout <one token> bash`; `timeout -k 5 60 bash` and `FOO="a b" bash` slip through. No such call exists today (ENG-065 review). Recommendation E (docs note), B if owner wants it closed. Manager suggested standalone chore, low priority; I leaned to the cheaper option since nothing breaks today.

Unverified: repo contents were not read at frame depth.

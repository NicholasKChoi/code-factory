# Tech-lead: batch ENG-065

Decision: opened draft PR, no blockers, no untested hotspots.

- https://github.com/NicholasKChoi/code-factory/pull/116 (base main, new, head 05a389b4f35e08c32e24b5012fcbd9e51dafa6e9)

Merge risk: **low** - test-only change plus a changelog line; touches no public surface or critical path, and a revert fully undoes it.

Review focus: No hotspots: test-only addition with no production code; the collector and matcher have their own cases for each call form, prefix, and stale-entry rule.

Reviewed: 05a389b over b61eace (main), 2 files, +180/-0 (test file +176, CHANGELOG +4).

Notes (non-blocking):
- The suite did not run commands.acceptance, so the new test file has not been run by any gate here; CI runs it.
- Five exempt scripts are marked "gap" (allow.sh has no rule though prompts call them): next.sh, fold-knowledge.sh, question-bot.sh, discovery.sh, push.sh. Out-of-scope finding for a follow-up ticket.

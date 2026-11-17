# ENG-075 ticket 3 (Re-spec 2)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-075-upgrade-warn-missing-script-allow-rules.md

Summary: "Upgrade permissions check names missing allow rules for next, fold-knowledge, discovery, question-bot start, and push". Component `commands`, Chore, prose only, about 12 lines (the `commands/upgrade.md` Permissions check paragraph plus a CHANGELOG entry). No dependencies. Criteria cover: detecting the five new rules, matching `question-bot.sh start` only, running the lookups without `maxMergeRisk`, base-group-only gaps getting no `--with-prs`, a gap of only `checks-evidence.sh` (new), a merge-only gap, the flag union, and the changelog.

Findings folded in (spec-gate 2, read at origin/main 61fc326):
1. I dropped the init.md Scope item and its criterion. Context now says `commands/init.md` already documents `push.sh` under `--with-prs` and recommends the flag. The upgrade prose may point there. init.md is out of scope and no longer in the list of docs the change makes untrue.
2. The flag rule follows the groups in `scripts/allow.sh`. I checked that `checks-evidence.sh` is in the base `rules` array, so it adds no flag. A gap of only `checks-evidence.sh` prints plain `allow.sh`. A new `(respec 2)` criterion covers that case and notes that the base prose prints `--with-prs --with-merge` for it.

Diagrams: none (single component, outside the core control loop).
Open questions: none.
Overlap with other tickets: none found.
Lint: `ticket-lint.py` reported no errors.
No scratch checkout used.

# Backlog triage research 5 (depth frame)

Four untagged BACKLOG.md bullets (lines 4-7), one board item each: Q78, Q79, Q80, Q81. None was already on the board (only Q77 was open, unrelated except as motivation for Q81). Options on every item: A standalone bug | B standalone chore | C debug | D milestone | E docs | F drop. Facts checked against origin/main (local main is behind it).

## Q78: allow rules not detected by upgrade check (BACKLOG line 4)
- Premise holds in part. origin/main allow.sh now has the next/fold-knowledge/discovery/question-bot rules (ENG-073, #119; `git grep` on origin/eng-073 branch showed `fold-knowledge.sh` at scripts/allow.sh:52). Commit 918c29d added upgrade detection for the checks-evidence rule only (commands/upgrade.md:25-32). origin/main commands/upgrade.md has no mention of next.sh or fold-knowledge. So the gap remains for the new rules.
- Recommendation: B, Medium. Unattended passes stall on a permission prompt (references/common.md Shell commands).

## Q79: prose-only Bug rule vs high-risk bar (line 5)
- agents/ticket.md:45-56 allows a prose-only bug fix with a discriminating criterion and no high-risk exception; origin/main agents/spec-gate.md:98-108 item 16 holds `high` tickets to the untested-hotspot bar. Mismatch confirmed by reading; whether a ticket agent actually hits it is unverified (no observed rerun counted).
- Recommendation: B, Low. One clause in four prompt files.

## Q80: next.sh report agent validation (line 6)
- origin/main scripts/next.sh:39 rejects only empty or `/`-containing id/agent; header lines 15-17 say the counter counts only `<kind>` of lowercase letters and `-`. So an uppercase/digit agent is still accepted and uncounted. Second half of the entry (id `backlog` vs `backlog-triage` skipping) is now by design: one counter per id (#121).
- Recommendation: B, Low.

## Q81: automate pull main (line 7)
- No existing automation: grep for `ff-only` in origin/main commands, agents, pipelines found nothing. Q77 is the live example of the manual handoff. Touches the owner's own checkout, so high risk.
- Recommendation: B, Medium, guarded to clean + on main + fast-forward only; bot restarts stay a handoff. D (milestone) is overkill.

## Unknowns
- Whether Q79's loop has occurred in practice.
- Exact current text of upgrade.md on origin/main beyond grep.

## Sources
- /home/choin/git/code-factory/.claude/code-factory/BACKLOG.md:4-7
- /home/choin/git/code-factory/commands/upgrade.md:25-32, scripts/allow.sh:6-40 (local, stale)
- origin/main: scripts/next.sh:5-39, agents/spec-gate.md:98-108, agents/ticket.md:45-56 (local)

# Triage: GitHub issue #132 (frame depth)

**Question**: How should the engine handle #132 (run discovery once per loop start, not as a next.sh rule-4 pick that preempts ticket work)?

**Options**
- A milestone - design first (locking, per-startup scheduling), then tickets - slower, but the open points get designed once.
- B standalone bug - one small PR - cheaper, but locking and scheduling calls are made inside a ticket.
- C drop - tickets keep waiting a full pass on a due scan.
- D leave in backlog - decide later.

**Recommendation**: A. The change adds behavior and has open design points (locking, per-startup scheduling). A due scanner delaying ready tickets is real, but it is a scheduling change, not a defect in existing intended behavior (rule 4 picks discover by design), so standalone bug fits poorly.

**Unknowns**: not checked at frame depth: the issue body, scripts/next.sh rule 4, scripts/drive-loop.sh, bot/run.py discovery_loop.

**Sources**: .claude/code-factory/BACKLOG.md:15; .claude/code-factory/discovery/standalone-2026-11-17-7.md:14-17.

**Board item**: filed as Q102 in QUESTIONS.md (kind decision, blocks backlog, priority low).

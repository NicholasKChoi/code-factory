# ENG-198 ticket 11 (re-spec 4)

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-198-standalone-behind-conflict-resolve.md`

## Summary

ENG-198 "Resolve a conflicting base-behind standalone PR without the owner" (Bug, component commands, standard risk, ~120 LOC prose only, Depends on ENG-184 which is integrated). This re-spec folds in the one gap from spec-gate-10 and its non-blocking note:

- **`behind:` line and dedupe (Scope, Outcomes bullet group).** The line is now `behind: #<n> <call> <result> at <base tip>`. `<call>` is `exit <code>` for a `rebase.sh` call, or `merge` for the merge form. `<result>` is `pushed`, `aborted`, `deferred`, or `failed`, and the line is written once the agent's outcome is known. The dedupe key is the PR plus the current base tip. Only a `failed` result blocks a call. `pushed`, `aborted`, and `deferred` never block. A line in the base format (no result) keeps its base meaning, so it blocks when its exit is non-zero. `run` step 0.5's logging sentence, its dedupe sentence, and its "tried again only after the base moves again" clause are updated, and so is any mention of the line in the Rebases outcomes. Mode `merge` step 1's dedupe mention stays true.
- **Lean bullet.** An `opus` deferral writes the call's `behind:` line with result `deferred`, so the next full pass calls the PR again at the same base tip.
- **New criterion (respec 4), "Scenario F, the `behind:` dedupe".** A deferred launch is retried at the same tip, which the base prose blocks. A failed call stays blocked at that tip. The corrected step 0.5 states the line's fields and the failed-only blocking rule.
- **Rule criterion (respec 4).** It now says `agents/implementer.md` and `agents/docs.md` state no such rule at the base, so the criterion checks their new merge-step prose.
- **History.** Added `## Re-spec 4 - 2026-11-30`. Branch commit 949e5ad stands except its Rebases paragraph on the `behind:` line ("records `rebase.sh`'s exit code as before"), which changes.

Searches: the only reader of `behind:` lines is `commands/manage.md` (step 0.5 and Mode `merge` step 1). No script parses them (`git grep` over origin/main). `scripts/pass-context.sh` and `scripts/allow.sh` mention a standalone PR behind the base and stay true.

Diagrams: the existing flowchart is unchanged; the dedupe adds no edge.

Open questions: none.

Overlap: ticket-lint prints `sibling-overlap` warnings with ENG-187 and ENG-195 (`commands/manage.md`, `docs/guide.md`, `templates/REPO.md`) and with ENG-202 (`README.md`, `commands/upgrade.md`). I left them standing. As spec-gate-10 found, these are prose edits in different sections, so the tickets can run in parallel. Textual rebase conflicts are expected. ticket-lint reports no errors.

Self-check (items 1-15, 17): skipped, because the ticket is `standard` risk and spec-gate runs it.

## Verdict

verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-198-standalone-behind-conflict-resolve.md
risk: standard
questions: 0

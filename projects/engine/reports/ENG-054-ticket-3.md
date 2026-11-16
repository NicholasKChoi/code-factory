# ENG-054 ticket 3 (re-spec 2)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-054-auto-merge-callers-not-auto-merged-line.md (ticket-lint: exit 0)

Summary: "Every Auto-merge caller logs a declined PR as a `not auto-merged:` line", Bug, component commands, Milestone none, Risk high, about 30 prose lines in commands/manage.md (Auto-merge, Batch gate step 5, babysit, open-PR pass steps 3 and 5, Final summary) plus CHANGELOG. Depends on ENG-053. Read at origin/main f774eaf.

Gate 2 gaps resolved:
1. Same reason: Scope now has every `<reason>` lead with a cause class. Classes: merge risk above `maxMergeRisk`; gate not passed or human-stop/open `needs-you:`; stale-body file; lower stack PR unmerged; checks pending at the bound; check failed/missing/call errored (any non-zero `ci-wait.sh` exit other than the pending bound, since `ci-wait.sh` does not tell these apart); no logged babysit GREEN at the current head with `babysit` false; no current head. When several fail, the first in Auto-merge list order is named. Reasons compare by class only. Head SHA, bound/duration, exit code and detail wording are ignored, so a push alone is not a new reason. "Latest" reuses the open rule's "later" definition. A pre-change line with no readable class counts as different. A repeat re-check that logs no line files no handoff item.
2. Still open: read after the session's last reconcile, with no new `gh` call. The PR is not open when its row is `integrated`, or when a run log has a merge, reconcile or `resolved:` line recording it merged or closed that is later than its latest decline line. `openPRs` decides neither way, because an open PR can lack an entry. On disagreement the later record wins, and an `integrated` row always wins. A PR closed unmerged with no record and a live row stays listed.

Criteria: scenarios 2 and 3 were rewritten (respec 2) so they test the push-ignored and pending-to-failed-to-pending class rules. New scenario 5 covers the still-open records. The once-under-Auto-merge criterion now also names the reason classes. The base-prose-quote process criterion stays.

Diagrams: none (single component, not a core loop).
Open questions: none.
Overlap: ENG-056 depends on ENG-054, and its decline path should use this line form, class list and repeat rule. No conflicting ticket.

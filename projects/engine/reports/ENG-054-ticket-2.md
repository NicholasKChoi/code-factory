# ENG-054 ticket report 2 (re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-054-auto-merge-callers-not-auto-merged-line.md (ticket-lint clean)

Summary: "Every Auto-merge caller logs a declined PR as a `not auto-merged:` line". It is a Bug in the commands component, standalone, Risk high, about 30 lines of prose in commands/manage.md, and it depends on ENG-053. The re-spec fixes the three gaps from spec gate 1:

1. **Dependency.** The ticket now has `Depends on: ENG-053`, which matches TASK-GRAPH. Context describes the Auto-merge and open-PR pass step 5 sentences as they will read after ENG-053 (the PR keeps its current state and is listed under Needs you). Scope builds on that wording and keeps ENG-053's state rule.
2. **Listing and repeat rules.**
   - Repeat rule, under Auto-merge: a caller logs a new decline line only when no run log already holds one for that PR with the same reason as the latest line.
   - Final summary rule, in the Needs you item: only the latest decline line is listed, once per PR, and only while the PR is still open. A PR that was merged or closed is not listed.
   - Scenario 2 now checks that a same-reason re-decline logs no new line. A new scenario 3 covers a changed reason and the summary listing. The old scenario 3 (still blocks) is now scenario 4.
3. **Search terms.** The doc-search criterion now names "does not qualify", "stays draft", and `needs-you:` over commands/, pipelines/, agents/, references/, and templates/. It is verified by reading each hit and has no match count. All three terms hit at the base, in manage.md.

The criteria cover:
- the decline line form and the never-open rule for each caller (scenarios 1 and 2);
- the repeat rule and Final summary listing (scenario 3);
- stale-body lines and human-stops still blocking (scenario 4);
- the rules stated once under Auto-merge;
- the implementer's record of base and changed prose, with the base being origin/main with ENG-053 integrated;
- the doc search, CHANGELOG, and invariants.

Diagrams: none (single component, outside the core loop).

Open questions: none.

Overlap: ENG-053 lands first and ENG-054 builds on its wording. ENG-056 already depends on ENG-054 in the graph, so it will build on the Auto-merge rule this ticket adds. ENG-055 (maxMergeRisk empty) is out of scope and compatible.

No branch work existed, and no scratch checkout was made.

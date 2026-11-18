# ENG-089 spec gate 4

**Verdict: READY**

Read at origin/main (fetched). Ticket re-specced (Re-spec 1).

## Gaps

None. The three gaps from gate 2 are closed:
- The rule covers the correctness flag only. Criterion 8 names the unchanged flags and the `low` fast path.
- A producer is production-reachable code cited by file and symbol. A test counts only through a production entry point, and criterion 3 covers both cases.
- The "Blockers found" entry form and the Review focus / `NEEDS_SPEC` interaction each have a criterion (6 and 5).

## Checked

- Grounded: `agents/tech-lead.md` "Flag only these" (correctness flag at line 44, non-blocking-notes sentence at line 55), "Untested hotspots" (line 60) and "Blockers found" (line 66) exist at base. The report's "non-blocking notes" (line 228) gives the note a place to go.
- Other statements: grep of `agents/`, `commands/`, `pipelines/`, `docs/guide.md` and `README.md` found no other restatement of the correctness flag or the entry form. Matches in `review.md`, `retro.md`, `guide.md` and `init.md` are unrelated. Scope allows "change nothing" here.
- Criteria are observable. The prose scenarios follow the ticket template for prose-only changes, and the doc-wording criterion may use a text check. No test depends on the change, and there are no pinned counts or quoted code names.
- Invariants: "Rules agree across agents" and "Merging stays gated" are named. The change only narrows blockers.
- Risk `standard`: no `criticalPaths` entry covers `agents/tech-lead.md`, and `REPO.md` lists no `strongModelTriggers`. Hotspot check (item 16) does not apply to a `standard` ticket.
- Open questions: none. Depends on: none. On merge: `none` is valid. The CHANGELOG entry is in Scope. Size is about 15 LOC. Milestone `none` with no design decision pending. No throwaway overlap with other tickets was found.

## Notes

- Place the new note rule next to the existing "Micro-functions and process-narration comments are non-blocking notes" sentence. Its wording must say the note goes in the report's non-blocking notes, so Review focus and `NEEDS_SPEC` stay untouched.

# ENG-234 spec-gate (report 4)

Read at `origin/main`. ticket-lint exited 0 with warnings only: 11 sibling-overlap warnings (ENG-224, 225, 226, 227, 228, 233) and a review-only warning on criterion 7. The overlap is answered by the ticket's Dependencies paragraph (disjoint sections, rebase resolves), and criterion 7 is a doc criterion. No scratch checkout was made.

Report 2's gaps are closed. `next.py` now holds back a child whose `dependsOn` row is not `integrated`, `merge.sh run` has a base-branch guard with tests, the rebase-agent allowance and abort handling are stated, and the overlap with sibling tickets is stated.

Checked and fine:
- Grounding. `read_graph` has `r[mi] == "none"` at line 271. The `next.py` header paragraph at line 26 says "milestone `none`". `MANAGE_LIMIT` is 175146 against a base size of 174518 bytes. `graph.sh` already splits `dependsOn` on `[ ,]+`.
- `merge.sh run` calls `declined()`, which cleans and exits 3. The new guard fits that path and leaves no merge-body file. Putting it before `prepare` or before `gh pr ready` both satisfy the criteria.
- `<project-dir>/../..` is the state dir, which is where `next.py` reads REPO.md.
- The `merge.sh` callers outside tests are all prose. Only `test_merge.py` runs `run`, and Scope covers its fake `gh`.
- Item 17. The "launch no agent" exception covers the open-PR pass step 4 and Mode `merge` step 3, and Scope edits both. I searched the other statements ("launch no", "no gate") and they are babysitter, gate, or Behind-PR statements that stay true.
- Item 15. The `baseRefName` assumption is listed.
- Invariants, Risk `high`, and no open questions.

## Notes
- The `MANAGE_LIMIT` budget (net size at or under base, with about 628 bytes of headroom) while adding five or more new statements is tight. The implementer must compress neighbouring prose. It is testable, so it stays.

## Spec gaps
- Acceptance criteria 7 and Scope (untested hotspot, high risk) - a stacked child merged in the same open-PR pass is judged only by manage.md prose. That prose says to call `checks-evidence.sh` at the child's rebased head and to pin that same head. A wrong implementation reuses the parent's evidence or the pre-rebase head. It merges code whose checks were never judged, and a merge is not undone by a revert on the base. Criterion 7 is met only by "Review reads every site". The `merge.sh` base guard does not cover this. It only stops a child merging into its parent's branch. Likewise the bottom-up order is prose-only, although the `next.py` hold-back makes it safe for Mode `merge`. An implementer would not know what test fails when the evidence head and the pin diverge. Proposed fix: move the evidence-to-pin decision into tested code. For example, have a script the prose calls (such as a `checks-evidence.sh` mode, or a new helper) print the pin together with the evidence, and add a test that fails when the pin printed differs from the head the evidence was read at. Or narrow the ticket so the open-PR pass merges only candidates whose `dependsOn` rows are all already `integrated` at the start of the pass, and a child freed by a same-pass merge waits for the next pass. That removes the same-pass child path, which is the untested hotspot, and Scope's same-pass paragraph shrinks.

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=0

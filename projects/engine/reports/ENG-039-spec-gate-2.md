# ENG-039 spec gate 2

Verdict: READY

Read at origin/main: scripts/drive-loop.sh (fingerprint), tests/acceptance/test_drive_loop.py, commands/manage.md (Fresh-session loop, Stale PR body, Auto-merge, Final summary), agents/tech-lead.md step 3, CHANGELOG.md, INVARIANTS.md, REPO.md criticalPaths.

The three gaps from gate 1 are closed:
1. The head-moved line is logged once per file, with a stated owner route (patch the body by hand and delete the file, or a later tech-lead update run). Both routes close the item.
2. GitHub's comment rendering and the Merge risk and rewrite non-impact are now in Unverified assumptions, and criterion 4 states that the comment line is not part of the Merge risk or Review focus content.
3. A fixed `resolved: PR #<n>` marker and an open rule across all `reports/run-*.md` are defined, and criteria 7 and 8 can be checked against them.

Checks passed:
- Names and quotes match the code: the fingerprint inputs, the `*-rca.md` glob, the three-input sentence in Fresh-session loop, the "Stale PR body" and "no stale-body file exists" wording in Auto-merge, and the stub's `changed` key.
- No test or doc depends on the change. The only other mentions of the stale-body file are CHANGELOG line 7 and agents/tech-lead.md, which Scope covers. docs/guide.md and the drive-loop.sh header carry no input list.
- Criteria hold in the end state and none pins a stale count or a code search.
- Invariants fit (Merging stays gated; Rules agree across agents). Diagram present. On merge is `none`. Open questions are none. Risk `high` is defensible because the change touches the Auto-merge gate.
- No schema validation is involved, and no other open ticket removes or replaces this code.

Notes (non-blocking):
- A failed retry still logs a `needs-you:` line at each check point while the file stays and the SHA matches. The open rule keeps that from changing Needs you or Auto-merge, but the log can repeat the line. If the implementer wants parity with the head-moved once-per-file rule, a skip when an unresolved failed-retry line for that PR and file exists is cheap. The ticket does not require it.
- The delete-a-stale-body-file test case needs the file created before the loop starts. Setup is the implementer's choice.

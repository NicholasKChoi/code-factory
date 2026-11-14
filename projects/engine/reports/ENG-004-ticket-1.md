# ENG-004 ticket author report 1

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-004-checkout-sh-scratch-and-clean.md` (ticket-lint clean).

Summary: "Add scratch and clean to checkout.sh". Feature, M1, scripts, Risk standard (as directed), about 150 lines of bash. Depends on ENG-003, which must be `integrated` (stated in Context: acceptance-test extends `test_checkout.py`, and the helpers live in ENG-003's script). Covers M1.4 (`scratch`) and the scratch and clean rows of M1.2. Only `scripts/checkout.sh` and `CHANGELOG.md` change.

Criteria cover:
- `scratch`: each `<ref>` form, config tags (`code-factory.checkout=scratch`, `code-factory.project`), clone contents, listed branch fetch, never reused, exit 3/2/5/1 cases, and the origin-fallback.
- `clean`: every row of the design table, including the slug-prefix trap, ARCHIVE.md and cross-project live-row precedence, depth 2 for `debug/<id>`, and the `remove failed` line.
- Cross-cutting: no `.git/worktrees`, no `gh` call, idempotence, and unchanged `task`/`fetch`/`remove`.

Diagrams: a data-flow flowchart (crosses components) and a read/act/record flowchart for `clean`'s per-entry decision.

Notes:
- ENG-003 has not merged, so `checkout.sh` is not at origin/main (d0b15a2). The ticket describes ENG-003's end state by role (shared helpers for validation, tmp dir and `mv -T`, clone config, origin fallback, per-branch forced fetch) because ENG-003 does not fix helper names. The implementer finds the names in its branch.
- Risk: the manager said standard. `clean` deletes directories and `scratch` has ordering (fetch before resolve), but no strongModelTrigger applies clearly, since both are guarded by explicit keep rules and exit 3 before any change. The manager may raise it if it wants.
- Scope item 4 handles the one test interaction found: ENG-003's usage test may use `scratch` or `clean` as its unknown subcommand.
- The design's `kept <path> (remove failed)` line is not in its stdout table but is in the `clean` rules, so I included it.
- `graph.sh list` works on ARCHIVE.md: I checked that `archive` copies the table header.

Open questions: none.

Overlaps: none with ENG-001/002. ENG-003 and the later `convert` ticket (D) also touch `checkout.sh`'s header and dispatch, so the second to merge rebases, as the plan says.

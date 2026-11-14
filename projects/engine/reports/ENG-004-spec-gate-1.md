# ENG-004 spec-gate 1

Verdict: NEEDS_SPEC

Base read: `origin/main` has no `scripts/checkout.sh`. ENG-003 has no local branch and is `draft`, so ENG-003's
helpers could not be spot-checked. I checked the ticket against design/M1.md, `scripts/graph.sh`, and the
ENG-001 ticket. Scope names only ENG-003's script (new there) plus `CHANGELOG.md`, so scope is grounded
as far as it can be before ENG-003 lands. `graph.sh list` and `archive` exist as the ticket assumes (the
archive copies the table header). ENG-001 does define `add_row`, `stub_gh`, and `legacy_worktree`.

## Gaps

1. **Acceptance criteria (`.tmp-<slug>-*` clean) - owner (design/ENG-003 naming)** - The criterion has the test
   pick slugs where one is a prefix of the other and expects a bare-prefix match to fail. ENG-003 names tmp
   dirs `.tmp-<slug>-<leaf>-XXXXXX`, and `<leaf>` (a branch basename or scratch name) routinely contains `-`.
   `.tmp-eng-x-review-AbC123` parses as slug `eng`, leaf `x-review`, and equally as slug `eng-x`, leaf `review`.
   No name-matching rule satisfies both the design ("other slugs' tmp dirs are untouched") and this criterion, so
   the implementer would guess. Proposed fix: change the tmp naming in ENG-003/design to a delimiter a slug
   cannot contain (for example `.tmp-<slug>.<leaf>-XXXXXX` if slugs forbid `.`), or write the project slug into
   the tmp clone's git config first and have `clean` read it. Then state the matching rule in this ticket.
   Otherwise drop the prefix-slug test and say `clean` matches the exact slug followed by the delimiter.
2. **Risk - understated** - `Risk: standard`, but a `strongModelTriggers` item applies: "the order of operations
   a result depends on". The ticket's own criteria pin it (`scratch` must fetch listed branches before
   resolving `<ref>`; `clean` decides on removal under a live-row-wins rule across all projects, with
   `rm -rf`). ENG-003 is `high` for the same script. Proposed fix: set `Risk: high` (and the TASK-GRAPH row
   matches), or state in the ticket why the ordering is not a trigger.
3. **Scope, `scratch` existing-path handling - undefined case** - Design says to remove any existing
   `<root>/<name>`, and only a task checkout (exit 2) or legacy worktree (exit 5) is protected. A scratch name
   such as `debug` is valid under the name rule, and `<root>/debug` is a plain dir (no `.git`) that holds task
   checkouts `debug/<id>`. "Remove the leftover" would `rm -rf` live task checkouts. Proposed fix: add a rule
   and criterion: an existing path without `.git` that contains a checkout (or any dir that is not a scratch
   clone or tmp leftover) exits 2 and is left intact; only a `.git` dir tagged `scratch`, or a dir with no
   checkout inside, is replaced.
4. **Scope, `clean` entries with no tag - undefined case** - The design's `clean` table has no row for a
   clone whose config lacks `code-factory.checkout` (or has `scratch` without `code-factory.project`), and the
   reason list is closed. The implementer must choose between removing and keeping it. Proposed fix: state it
   (for example `kept <path> (no checkout tag)`, never removed) and add a criterion; keep the design's reason
   list in step.

## Notes

- Design's stdout contract lists the `clean` reasons as `live row`, `debug branch`, `no graph row`,
  `legacy worktree`, but Behavior rules (and this ticket) also print `kept (remove failed)`. Add it to the
  Contracts table so the prompt ticket copies the full set.
- How `clean` derives a task checkout's branch is not stated here (design: the path under `<root>`). A valid
  branch with three or more segments sits deeper than the depth-2 scan and would never be seen. Say whether
  that is accepted.
- Rows with an empty `branch` cell should be skipped when building the live set; worth one sentence.
- The fixture has one project (`test`). The "another project" and prefix-slug criteria need a second
  `projects/<slug>/TASK-GRAPH.md` made by hand in the test; fine, but say so.
- Criteria avoid pinned counts and quoted code names. Unverified assumptions list looks adequate.
- Scope's reliance on ENG-003 helpers could not be checked against code; re-check once ENG-003 has a branch.

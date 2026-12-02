# <Project title>: Task graph

Structured rows only. Narrative lives in the ticket file.

A literal `|` in a cell is written `\|` and read back as `|`. An unescaped `|` adds a cell, and every
script that reads the table fails naming the line. `graph.sh add` and `set` refuse any value containing
`|`, escaped or not, so a title passed to `graph.sh` avoids the character.

Statuses: `draft` → `spec_ready` → `ready` → `in_progress` → `needs_review` → `reviewed` → `tested`
→ `in_review` → `awaiting_merge` → `integrated`. Side states: `needs_spec`, `rework`, `bounced`,
`blocked`, `superseded`, `discarded`.

| id | title | milestone | criteria | component | risk | dependsOn | relatesTo | branch | branchTip | status | reworkCount | pr | ticket |
|----|-------|-----------|----------|-----------|------|-----------|-----------|--------|-----------|--------|-------------|----|--------|

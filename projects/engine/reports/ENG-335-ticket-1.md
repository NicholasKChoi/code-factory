# ENG-335 ticket report

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-335-triage-cap-digest.md`

Summary: "Cap open triage questions, file the overflow as one digest, and make `triage.auto` a per-tag map". Component scripts, Feature, M8, risk high (existing REPO.md contract changes, board-lock ordering, migration, more than 250 lines). Size 560, kept as one unit because the REPO.md map replaces a boolean that `references/manage/intake.md` reads, so template, migration, script, and prose must land together. Depends on ENG-331 (item class) and ENG-332 (`digest` field). The ticket covers the seven decision-table rows, the 5/3/10 case, the re-run, the lock failure, `[triage each]`, `scope: true`, the legacy `auto: true|false` readers, the `answers.py` digest rule (three labels, gone entries, whole item gone), marker removal on a later Triage tap, the migration's seven input forms, the template block, and the `test_load_budget.py` cap (not raised).

Diagram: one Mermaid flowchart (crosses REPO.md, script, BACKLOG.md, board, answers.py).

Type: launch Type was Feature or Chore, and I wrote Feature (owner-visible behavior changes).

Open questions: none.

Notes for the manager:
- Added a `slots: <n>` stdout line to `apply` (before the tally). The design says the manager files a follow-up group question "only while `apply` printed an ask slot to spare" but lists no line that says so. The line is used only by `intake.md`.
- The design says `filed` is "the digest"; the ticket makes a digest count once in `filed` (like a follow-up group question) and updates the `backlog.py` tally header.
- `commands/init.md` has no triage field list at the base, so no edit there, although the outline lists it.
- `backlog.tag` already ignores a `[triage each]` marker, because its regex matches the tag words only. So I wrote no criterion for it, since it cannot fail at the base. The criterion is that a later Triage tap removes the marker.
- The migration number is left to build time (ENG-332 may take 025).
- Lint warnings left standing: `sibling-overlap` with ENG-333 on `docs/guide.md` (a `hubFiles` entry in REPO.md, so conflicts are mechanical); `loc` (explained in the LOC line); `review-only` on the prose-only docs criterion (text no test can run).

## Out-of-scope findings

None.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-335-triage-cap-digest.md
risk: high
questions: 0

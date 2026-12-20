# ENG-254 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-254-rework-py-append.md

Summary: "Add scripts/rework.py append, the Rework section writer for the manager and the driver". Feature, component scripts, Milestone M6 (M6.6, M6.5), Risk standard, about 220 LOC (about 200 moved from `scripts/run-pass.py` plus a thin CLI). Depends on ENG-246 (`state.graph`). Scope: new `scripts/rework.py` (CLI and importable `append`, exit codes 0/2/3/4 per the design plus the DQ7 default); `run-pass.py` drops `rework_sections`, `latest_rework`, `criteria_items`, `apply_criteria` and imports them by path, keeping the cap and re-spec threshold checks and its handoffs; `commands/manage.md` Rework in place steps 1 and 2 become the call plus exit table, hand-written path kept for gates without a report; `run-pass.py` header and `docs/guide.md` wording checked. Criteria cover N from sections, Source line and passed tips, suite group and `sha:`, `criterion:` rewrites and the past-the-list exit, `--text`/`--rebase` leaving `reworkCount`, exits 2/3/4, run-pass behavior unchanged (single row set), and the manage.md prose.

Type: launch said Feature or Chore as warranted; written Feature (adds a new CLI under a milestone).

Diagrams: none (single-component, outside the core control loop).

Open questions: none.

Design deviation to note (designer may want to amend `design/M6.md`): the design heading `(<gate>[, text|rebase])` conflicts with `ticket-lint.py` `REWORK_RE`, which accepts only `(<gate>)` or `(<gate>, text)`, and with manage.md's `(rebase)` form. The ticket has `--rebase` write the gate as `rebase`, i.e. `(rebase)`, and a criterion lints each heading form.

Other notes:
- Design says `rework.py` takes `<gate>` for the report's agent; the ticket maps review, acceptance-test, suite to the `verdict.parse` agent.
- Lint warnings left standing: `sibling-overlap` against ENG-247, ENG-248, ENG-249. They name `commands/manage.md`, `scripts/run-pass.py`, and docs only as pointers in other sections (Batch gate, Load state, Drive/next/Checkouts), and ENG-249 lists Rework in place as out of scope. I left Depends on ENG-246 only so they can run in parallel; merges in `manage.md` touch different sections. `path:` messages were removed by rewording references to the new script; the `review-only` warning is on the manage.md criterion, which is prose and keeps its review-checked form.
- manage.md size: not measured here; the plan estimates -2.2 KB. `MANAGE_LIMIT` is untouched (outline J).
- No scratch checkout made; code read at `origin/main` (ENG-246 had no branch yet, so `state.graph` names come from its ticket Scope).

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-254-rework-py-append.md
risk: standard
questions: 0

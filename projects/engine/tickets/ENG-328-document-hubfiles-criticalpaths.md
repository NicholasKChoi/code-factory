# ENG-328: Document hubFiles and criticalPaths in the guide

- **Type**: Docs
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable; State upgrades are never skipped (the lint matches them on files Scope only reads; only `docs/guide.md` changes)
- **Unverified assumptions**: none
- **LOC estimate**: 20 (prose lines in `docs/guide.md`; no business logic)
- **Depends on**: ENG-327
- **On merge**: none
- **Source**: BACKLOG.md `(docs)` item `Document hubFiles and criticalPaths in the guide` (from ENG-327)

## Context

`docs/guide.md`, which CONTEXT.md names as the full reference for pipelines, gates, and state files, mentions neither `REPO.md` `hubFiles` nor `criticalPaths`. An owner who fills them in has no account there of what they change or which list forms the scripts accept.

## Scope

`docs/guide.md` only. The `### Settings` table (which already lists other `REPO.md` fields) or a short passage next to it is the natural place; the accepted list forms need more room than a table cell. Describe the end state of ENG-327 for the list forms, not today's reader.

Claims to add, with the code each describes:

1. **`hubFiles`** (`scripts/ticket-deps.py` `main`; `pipelines/standalone.md` `## ticket` and `pipelines/docs.md` `## ticket`, the callers). It names files that many tickets edit. When the standalone or docs ticket stage adds dependencies from shared files, a listed file adds none, whether the share comes from the other ticket's Scope or from its PR's files; the conflicts are left to the rebase agent. The field governs only that step: a `Depends on` the ticket agent sets itself (`agents/ticket.md` `## Explore first`) and the `sibling-overlap` warning of `scripts/ticket-lint.py` do not read it.
2. **`criticalPaths`** (`templates/REPO.md` comment on the field; `commands/manage.md` "Risk and model choice"; `agents/tech-lead.md` "Merge risk and review focus"; `scripts/ticket-lint.py` `spec_checks`, rule `critical-path`). It names code whose change makes a ticket high risk (strongest model, every gate) and its PR at least medium merge risk. An entry with `symbols` applies when the change alters what a listed symbol decides or its signature; an entry without applies to any non-test change in the file. For a ticket below `high` whose Scope names a listed file, the lint reports an error when the entry has no `symbols` and a warning when it has them.
3. **Accepted list forms** (`scripts/ticket-lint.py` `read_critical_paths`, as ENG-327 leaves it), for both fields:
   - a one-line flat list of paths, bare or quoted, which carries no symbols;
   - a block list of bare path strings or `- path:` entries, an entry taking an optional one-line `symbols:` list;
   - an empty list, including `[]` and an empty quoted string;
   - any other form is rejected with an error naming the field, not read as empty. Say which run fails: the dependency step for `hubFiles`, the ticket lint's `--spec` run for `criticalPaths`.
4. **Path matching** (`scripts/ticket-deps.py` `main`; `scripts/ticket-lint.py` `spec_checks` and `scope_paths`). Both scripts compare a listed path with a ticket's or PR's path as exact strings, so they expand no glob. The guide must not suggest that a glob entry is matched by either script.

Search of `docs/`, `README.md`, `templates/`, `references/`, `agents/`, `commands/`, `pipelines/`, and the script headers: no existing statement becomes untrue, since this change only adds text. The `docs/guide.md` "Spend where the risk is" rule stays true. The tests are unaffected: nothing runnable changes.

**Out of scope:** any script, prompt, template, or `README.md` change; glob matching in the scripts; other `REPO.md` fields.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] The guide says that `REPO.md` `hubFiles` names files whose sharing adds no ticket dependency, limited to the dependency step of the standalone and docs ticket stage, and does not claim it removes a dependency the ticket agent sets or the `sibling-overlap` warning; review reads this against `scripts/ticket-deps.py` `main` and `scripts/ticket-lint.py`.
- [ ] The guide says that `REPO.md` `criticalPaths` names code whose change makes a ticket high risk and its PR at least medium merge risk, and distinguishes an entry with `symbols` from one without; review reads this against `templates/REPO.md`, `commands/manage.md`, and `agents/tech-lead.md`.
- [ ] The guide states which list forms each field accepts and that another form is rejected with an error, not read as empty; review reads every form named against `scripts/ticket-lint.py` `read_critical_paths` at the branch tip.
- [ ] No sentence in the guide says or implies that `ticket-deps.py` or `ticket-lint.py` matches a glob entry; review reads this against `spec_checks` and `ticket-deps.py` `main`.
- [ ] Only `docs/guide.md` changes.
- [ ] No INVARIANTS.md regressions

## Open questions

none

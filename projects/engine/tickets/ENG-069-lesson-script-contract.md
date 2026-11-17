# ENG-069: Append the script-contract lesson to LESSONS.md

- **Type**: Docs
- **Component**: templates
- **Milestone**: none
- **Priority**: standard
- **Risk**: low
- **Invariants**: none
- **Unverified assumptions**: none
- **LOC estimate**: 0 (one LESSONS.md entry of about six lines; no code)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item tagged (docs), from `projects/engine/retros/retro-2026-11-16.md` pattern 3

## Context

Tickets that add a script, or a prompt call to one, repeatedly passed spec-gate with the script's stdout forms, exit codes, caller behavior, or `allow.sh` rule group missing or wrong, and the gap surfaced as re-specs and reworks later. The retro proposed a LESSONS.md entry so every ticket author and spec gate applies the rule.

**State-dir edit.** `LESSONS.md` lives in the state dir (`$FACTORY_DIR/LESSONS.md`), not the code repo. The change has no code-repo diff, so there is no branch or PR; the manager may apply it directly.

## Scope

- Append one entry to `$FACTORY_DIR/LESSONS.md`, after the existing entries, in the file's header format (rule, `Why:`, `Paths:`, `Retire when:`). Use the retro's proposal text (retro-2026-11-16.md, pattern 3, "Proposal (repo)") as the content:
  - Rule: a ticket that adds a script, or a prompt call to one, states the script's stdout line forms, every exit code and its meaning, what each caller does on each exit, and the `allow.sh` rule group a headless pass needs for the call (or that the call stays unallowed and what the pass does when denied).
  - Why: the evidence named in the BACKLOG item (ENG-051 Re-specs 5-7 and Q61, ENG-062, ENG-049 Reworks 3-4, ENG-021 Rework 1).
  - Paths: `scripts/**, commands/**, agents/**, pipelines/**`.
  - Retire when: `tests/acceptance/test_allow_coverage.py` lands (drop the allow clause; keep the rest).
- Append only this entry. Two sibling items edit the same file and are ticketed separately; leave their entries and every existing entry untouched.

**Out of scope:** any other LESSONS.md entry, code, templates, or the spec-checklist; creating `test_allow_coverage.py`.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `$FACTORY_DIR/LESSONS.md` has one new entry, appended after the existing entries, whose rule names all four items: stdout line forms, every exit code and its meaning, what each caller does on each exit, and the `allow.sh` rule group a headless pass needs (including the stays-unallowed alternative).
- [ ] The entry carries `Why:` with the evidence tickets, `Paths:` with the four globs, and `Retire when:` naming `tests/acceptance/test_allow_coverage.py`, matching the header format of the existing entries.
- [ ] All pre-existing entries are byte-identical to before the edit.
- [ ] No INVARIANTS.md regressions

## Open questions

none

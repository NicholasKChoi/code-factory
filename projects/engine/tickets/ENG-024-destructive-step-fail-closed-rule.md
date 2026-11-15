# ENG-024: Add the fail-closed rule for destructive-step guards to the Scripts checklist and LESSONS

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: none
- **Unverified assumptions**: none
- **LOC estimate**: 0 (no code change; about 12 lines of state-file text applied through On merge)
- **Depends on**: none
- **On merge**: REPO.md `## Review checklist` `### Scripts`: add the destructive-step bullet from Scope; LESSONS.md: append the "fails closed" entry from Scope
- **Source**: BACKLOG.md standalone chore (retro 2026-11-15, pattern 2, confidence high); evidence ENG-003 Reworks 1-3, ENG-004 Re-spec 2

## Context

A guard whose input command can fail was written so a failure reads as "clean" (`|| true`, `grep -c` on
empty input, no `wait $!` after a process substitution), and a destructive step then ran. This cost
ENG-003 three reworks and ENG-004 a re-spec, because no checklist or lesson told the implementer or review
to sweep the class in one pass (`retros/retro-2026-11-15.md`, pattern 2).

## Scope

The change is to factory state files, not to the code repo, so it lands through `On merge` and the
branch diff is empty or limited to a CHANGELOG note if the implementer judges one is warranted.

- `$FACTORY_DIR/REPO.md`, `## Review checklist`, `### Scripts`: add one bullet after the `git add -u`
  bullet, taken from the retro: for each destructive step (`rm -rf`, `reset --hard`, a forced fetch,
  checkout, or move over files), list every command whose output decides it and check that a failure of
  each one stops the step with a non-zero exit: no `|| true`, no `grep -c` or empty-output test standing
  in for an exit status, and `wait $!` after a process substitution. Report every site in one round.
- `$FACTORY_DIR/LESSONS.md`: append one entry in the file's format: a check that guards a destructive
  step fails closed (when the command it reads fails, the script exits non-zero before the step, never
  treats the failure as "nothing found"). Why: ENG-003 Reworks 1-3 and ENG-004 Re-spec 2. Paths:
  `scripts/**, migrations/**`. Retire when: a lint or acceptance helper enforces it for `scripts/` (for
  example a shellcheck-backed rule for `|| true` before rm/reset).

**Out of scope:** changing common.md, CLAUDE.md, or agent files; adding the lint or acceptance helper;
reviewing existing scripts for violations.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] After merge, REPO.md `### Scripts` contains the destructive-step bullet, naming `|| true`, `grep -c` or empty-output tests, and `wait $!` after a process substitution, and the section's existing bullets are unchanged.
- [ ] After merge, LESSONS.md holds the fails-closed entry with `Why`, `Paths: scripts/**, migrations/**`, and `Retire when` lines, in the format the file's header comment defines.
- [ ] Pre-existing tests keep their assertions; no script or test changes behavior.
- [ ] No INVARIANTS.md regressions

## Open questions

none

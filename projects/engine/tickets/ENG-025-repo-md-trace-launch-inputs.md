# ENG-025: Extend the REPO.md engine-prompts trace item to inputs a launch does not provide

- **Type**: Chore
- **Component**: agents
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: none
- **Unverified assumptions**: none
- **LOC estimate**: ~3 (one bullet in `$FACTORY_DIR/REPO.md` `### Engine prompts`; no business logic)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md line 21 (retro 2026-11-15, pattern 4; evidence ENG-006 findings, Q9)

## Context

The `### Engine prompts` review checklist in `$FACTORY_DIR/REPO.md` tells reviewers to trace each new step to who runs it and what it reads and writes. It misses the case where a step uses an input the agent's launch or checkout never provides, which ENG-006 hit (`PROJECT_DIR`, a branch, a local ref, or a shell variable from an earlier command that a fresh clone or scratch does not hold). This is a checklist-wording change only; no behavior the owner sees changes.

## Scope

- In `$FACTORY_DIR/REPO.md`, `### Engine prompts`, extend the first bullet ("Trace each new step to who runs it ...") with a sentence saying a step also is a gap when it uses an input its launch or checkout does not provide: `PROJECT_DIR`, a branch, a local ref, or a shell variable set by an earlier command. The sentence tells the reader to check every launcher of that agent (`commands/manage.md`, `commands/init.md`, `pipelines/`) and what a fresh clone or scratch checkout holds. The implementer words it against the existing bullet's style.
- `REPO.md` is untracked state (excluded via `.git/info/exclude`), so there is no CHANGELOG entry, no migration, and no `templates/REPO.md` change: the section text is not in the template (`git grep "Trace each new step"` finds nothing tracked), and no `REPO.md` field or format changes.

**Out of scope:** changing the other `### Engine prompts` bullet, other REPO.md sections, any agent or command prompt, and fixing ENG-006's own findings.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] The `### Engine prompts` section of `$FACTORY_DIR/REPO.md` states that a step using an input its launch or checkout does not provide is a gap, names `PROJECT_DIR`, a branch, a local ref, and a shell variable from an earlier command as examples, and names manage.md, init.md, and `pipelines/` as the launchers to check.
- [ ] The existing bullets of that section keep their meaning, and no other section of `REPO.md` changes.
- [ ] No tracked file in the plugin repo changes.
- [ ] No INVARIANTS.md regressions

## Open questions

none

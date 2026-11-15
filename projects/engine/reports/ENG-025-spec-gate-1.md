# ENG-025 spec gate 1

Verdict: NEEDS_SPEC

## Gaps

1. Scope / Acceptance criteria 1 - the change is already in place. `$FACTORY_DIR/REPO.md` lines 150-154 (`### Engine prompts`, first bullet) already contain the sentence: "So is a step that uses an input its launch or checkout does not provide (`PROJECT_DIR`, a branch, a local ref, a shell variable from an earlier command): check every launcher of that agent (manage.md, init.md, pipelines/) and what a fresh clone or scratch holds." Criterion 1 holds before any work, so it cannot fail, and an implementer has nothing to build. Fix: close the ticket as already done (manager marks it done or dropped in TASK-GRAPH, no PR). If the owner wants different wording, the ticket must say what is wrong with the present text. Owner decision.

2. Source - the reference is stale. `BACKLOG.md` has 17 lines; there is no line 21, and no entry mentions launch inputs. The entry was probably removed once the REPO.md edit was made directly. Fix: cite the retro entry rather than a line number (line numbers go stale), or drop the ticket.

3. Mechanics - the deliverable is an untracked state file (REPO.md is excluded by `.git/info/exclude`). The ticket has no PR-able diff, so the factory's PR, review, and CI flow cannot verify "No tracked file in the plugin repo changes". This is consistent with gap 1: the work belongs to a direct state edit, not a ticket.

## Notes

- Checked: the launchers named exist (`commands/manage.md`, `commands/init.md`, `pipelines/*.md`). Risk low, Invariants none, On merge none, and Unverified assumptions none are all fine. No CHANGELOG or migration is needed, since REPO.md is untracked and no field or format changes. "No INVARIANTS.md regressions" is boilerplate and harmless.
- No scratch checkout was made; everything was read from the REPO.md state file and `origin/main`.

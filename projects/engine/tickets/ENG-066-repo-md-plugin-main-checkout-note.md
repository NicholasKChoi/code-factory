# ENG-066: Note in REPO.md that merged plugin changes need an owner pull of main

- **Type**: Docs
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: none
- **Unverified assumptions**: none
- **LOC estimate**: 0 (one bullet added to the state-dir `REPO.md`; no business logic)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md (docs) item; projects/engine/retros/retro-2026-11-16.md pattern 8

## Context

The plugin runs from this repo's main checkout, which only the owner updates (CLAUDE.md: work directly on `main`). Reconcile records `lastBaseSha` from origin but never asks for a pull, so merged engine fixes stay unloaded (#97 and #105-#112 on 2026-11-16; previously Q8). A note in REPO.md tells every manager pass to file one handoff.

**State-dir edit.** The target, `$FACTORY_DIR/REPO.md`, lives in the state dir (state branch), not the code repo. The Docs implementer edits it in the state dir, so the code repo diff may be empty and code-repo gates may have nothing to run on. If gates cannot run on it, the manager applies the edit directly.

## Scope

- `$FACTORY_DIR/REPO.md`, section `## Conventions not captured in styleSources`: add one bullet stating the rule below. Claim being added (the retro's proposed text is the starting point; the implementer words it):
  - The plugin runs from this repo's main checkout, which only the owner updates.
  - When reconcile records a merge that changed any plugin directory (`commands/`, `agents/`, `pipelines/`, `references/`, `scripts/`, `migrations/`, `templates/`, `bot/`, `hooks/`) and the code repo's HEAD is not the new base tip, it files one handoff asking the owner to pull main (`git pull --ff-only`), plus restart the bot if `bot/` changed.
  - One open item at a time: later merges update its list of merged PRs instead of filing another.
- The directory list is verified against the code repo's top-level dirs (`hooks/`, not `hook`, which is the PROJECT.md component name).

**Out of scope:** changing `commands/manage.md` or any script to file the handoff automatically (the note makes the manager do it by reading REPO.md); a `stateVersion` bump or migration (a prose bullet in a conventions section changes no field or format); other retro proposals.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `$FACTORY_DIR/REPO.md` `## Conventions not captured in styleSources` contains one new bullet that states: the plugin runs from the main checkout only the owner updates; the trigger (a recorded merge changing a plugin dir while the code repo HEAD is not the new base tip); the single "pull main" handoff, with the bot restart when `bot/` changed; and one open item updated rather than refiled.
- [ ] The bullet's directory list matches the code repo's top-level plugin directories at the base.
- [ ] The existing bullet in that section is unchanged, and no other REPO.md field or section changes.
- [ ] `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/ticket-lint.py` is unaffected; no code file in the code repo changes (an empty code diff is expected).
- [ ] No INVARIANTS.md regressions

## Open questions

none

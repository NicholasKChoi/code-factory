# ENG-066 spec gate 1

**Verdict**: READY

Checked at origin/main:
- Target section `## Conventions not captured in styleSources` exists in `$FACTORY_DIR/REPO.md` (line 195) with one bullet (line 197), as the ticket says.
- All nine listed dirs exist at the code repo's top level: commands, agents, pipelines, references, scripts, migrations, templates, bot, hooks.
- Reconcile does record `lastBaseSha` (commands/manage.md:778). Handoff filing exists (Mode: drive, Handoffs), so the note is actionable.
- Retro pattern 8 exists (retro-2026-11-16.md:255).
- Risk low and Docs type are consistent; no invariants, no code, no stateVersion or migration needed; On merge `none` is well-formed; no external-service assumptions.

## Gaps
none

## Notes
- "code repo's HEAD" in the trigger is the main checkout's HEAD. The implementer should word it that way to avoid ambiguity.
- The criterion `ticket-lint.py is unaffected` is trivially true for a state-dir edit; harmless.
- The directory list is a closed list that may go stale when a new plugin dir is added. Acceptable here because the ticket pins it to the base and it is a doc, but the bullet could say "any top-level plugin directory (for example ...)".

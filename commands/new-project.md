---
description: Start a code-factory project - interview the owner for purpose, invariants, scope, and the first milestone, scaffold the project files, then start the milestone pipeline.
argument-hint: "<slug>"
---

# code-factory: new project

Slug: `$ARGUMENTS` (lowercase, dashes). Ask for one if empty.

```bash
FACTORY_DIR=$(bash "${CLAUDE_PLUGIN_ROOT}/scripts/locate.sh")
PROJECT_DIR="$FACTORY_DIR/projects/$ARGUMENTS"
```

If `$FACTORY_DIR/REPO.md` is missing, tell the user to run `/code-factory:init` and stop. If
`$PROJECT_DIR` exists, stop and say so.

This is the milestone pipeline's first stage. Read `${CLAUDE_PLUGIN_ROOT}/pipelines/milestone.md`
and run stage `project` with the manager's rules (`${CLAUDE_PLUGIN_ROOT}/commands/manage.md`), then
go on to stage `0 criteria` for M1 in this session. With `questionBoard` true, the owner can leave
once stage 0 files the criteria confirmation; with `driveOnAnswer` the answer carries M1 on.
Otherwise finish M1's stages here and point the user at `/code-factory:manage <slug> run`.

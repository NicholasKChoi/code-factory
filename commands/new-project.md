---
description: Start a code-factory project - interview the owner for purpose, invariants, scope, and the first milestone, scaffold the project files, then plan the milestone into tickets.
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

## 1. Interview

Ask in small groups, and accept a pasted design doc or link in place of answers. Read any doc they
point at before asking more.

1. Title, one-paragraph purpose, owner, components involved.
2. Ticket id prefix and branch prefix (suggest from the title).
3. Invariants: rules no change may break. For each, the likely way it gets broken.
4. Key surfaces: schemas, APIs, metrics, config with exact names.
5. Out of scope, and open questions the owner has not decided.
6. First milestone: outcome, exit criteria (and whether each is code, ops, or evidence), delivery
   sequence, safety concerns.

Do not invent answers. Leave a section with a TODO marker when the owner has none yet.

If `$FACTORY_DIR/BACKLOG.md` has items, show them and ask which belong to this project. Pass the chosen
items to the planner in step 3 as required outlines, and remove them from BACKLOG.md.

## 2. Scaffold

Copy each template from `${CLAUDE_PLUGIN_ROOT}/templates/` into `$PROJECT_DIR/` and fill it:
`PROJECT.md`, `CONTEXT.md`, `INVARIANTS.md`, `spec-checklist.md`, `MILESTONES.md`, `TASK-GRAPH.md`.
Create `tickets/`, `plans/`, `design/`, `retros/`, an empty `LESSONS.md` (`# Project lessons`), and
`checkpoint.json` containing `{"openPRs": {}, "retro": {}}`.

Set `questionBoard: true` in PROJECT.md when `~/.config/code-factory/discord.env` exists, so owner
questions go on the Discord board instead of polls from step 3 on; otherwise leave it false and
mention the README's Answering questions from Discord. The interview above stays in chat.

Turn each invariant into a spec-checklist item too, phrased as something checkable in a diff.

Show the user INVARIANTS.md and the milestone's exit-criteria table, and ask them to confirm.

## 3. Design, plan, and ticket the first milestone

Follow the manager's `milestone <id>` mode (`${CLAUDE_PLUGIN_ROOT}/commands/manage.md`) from step 1, since the
criteria were just confirmed: designer, owner
approval, planner, tickets, then one round of owner questions routed per its Owner answers section.
Assign ticket ids `<idPrefix>-001` upward in dependency order.

## 4. Commit

Commit the state dir (`code-factory: new project <slug>`), push if `pushState` is true, and point the
user at `/code-factory:manage <slug> run`.

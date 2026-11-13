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
3. Invariants: show `$FACTORY_DIR/INVARIANTS.md` (rules every project already shares) and ask what
   this project adds. For each, the paths it guards and the likely way it gets broken.
4. Key surfaces beyond those in `$FACTORY_DIR/CONTEXT.md`: schemas, APIs, metrics, config with exact
   names.
5. This project's out of scope, and open questions the owner has not decided.
6. First milestone: outcome, exit criteria (and whether each is code, ops, or evidence), delivery
   sequence, safety concerns.

Do not invent answers. Leave a section with a TODO marker when the owner has none yet.

If `$FACTORY_DIR/BACKLOG.md` has items, show them and ask which belong to this project. Pass the chosen
items to the planner in step 3 as required outlines, and remove them from BACKLOG.md.

## 2. Scaffold

Copy `PROJECT.md`, `MILESTONES.md`, and `TASK-GRAPH.md` from `${CLAUDE_PLUGIN_ROOT}/templates/` into
`$PROJECT_DIR/` and fill them; purpose, decisions, open questions, and this project's out of scope go
in the PROJECT.md body. Create `tickets/`, `plans/`, `design/`, `retros/`, and `checkpoint.json`
containing `{"openPRs": {}, "retro": {}}`.

What is true of the code goes in the repo layer, shared with every project: append the new invariants
to `$FACTORY_DIR/INVARIANTS.md`, key surfaces and design docs to `$FACTORY_DIR/CONTEXT.md`, and
repo-wide out of scope to its Out of scope section. Copy any of these, or `spec-checklist.md`, from
the templates first if missing. Give each new invariant a `Paths:` line.

When `~/.config/code-factory/discord.env` exists, owner questions go on the Discord board once this
command finishes: set `questionBoard: true` in PROJECT.md in step 4. Until then the owner is at the
terminal, so every question here, including step 3's, is asked in chat. Without the file, leave it
false and mention the README's Answering questions from Discord.

Turn each new invariant into a `$FACTORY_DIR/spec-checklist.md` item too, phrased as something
checkable in a diff, with the same `Paths:`.

Show the user the invariants you added and the milestone's exit-criteria table, and ask them to
confirm.

## 3. Design, plan, and ticket the first milestone

Follow the manager's `milestone <id>` mode (`${CLAUDE_PLUGIN_ROOT}/commands/manage.md`) from step 1, since the
criteria were just confirmed: designer, owner
approval, planner, tickets, then one round of owner questions routed per its Owner answers section.
`questionBoard` is still false here, so every question is asked in chat.
Assign ticket ids `<idPrefix>-001` upward in dependency order.

## 4. Commit

Set `questionBoard: true` in PROJECT.md now if step 2 found `discord.env`.
Commit the state dir (`code-factory: new project <slug>`), push if `pushState` is true, and point the
user at `/code-factory:manage <slug> run`.

# ENG-113: Name the runtime file behind each Flow box in docs/guide.md

- **Type**: Docs
- **Component**: pipelines
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: No owner answer is lost (its `bot/**` path matches the files the guide will name; the ticket changes no code)
- **Unverified assumptions**: none
- **LOC estimate**: 0 (docs only: `docs/guide.md` How it works, Flow; about 20 lines of prose and diagram labels)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "(docs) docs/guide.md Flow omits the runtime files behind its boxes" (owner via session, 2026-11-21)

## Context

`docs/guide.md` Flow draws the pipeline as boxes (`SLASH`, `BOARD`, `CRON`, `LOOP`, `NEXT`, `DISC`, `TRI`, `GATES`, `PR`, `INIT`, `NEW`, `UP`, `RETRO`) but names the file behind only `drive-loop.sh` (`LOOP`). A reader tracing a broken step cannot tell which file runs it. The guide is the repo's full reference (CONTEXT.md Design docs table: pipelines, gates, state files, the board), not the source of a contract other tickets use, so the risk is `low`. The change touches the doc only.

## Scope

Docs only: no code, no scripts, no other doc changes. Each claim below is checked against the file at `origin/main`.

- `docs/guide.md`, "How it works", "Flow": make each box, or a short list under the diagram, name the file that runs it, using `file` names a reader can open. Examples of the mapping to establish and verify from the code (not a closed list, and not wording to copy):
  - `SLASH` (`/bug /chore /docs /drive /status`): `bot/slash.py`, which runs `scripts/control.py` (`file`, `drive`, `status`).
  - `BOARD` and `CRON`: the bot process, started by `scripts/question-bot.sh` and run as `bot/run.py`, with every other module under `bot/` (the board and transport sync, the `QUESTIONS.md` reader and editor, the Discord side, backlog intake and the per-user state paths, and the terminal stand-in), each named with its role read from its docstring.
  - `LOOP`: `scripts/drive-loop.sh`; `NEXT`: `scripts/next.sh` and the manager's `commands/manage.md` Mode `next`.
  - `INIT`, `NEW`, `UP`, `RETRO`: the command or pipeline file each runs (`commands/init.md`, `commands/new-project.md` or `commands/manage.md`, `commands/upgrade.md`, `pipelines/retro.md`), plus the scripts the stage calls where the code shows one (for example the upgrade and migrate scripts).
  - `DISC`, `TRI`, `SA`, `DBG`, `MS`, `GATES`, `BATCH`, `PR`: the pipeline file and agent files (`pipelines/*.md`, `agents/*.md`) and the scripts the stage calls (for example `scripts/discovery.sh`, `scripts/graph.sh`, `scripts/push.sh`, `scripts/pr.sh`, `scripts/merge.sh`, `scripts/ci-wait.sh`), checked against what those files actually call.
- Name `scripts/run.sh` (runs a repo command in a checkout with `commands.shellSetup` loaded) and `scripts/serve.sh` (starts, checks, and stops a dev server for review's UI inspection) where the guide describes the machinery agents share, in the Flow section or the section right after it; they are not Flow boxes, so say what uses them rather than drawing them.
- The diagram's existing node ids and edges stay valid Mermaid; labels may grow, and a new legend table or list may follow the diagram. Keep the orange/blue/headless colour legend sentence true.
- Read the rest of `docs/guide.md` (state, bot, drive sections that already cite `scripts/question-bot.sh`, `scripts/control.py`, `scripts/next.sh`, `bot/fake.py`) and do not contradict or duplicate them; link to them instead of restating.
- Check `README.md` for a copy of the Flow description: fix it only if it makes an untrue statement after the change (expected: no change).
- `CHANGELOG.md` `## Unreleased`: one entry.

**Out of scope:** any code or script change; `scripts/serve.sh` (its own ticket); restructuring the Flow diagram's boxes or edges; documenting every script in `scripts/` (only those behind a box, plus `run.sh` and `serve.sh`).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Every Flow box that runs a file names that file or the pipeline or command file it runs, in the diagram labels or a list or table beside it; a reader can open the named file and find the code for that box.
- [ ] `bot/run.py`, `scripts/question-bot.sh`, `scripts/control.py`, `scripts/next.sh`, `scripts/serve.sh`, and `scripts/run.sh` each appear in the Flow section or its following material with the role they have there, and every `bot/` module is named with its role.
- [ ] Each file the guide's Flow names exists at `origin/main` and does what the guide says (the author states the check in the report: each name opened and its header or code compared with the claim).
- [ ] No doc other than `docs/guide.md` (and `README.md` only if it became untrue) changes; no code or script file changes.
- [ ] The Mermaid block still parses (render or a mermaid validator when available, otherwise a read of the diff against the existing syntax; the report says which).
- [ ] Doc wording only: no timings, counts, or measured values are added.
- [ ] No INVARIANTS.md regressions

## Open questions

none

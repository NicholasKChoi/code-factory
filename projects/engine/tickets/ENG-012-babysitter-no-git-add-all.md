# ENG-012: Stop the babysitter staging with `git add -A`

- **Type**: Bug
- **Component**: agents
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: Rules agree across agents (Paths `agents/**`)
- **Unverified assumptions**: none
- **LOC estimate**: ~3 (`agents/babysitter.md` Mechanical fix command and the sentence after it), plus a CHANGELOG line
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item: `agents/babysitter.md:43` stages with `git add -A`, which CLAUDE.md forbids in the code repo (sandbox placeholder dotfiles make it fail)

## Context

The babysitter's mechanical-fix step commits a tool's autofix with `git add -A`. In a sandboxed checkout the sandbox mounts `/dev/null` placeholders over dotfiles (`.bashrc`, `.gitconfig`, `.claude/settings.json`, ...), and `git add -A` fails on them, so the fix is never pushed. Even where it does not fail, `-A` stages anything the tool or the checkout left untracked, which the agent's own "stop if `git status` shows anything you did not intend" check only catches after the fact.

### Cause

`agents/babysitter.md`, section "Mechanical fix", the code block line `git add -A && git commit -m "<what the tool fixed>" && git push origin HEAD:<head>`. Grep at `origin/main` of `git add`, `commit -a`, and `commit -am` over `agents/`, `commands/`, `pipelines/`, `references/`, `scripts/`, `templates/`, `hook/`, and `bot/` finds this as the only staging command anywhere, so no other occurrence needs fixing. Nothing caught it because agent prompts have no tests; the babysitter's mechanical path runs only against a live PR.

## Scope

- `agents/babysitter.md`, Mechanical fix: replace the blanket stage with staging that never adds untracked or placeholder files by accident. Tracked-file fixes (formatter, lint autofix) stage with `git add -u`; a file a tool newly generates (codegen) is named by explicit path after the babysitter has seen it in `git status`. Keep the existing "anything you did not intend: stop and escalate" rule; staging must not make that check unreachable.
- Docs: the paragraph after the code block in `agents/babysitter.md` must still agree with the new command (it refers to `git status`); no other agent, command, pipeline, or reference restates the stage command.
- `CHANGELOG.md`: a line under `## Unreleased`.

**Out of scope:** any other babysitter behavior (verdicts, rerun tally, escalation rules); `scripts/`; adding a test harness for agent prompts.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `agents/babysitter.md` Mechanical fix stages tracked changes with `git add -u` and new tool-generated files by explicit path, and never with a blanket add of the whole tree.
- [ ] No file under `agents/`, `commands/`, `pipelines/`, or `references/` contains `git add -A`, `git add .`, or `git add --all` (a doc-wording search scoped to those paths; it matches `agents/babysitter.md` today).
- [ ] The Mechanical fix section still tells the babysitter to stop and escalate when `git status` shows something it did not intend, and that instruction is reachable before the commit.
- [ ] `CHANGELOG.md` has an `## Unreleased` line for the change.
- [ ] No INVARIANTS.md regressions

## Open questions

none

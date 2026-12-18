# ENG-228: Document running the design handoff from a phone through Remote Control

- **Type**: Docs
- **Component**: commands
- **Milestone**: M5
- **Priority**: medium
- **Risk**: low
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: Claude Code Remote Control lets the owner open a session running on their machine from the Claude mobile app and use it as a normal interactive session; the `AskUserQuestion` polls of a `designQuestions: chat` design conversation render and can be answered there; the command to start a remote-controlled session and its plan or login requirements, as current Claude Code docs state them
- **LOC estimate**: 40 (prose in `commands/manage.md` Mode `drive` and `docs/guide.md`; no business logic)
- **Depends on**: none
- **On merge**: none
- **Source**: M5.4; `design/M5.md` (Summary, Modules row for `docs/guide.md` and `commands/manage.md`, Design notes on M5.4); `plans/M5.md` outline G

## Context

With `designQuestions: chat`, a drive ends at terminal phase **design** and the owner must run the design conversation in an interactive session, but the handoff names `/code-factory:manage milestone <id>` without the project slug (which `commands/manage.md` argument parsing needs when the repo has several projects) and nothing says how to do that from a phone. M5.4 asks that the handoff and the guide give the full command and the Remote Control route.

## Scope

The docs agent confirms every Remote Control step (how to start a remote-controlled session in the code repo, how to open it from the Claude mobile app, any plan or login requirement, that the machine must stay running) against current Claude Code documentation before writing it, and states in its report each step it could not confirm; an unconfirmed step is left out of the docs or worded as not guaranteed.

- `commands/manage.md`, Mode `drive`:
  - The sentence that says a `designQuestions: chat` drive stops at terminal phase **design** and Needs you names `/code-factory:manage milestone <id>` becomes untrue: it names the full command with the project slug, `/code-factory:manage <slug> milestone <id>`, and says the owner can run it from a phone through Remote Control.
  - The Handoffs paragraph lists the terminal picks whose Needs you becomes a `kind=handoff` item. State, in that paragraph, that the handoff for terminal phase **design** is filed too (when `questionBoard` is true, as for every terminal pick) and that its item names the full command with the slug, where to run it (an interactive session in the code repo, reachable from a phone through Remote Control), what waits on it (the milestone's design conversation, whose polls are answered in that session), and the usual options. Keep one statement of this rule; do not restate it in other sections.
- `docs/guide.md`:
  - The `designQuestions: chat` paragraph names `manage milestone <id>` as the command a drive hands off to; it names the slug form and points to the new Remote Control section.
  - Add a short section in the Discord and phone part of the guide (near the slash-command paragraph that starts "To file work or start a drive from your phone") on running that command through Remote Control: start a remote-controlled session in the code repo, open it from the Claude app, run `/code-factory:manage <slug> milestone <id>`, answer the design polls there. It states that the session holds the project's manager lock like any interactive manager, so a running drive is asked to hand over first and the question bot starts the stopped drive again once the lock is released (as the guide's manager-locks section says for `acquire --wait`), and that code-factory does not start the remote session itself.
- Sites searched for the old form: `commands/manage.md` (the Mode `drive` sentence and Handoffs), `docs/guide.md` (the `designQuestions: chat` paragraph), `pipelines/milestone.md` (its `manage milestone <id>` mention at the top names the command in the milestone pipeline's own context and needs no change unless it describes the design handoff), `docs/guide.md` flow table row for `milestone` (lists `manage milestone <id>` as a command form, slug optional with one project; leave).

**Out of scope:** any code, script, or hook change; the bot starting a remote session; changing which picks are terminal; `README.md`; the Remote Control steps beyond what current Claude Code docs confirm.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `commands/manage.md` Mode `drive` names `/code-factory:manage <slug> milestone <id>` (with the slug) as the command Needs you gives at terminal phase **design**, and names the Remote Control route from a phone; review reads it against the Mode `drive` table rows that end in terminal: **design**.
- [ ] The Handoffs paragraph states that the terminal **design** pick files a handoff item (with `questionBoard` true) naming the full slug command, where to run it, what waits on it, and what proceeds without it; review reads it against the paragraph's existing rule for handoff items and finds one statement of the rule, not two.
- [ ] `docs/guide.md` gains a Remote Control section with the four steps (start the remote session in the code repo, open it from the Claude app, run the command, answer the design polls) and the manager-lock note; no step is present that the docs agent's report lists as unconfirmed against current Claude Code docs, and the report lists the source consulted for each step.
- [ ] The `designQuestions: chat` paragraph of `docs/guide.md` no longer names the command without its slug; review checks it against the manager's argument rules (slug first unless exactly one project exists).
- [ ] No doc under `docs/`, `commands/`, or `pipelines/` still describes the design handoff as the slugless command only.
- [ ] No INVARIANTS.md regressions: the command text matches in `commands/manage.md` and `docs/guide.md` (Rules agree across agents), and no absolute plugin path is added (Plugin paths stay portable).

## Open questions

none

## Rework 1 - 2026-12-13 (review)

Source: reports/ENG-228-review-3.md; passed tips: none; bounced tip: d0022ac

### Required fixes


- [x] docs/guide.md:455 - Move the "### Running the design conversation from your phone" section (heading through "once you release the lock.") to just after the paragraph ending "cited in the answer.", so the "From a terminal session, ..." and "Each thread name starts ..." paragraphs return under "Answering questions from Discord". Text unchanged.


## Rework 2 - 2026-12-14 (review)

Source: reports/ENG-228-review-5.md; passed tips: none; bounced tip: a252695

### Required fixes

- [x] docs/guide.md:474 - Move the "### Running the design conversation from your phone" section (heading through "once you release the lock.") to just before "## Developing", after the `bot/fake.py` paragraph, so the debug, `driveOnAnswer`, lean-drive, and `bot/fake.py` paragraphs return under "Answering questions from Discord". Text unchanged.

## Rework 3 - 2026-12-17 (rebase)

Source: reports/pr-314-rebase-1.md; the base-behind rebase onto main aborted on a semantic prose conflict in `commands/manage.md` and `docs/guide.md` (main reworded the design-handoff command text, the `designQuestions: chat` paragraph, and the Needs-you design item that this ticket edits). No defect in this ticket's own diff.

### Findings

- `commands/manage.md` Mode `drive` and `docs/guide.md` conflict with main's rewording of the same sentences.

### Required fixes

- [ ] Merge `origin/main` into the branch as a merge commit (never rebase or force-push), resolve the conflicts in `commands/manage.md` and `docs/guide.md` so the Remote Control phone section stays true against main's current wording, and run the load-budget and allow-coverage tests.

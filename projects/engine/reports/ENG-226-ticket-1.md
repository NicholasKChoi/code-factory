# ENG-226 ticket report 1

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-226-bot-drive-end-post.md

## Summary

"The bot posts a drive's end to the owner on Discord". Feature, component bot, M5 (M5.1), risk high, about 230 business-logic lines. It depends on ENG-225 and on ENG-223.

The ticket adds `drive_end_sweep(project, transport)` to `bot/run.py`:

- **Sweep step.** It runs after `take_request`, inside `request_loop`, under its own `try`, and `summarize` is called in a worker thread.
- **Record.** It keeps `drive-notices.json` in the per-user `STATE_DIR` (never TMPDIR), written atomically.
- **Restart rule.** A restart records old logs silently, using the bot's start time (plan default #8).
- **Wiring.** `start_up` builds a project-to-transport map and passes it, with the start time, to `request_loop` (default #7). Both parameters are optional, so old call sites keep working.
- **Notice text.** The project title comes from the board heading, else the folder name (default #6). Open items are listed before answered ones. Older open handoffs are listed once. An item with no thread has no URL. A long list ends with `…and <k> more`.
- **Transport.** `DiscordTransport.post_message` adds the owner mention and `allowed_mentions` limited to the owner, plus a thread URL helper. `FakeTransport.post_message` records the text.
- **Docs.** Fixes are scoped for the `bot/run.py` docstrings, `docs/guide.md` (module table and a notice paragraph) and the `bot/fake.py` header.

The 12 criteria are: restart silence, post once per end, yield and silent-drain rows, pauses, classify failure retried, failed post retried, deleted log dropped, two projects, notice contents and cap, record location under two TMPDIRs plus atomic write and corrupt file, sweep isolation from `take_request`, and the worker thread. There is no migration, because the bot creates the record file on first use and nothing else reads it.

Diagram: a read/act/record flowchart, because the change adds a step to the core sweep.

## Overlap and dependencies

- **ENG-223.** It edits `render()` in `bot/discord_transport.py`. This ticket adds methods only and does not touch `render()`. I set `Depends on` to ENG-223 as well as ENG-225, because both edit that file.
- **ENG-224, ENG-227, ENG-228.** Lint warns `sibling-overlap` for these three, all over `docs/guide.md` (a `hubFiles` entry, so no dependency is needed). ENG-227 and ENG-226 both name `scripts/drive-end.py`:
  - ENG-226 only loads it by path and calls `summarize`.
  - ENG-227 adds `footer` to it.
  - Both follow ENG-225, so they can run in parallel.
- **ENG-224 and `README.md`.** The warning comes from a Scope sentence saying `README.md` names no bot sweep. ENG-226 edits no README text.
- **`review-only` warning.** It is on the docs criterion, which is allowed to stay review-checked.
- **Lint.** Errors are zero.

## Notes for the manager (design ambiguity resolved)

The design table says an `interrupted` post stands, and that a later `ended` posts again "only if notify and the class says so". The record has only `ended` and `pauses`. I made the sweep record `ended: true` once the end is `ended` or `interrupted`, so a slow `ended` write after an `interrupted` post posts nothing more. That is one post per drive and less noise. If the owner wants the repost, the record needs a third field.

The existing `StartupTest` in `bot/tests/test_discord.py` pins `request_loop(boards, booted)`. It must take the new call shape, which Scope states as a rule.

## Self-check (high risk, spec-gate runs the checklist)

Not applicable: the ticket is not low risk. Lint searches were done:

- Tests that depend on the change: `StartupTest`, and the `request_loop` callers in `test_take_request.py` and `test_discord.py` (unaffected, since the new parameters are optional).
- Docs made untrue: listed in Scope.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-226-bot-drive-end-post.md
risk: high
questions: 0

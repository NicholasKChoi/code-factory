# ENG-135 ticket report 1

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-135-loop-start-discovery-drained.md

## Summary

ENG-135, "Run discovery at drive-loop start and start no session on a drained pick" (Feature, M3, scripts, risk high, about 150 business-logic lines; depends on ENG-131 and ENG-133). `next.sh` skips rule 4 (and the `discovery.sh due` call) when `CODE_FACTORY_DRIVE_PASS=1`. `drive-loop.sh` runs one `manage discover` session at loop start through `run_claude`, under the manager lock and a repo-level `discovery-<fkey>.lock` flock, after a yield check. It prefixes the pre-pass `next.sh` with the env, and on `pick: drained` it logs `pass <n> not run` and starts no session, as it does for `wait`. Lean `drained` now prints only when no answered item, no `openPRs`, and no untagged item with a free slot remains; otherwise it prints `run`. Criteria cover M3.2, M3.4, and M3.3's no-double-run part: the env on and off, the three lean conditions with each `free` form, the discovery line, flock busy and unusable, the due check exiting other than 0 or 1, noplugin, error, cap, the yield at start, the bot-style start and the second start, and discovery not counting toward MAX, the fingerprint, `failed`, or `capped`. Docs scope: manage.md (rule 4, Lean Picks, the drive table, the Files cap checkpoint, Fresh-session loop), `pipelines/discovery.md`, and `docs/guide.md`.

## Decisions folded in

- Design questions 6 to 9 use the plan's answers:
  - 6: on noplugin, the loop leaves through the normal end with status 1 and no restart.
  - 7: on a second start, `--from-answer` exits 0 and queues; a plain start exits 1. Neither makes a discover call.
  - 8: no board means no free slot.
  - 9: `due=` joins the scanners with `,`.
- **The discover session at the cap** (flagged in ENG-131): the session has no run log and no Final summary. On exit 3 at the scanner-group checkpoint it launches no scanner and records none, so they stay due for the next loop start. It skips the remaining discover steps and ends as Mode `discover` ends: the closing board check, a commit only if state changed, then `$L release`. The first line of its final message says it ended at the cap and gives the tokens and the cap. On exit 1, 2, or a denied call it continues and names the exit in the final message. The loop logs `cap: discovery ...` from the marker, and this does not count in `capped`. Scope item 3 adds this to ENG-131's Files paragraph.
- **Untagged-item rule (beyond the design text):** the base `wait` check uses the regex `^- (?!\()`. It disagrees with the `TAG` rule ENG-105 introduced: it counts `- see page (debug) blank` as untagged. Under lean, that deferred item would turn `drained` into a pass that can do nothing. The ticket makes `drained` and `wait` share one rule based on `TAG`. For `wait` this changes only non-leading-tag bullets and leading parentheses that are not tags.
- **Lock descriptor (beyond the design text):** the claude session must not inherit the discovery flock descriptor. Otherwise a process the session leaves running would hold the repo's discovery lock, and every later loop would log `skipped`. A criterion checks this through the stub's own open files.

## Checks run

- `discovery.sh due` on a git dir with no `REPO.md` exits 2 at the base, so the criterion for an exit other than 0 or 1 can be reached. The ticket gives this as an example.
- The existing tests were read at `origin/main` `9920532`:
  - `DriveLoopTest.drive` turns every scanner off.
  - No test pins the whole log, a line count, or a line index.
  - `LeanLoopTest.test_lean_loop_stops_after_one_unchanged_pass` is the one test whose expectation changes.
  - The lean tests in `test_next.py` keep their expectations: no board, no `openPRs`, and only bullets with a leading tag or no tag.
- `ticket-lint.py --graph ... --spec <repo> origin/main`: no errors or warnings. ENG-135 has no graph row yet.

## Diagrams

One Mermaid flowchart in read, act, record, and passes phases. It covers the yield check, the discovery flock, the due check, the discover session including the exit-3 path, the noplugin stop, and the pre-pass `next.sh` with the `wait`/`drained` skip. The change crosses components and changes the drive loop.

## Open questions

none

## Overlap

- ENG-131 (dependency): manage.md Files cap checkpoint paragraph; guide `LOOP` row.
- ENG-133 (dependency): `drive-loop.sh` (`run_claude`, `summarize`, the after-session lines), the `test_drive_loop.py` stub, manage.md Fresh-session loop, the guide's drive-loop paragraph.
- ENG-132 (draft): manage.md Lean, the bullet next to Picks; `docs/guide.md`.
- ENG-123 and ENG-128 (in progress): other sections of manage.md and guide.md, and `CHANGELOG.md`.
- ENG-129, ENG-130, ENG-134: `CHANGELOG.md` only.
- Outline D (no ticket yet) depends on this ticket. It owns the guide's `CRON` node and hourly sentence, and the watermark sentence in `pipelines/discovery.md`; this ticket leaves those in place.
- No ticket deletes code this ticket writes.

## Lint

Risk is high, so spec-gate runs and the 1-15/17 self-check is skipped. `ticket-lint` output is clean.

No scratch checkout was made.

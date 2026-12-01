# ENG-207: Recover a dead bot's taken drive request even when the OS reused its pid

- **Type**: Bug
- **Component**: bot
- **Milestone**: none
- **Priority**: low
- **Risk**: high
  <!-- strongModelTriggers: changes behavior the "No owner answer is lost" invariant guards (when a drive request left by a dead bot is acted on). No criticalPaths entry. -->
- **Invariants**: No owner answer is lost (`bot/**`: a drive request that waits on an unrelated process is the answer's work delayed without bound, and a live take misread as dead starts and removes one request twice); Rules agree across agents (no prompt edited); Merging stays gated (the change starts no PR step); Plugin paths stay portable (no prompt edited)
- **Unverified assumptions**: the platform exposes a per-process start identity that is stable for a process's life and differs between a process and a later one that reuses its pid, at the source's resolution (Linux `/proc/<pid>/stat` start time in clock ticks, the 20th field after the `)` that closes the comm field; elsewhere `ps -o lstart= -p <pid>`, one-second resolution). The real-lookup criteria exercise both sources on Linux, where CI runs; the `ps` source on macOS and BSD is not run by any test.
- **LOC estimate**: 70 (`bot/run.py` `pid_running`, `leftovers`, the identity lookup and its encoding, and the taken name `take_request` builds; tests and docstrings excluded)
- **Depends on**: ENG-191, ENG-180, ENG-183, ENG-184, ENG-185, ENG-186, ENG-187, ENG-190, ENG-193, ENG-195, ENG-198
- **On merge**: none
- **Source**: BACKLOG.md item "[follow-up ENG-191] (standalone bug) bot/run.py pid_running: an OS-reused pid makes a dead bot's .taken leftover look live, so it waits until that process exits."; reports/ENG-191-implementer-5.md

## Context

After ENG-191, a `<request path>.<pid>.taken` file left by a bot that died mid-take is recovered on a later sweep, but only when its pid is not running. A dead bot's pid that the OS has since given to an unrelated process makes the leftover look live, so the request, which an owner's answer or `/drive` left, waits until that unrelated process exits, possibly never.

### Cause

`bot/run.py` `pid_running` answers only "does some process have this pid" (`os.kill(pid, 0)`), and `leftovers` decides liveness from the pid parsed out of the taken file's name alone; the name carries nothing that tells the bot that took the file from a later process with the same pid.

### Evidence

Read at `origin/main` (ENG-191 integrated): `leftovers` skips any name whose pid satisfies `pid_running`, and `pid_running` returns True for every running process whatever its identity. ENG-191's unit tests fake liveness with a patched `os.kill` and the test process's own pid, and its acceptance tests (`tests/acceptance/test_take_request.py`) use a live `sleep` or pid 1 only as the holder of a pid-only name, so none places a pid held by a different process than the one that took the file.

### Ruled out

Treating every taken file older than some age as dead: a slow read by a live bot would be taken twice, which the rename-before-read design (ENG-178) exists to prevent.

Docs: `docs/guide.md` Answering questions from Discord (the drive request paragraphs)

## Scope

- `bot/run.py` `take_request` (the taken name it builds), `leftovers`, and `pid_running`, plus a start-identity lookup: a taken file is live only when the process that took it is still the one running, not merely when some process holds its pid. The bot records its own start identity in the taken file's name when it takes a request, and `leftovers` compares it with the current start identity of the process now holding that pid; a different identity makes the leftover dead and recoverable. Rules the implementer works the mechanism around:
  - (respec 1) Identity lookup: on Linux it reads the start time from `/proc/<pid>/stat`, locating it after the last `)` of the line, so a comm field holding spaces or `)` parses correctly; elsewhere it reads `ps -o lstart= -p <pid>`. Either way the raw value goes through one encoding used on every platform, giving the identity part: one non-empty segment of ASCII letters and digits only (no `.`, `/`, space, or colon), so the name is `<request>.<pid>.<identity>.taken` and splits on `.` the same way everywhere.
  - (respec 1) Own identity unreadable at take time (no source on the platform, `/proc` not mounted, `ps` failing): `take_request` builds the pid-only name ENG-191 uses, which every reader treats as live while its pid runs; the take is not failed and no empty or placeholder identity part is written.
  - A pid that no process holds, and one the bot cannot signal (`PermissionError`), keep ENG-191's handling: the first is dead, the second is live unless its identity is readable and differs.
  - An identity that cannot be read for a running pid counts as live, as before; it never makes a leftover dead.
  - A taken file named in ENG-191's pid-only form (written by a bot that predates this change, or by one that could not read its own identity) is handled as before: dead only when its pid is not running.
  - (respec 1) Name parsing: the part between the request name and `.taken` is either a pid, or a pid, `.`, and an identity part of the shape above. Anything else (a non-pid, an empty or malformed identity part, extra `.` segments) is skipped and logged, and the sweep goes on (ENG-191 rule). Atomic claim, `covered`, the interactive-hold check, lean precedence, and removal before the start stay as ENG-191 left them; a leftover the recoverer claims and then dies on is recovered the same way, with the recoverer's identity.
  - A leftover taken by this bot process (same pid, same identity) is never recovered.
- `bot/tests/test_discord.py` `RequestLoopTest`: every existing case that places a leftover (its `leftover` helper) or fakes liveness through `os.kill` keeps its assertions; if the taken name or the liveness lookup changes shape, its setup follows. New cases for the reuse path, the faked-identity cases, and the malformed-identity name.
- (respec 1) `tests/acceptance/test_take_request.py` `TakeRequestCase`: it runs the real bot in a subprocess and places leftovers by the pid-only name (its `leftover` helper), in cases such as a leftover of a running process left alone (a live `sleep` and pid 1), a bot killed mid-take losing nothing, and two bots recovering one leftover (examples). Every existing case keeps its assertions; its setup follows the name shape only where it must. This file holds the unpatched cases: the real identity lookup cases and the two-real-process recovery case of the criteria below.
- Docs made untrue: the `bot/run.py` module docstring (a request is renamed to `<request>.<pid>.taken`; a dead bot's leftover is taken again), the `leftovers` docstring (taken files whose pid is not running), and the `take_request` / `request_loop` docstrings where they describe a dead bot's leftover; the `tests/acceptance/test_take_request.py` module docstring and its `DRIVER` mode comment where they name the taken name; and the `docs/guide.md` drive request paragraph if it states the pid rule. None is to describe a leftover as live merely because its pid is running. (respec 1) A search of `docs/`, the top-level readme, `commands/`, `agents/`, `references/`, `pipelines/`, and the tests for `.taken` and `pid_running` found `bot/run.py`, `bot/tests/test_discord.py`, and `tests/acceptance/test_take_request.py`; `docs/guide.md` holds no `.taken` or pid text, and `tests/acceptance/test_run_pass.py` matches only an unrelated "taken name" of report files.

**Out of scope:** the rename-before-read order, the drive request file format other than the taken name, `scripts/drive-loop.sh`, `control.py`, `lock.sh`, and a bot-wide process lock.

## Diagrams

```mermaid
stateDiagram-v2
    [*] --> Taken: rename to path.pid.identity.taken (path.pid.taken when own identity unreadable)
    Taken --> Removed: read, then remove
    Taken --> Leftover: bot dies here
    Leftover --> Leftover: pid held by the same process, or identity unreadable, or pid-only name with pid running (live take)
    Leftover --> Recovered: pid unheld, or held by a process with a different identity
    Leftover --> Skipped: name does not parse (logged)
    Recovered --> Removed: claimed by the recoverer, read, removed
    Removed --> [*]: one drive started
```

## Acceptance criteria

- [ ] (respec 1) A taken file recorded by a process whose pid is now held by a different running process (a different start identity) is recovered by the next sweep: one drive starts with the flags its content calls for, and no taken file remains; in the same setup, a taken file whose pid is held by the same process that took it (same identity) is left alone, not started or removed. A test fails at the base, where the first leftover waits on the running pid, and fails if the second is recovered, so an implementation that treats every leftover as dead fails.
- [ ] (respec 1) A running pid whose identity cannot be read does not make the leftover dead, and a taken file in the pid-only form is recovered only when its pid is not running, while a sweep in the same setup still recovers a leftover whose running pid has a different identity. A test fails at the base on the recovered leftover, and fails if either the unreadable-identity or the pid-only leftover is recovered while its pid runs.
- [ ] (respec 1) A bot that can read its own identity names its take with it, and one that cannot names it in the pid-only form: its take does not fail, carries no empty or placeholder identity part, and is not recovered by another sweep while the taker runs. A test fails at the base, where no take carries an identity, and fails if the unreadable case fails the take or writes a non-pid-only name.
- [ ] (respec 1) In one sweep, a taken file whose name has a malformed identity part (for example one holding a `.`, or an empty part) is skipped and logged, and a taken file of another project with a well-formed identity part whose pid is not running is recovered. A test fails at the base, where the well-formed name is skipped too, and fails if the malformed one is started, removed, or stops the sweep.
- [ ] (respec 1) The recoverer's own claim: (a) a taken file a recoverer left under its own pid and identity after it died mid-recovery, with that pid now held by a process of a different identity, is recovered by the next sweep with one drive started and no taken file left; (b) the same file while the recoverer that wrote it still runs (same pid, same identity) is left alone. A test fails if (a) starts a second drive or leaves the file, or if (b) is recovered.
- [ ] (respec 1) The real identity lookup, with nothing patched, on each source (the `/proc` reader and the `ps` reader, both run on Linux): returns an equal identity on two reads of one running process; returns different identities for two processes started further apart than the source's resolution; and, for a running process whose name holds a space and a `)`, returns an identity equal to a second read's and different from a later process's. Every identity returned has the identity-part shape. A test fails if the `/proc` parse locates the start time from the first `)` rather than the last, or if an identity holds a character outside that shape.
- [ ] (respec 1) With two real processes and nothing patched: the real bot, on a leftover named for the pid of a live `sleep` with an identity part encoding another process's start identity, recovers it with one drive and no taken file left, and leaves alone a leftover named for that same `sleep` with its own identity. A test in `tests/acceptance/test_take_request.py` fails at the base.
- [ ] Every ENG-191 `RequestLoopTest` and `TakeRequestCase` assertion (leftover of a dead pid, unsignalable pid, running process, unparsable name, killed mid-take, precedence, hold, unserved project, concurrent recovery, unreadable leftover or request) still holds.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-30

- Underspecified: the acceptance test file and its pid-only `leftover` helper were missed (the doc-site search claim was false); no criterion ran the real `/proc`/`ps` lookup, whose comm-field parse is the hotspot; criterion 4's "both roles" was vague; the own-identity-unreadable take and the identity part's shape and malformed handling were unstated.
- Changed: Scope adds the identity-lookup rule (last `)` parse, one encoding to one alphanumeric segment), the pid-only fallback at take time, the parse rule for names, `tests/acceptance/test_take_request.py` with its docstrings, and a corrected search note; criterion 1 absorbs the same-identity case, criteria 2 to 7 are new or rewritten so each fails at the base, criterion 8 adds the acceptance cases. LOC estimate 40 to 70.
- Existing branch work: none (no branch yet).

## Rework 1 - 2026-11-30 (review)

Source: reports/ENG-207-review-6.md; bounced tip: 857827bc8cde17c30be029d1982acfd6d9209d3d

### Findings

- bot/tests/test_discord.py:1261: the malformed-identity test passes even when `leftovers` removes the malformed taken file, so criterion 4 is not enforced.

### Required fixes

- [x] bot/tests/test_discord.py:1261 - after the `assertIn` on the log, inside the subTest, add `self.assertEqual(self.contents(path), FULL_REQUEST)`, so the test fails when `leftovers` removes a malformed taken file. Break to record: add `os.remove(os.path.join(folder, name))` before `continue` in the skip branch at bot/run.py:284-285. The value is FULL_REQUEST at the tip and None under the break. Add the row to the mutation record.

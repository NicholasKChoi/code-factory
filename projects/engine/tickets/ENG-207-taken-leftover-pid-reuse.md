# ENG-207: Recover a dead bot's taken drive request even when the OS reused its pid

- **Type**: Bug
- **Component**: bot
- **Milestone**: none
- **Priority**: low
- **Risk**: high
  <!-- strongModelTriggers: changes behavior the "No owner answer is lost" invariant guards (when a drive request left by a dead bot is acted on). No criticalPaths entry. -->
- **Invariants**: No owner answer is lost (`bot/**`: a drive request that waits on an unrelated process is the answer's work delayed without bound); Rules agree across agents (no prompt edited); Merging stays gated (the change starts no PR step); Plugin paths stay portable (no prompt edited)
- **Unverified assumptions**: the platform exposes a per-process start identity that is stable for a process's life and differs between a process and a later one that reuses its pid (Linux `/proc/<pid>/stat` start time; elsewhere `ps -o lstart= -p <pid>`); tests fake it with a patched lookup
- **LOC estimate**: 40 (`bot/run.py` `pid_running`, `leftovers`, and the taken name `take_request` builds; tests and docstrings excluded)
- **Depends on**: ENG-191, ENG-180, ENG-183, ENG-184, ENG-185, ENG-186, ENG-187, ENG-190, ENG-193, ENG-195, ENG-198
- **On merge**: none
- **Source**: BACKLOG.md item "[follow-up ENG-191] (standalone bug) bot/run.py pid_running: an OS-reused pid makes a dead bot's .taken leftover look live, so it waits until that process exits."; reports/ENG-191-implementer-5.md

## Context

After ENG-191, a `<request path>.<pid>.taken` file left by a bot that died mid-take is recovered on a later sweep, but only when its pid is not running. A dead bot's pid that the OS has since given to an unrelated process makes the leftover look live, so the request, which an owner's answer or `/drive` left, waits until that unrelated process exits, possibly never.

### Cause

`bot/run.py` `pid_running` (end state from ENG-191) answers only "does some process have this pid" (`os.kill(pid, 0)`), and `leftovers` decides liveness from the pid parsed out of the taken file's name alone; the name carries nothing that tells the bot that took the file from a later process with the same pid.

### Evidence

Read at the ENG-191 branch tip: `leftovers` skips any name whose pid satisfies `pid_running`, and `pid_running` returns True for every running process whatever its identity. ENG-191's tests fake liveness with a patched `os.kill` and the test process's own pid, so none places a pid held by a different process than the one that took the file.

### Ruled out

Treating every taken file older than some age as dead: a slow read by a live bot would be taken twice, which the rename-before-read design (ENG-178) exists to prevent.

Docs: `docs/guide.md` Answering questions from Discord (the drive request paragraphs)

## Scope

- `bot/run.py` `take_request` (the taken name it builds), `leftovers`, and `pid_running`: a taken file is live only when the process that took it is still the one running, not merely when some process holds its pid. The bot records a start identity of its own process when it takes a request, in a form that survives its death (for example in the taken file's name), and `leftovers` compares it with the current start identity of the process now holding that pid; a different identity makes the leftover dead and recoverable. Rules the implementer works the mechanism around:
  - A pid that no process holds, and one the bot cannot signal (`PermissionError`), keep ENG-191's handling: the first is dead, the second is live unless its identity is readable and differs.
  - An identity that cannot be read for a running pid (platform without a source, `/proc` not mounted) counts as live, as before; it never makes a leftover dead.
  - A taken file named in ENG-191's pid-only form (written by a bot that predates this change, which may still be running) is handled as before: dead only when its pid is not running.
  - A name that does not parse as a pid, with or without an identity part, is skipped and logged, and the sweep goes on (ENG-191 rule). Atomic claim, `covered`, the interactive-hold check, lean precedence, and removal before the start stay as ENG-191 left them; a leftover the recoverer claims and then dies on is recovered the same way, with the recoverer's identity.
  - A leftover taken by this bot process (same pid, same identity) is never recovered.
- `bot/tests/test_discord.py` `RequestLoopTest`: every existing case that places a leftover or fakes liveness through `os.kill` keeps its assertions; if the taken name or the liveness lookup changes shape, its setup follows. New cases for the reuse path.
- Docs made untrue: the `bot/run.py` module docstring and the `take_request` / `request_loop` docstrings (ENG-191 says a leftover is taken when its pid is not running), and the `docs/guide.md` drive request paragraph if it states the pid rule; neither is to describe a leftover as live merely because its pid is running. (A search of the docs, `commands/`, and `agents/` for `.taken` and `pid_running` found only `bot/run.py` and its tests.)

**Out of scope:** the rename-before-read order, the drive request file format other than the taken name, `scripts/drive-loop.sh`, `control.py`, `lock.sh`, and a bot-wide process lock.

## Diagrams

```mermaid
stateDiagram-v2
    [*] --> Taken: rename to path.pid+identity.taken
    Taken --> Removed: read, then remove
    Taken --> Leftover: bot dies here
    Leftover --> Leftover: pid held by the same process (live take)
    Leftover --> Recovered: pid unheld, or held by a process with a different identity
    Recovered --> Removed: claimed by the recoverer, read, removed
    Removed --> [*]: one drive started
```

## Acceptance criteria

- [ ] A taken file recorded by a process whose pid is now held by a different running process (a different start identity) is recovered by the next sweep: one drive starts with the flags its content calls for, and no taken file remains. A test fails at the base, where the leftover waits on the running pid.
- [ ] A taken file whose pid is held by the same process that took it (same identity) is left alone, not started or removed; a test fails if a sweep recovers it, so an implementation that treats every leftover as dead fails.
- [ ] A running pid whose identity cannot be read does not make the leftover dead, and a taken file in the pid-only form is recovered only when its pid is not running; a test fails if either is recovered while its pid runs.
- [ ] A recovered leftover claimed by a recoverer that then dies is recovered by a later sweep, with the pid-reuse case in both roles; a test fails if a second drive starts or the file stays.
- [ ] Every ENG-191 `RequestLoopTest` assertion (leftover of a dead pid, unsignalable pid, unparsable name, precedence, hold, concurrent recovery) still holds.
- [ ] No INVARIANTS.md regressions

## Open questions

none

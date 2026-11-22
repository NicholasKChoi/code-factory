# ENG-120: Add a LESSONS entry: shared state lives under the per-user state dir, not TMPDIR

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: low
- **Invariants**: none
- **Unverified assumptions**: none
- **LOC estimate**: 0 (no code changes; one entry appended to the state dir's LESSONS.md)
- **Depends on**: none
- **On merge**: LESSONS.md: append the entry given in Scope
- **Source**: retro 2026-11-21 pattern 7 (`projects/engine/retros/retro-2026-11-21.md`, "Shared state keyed on TMPDIR splits between sandboxed and normal sessions")

## Context

ENG-111 (board lock beside TMPDIR), ENG-112 (`serve.sh` pid and log dir from TMPDIR) and the follow-up ENG-114 (empty `XDG_STATE_HOME`) were each a state two processes must agree on, placed where sandboxed sessions, the owner's shell, and the systemd bot resolve different paths. Both fixes already moved the state to the per-user state dir; a loaded lesson steers the next lock or pid file there from the start. No code behavior changes.

## Scope

The change is to the factory state file `LESSONS.md` (in `$FACTORY_DIR`, outside the code repo), applied through `On merge`; the code repo is untouched. Append this entry at the end of `LESSONS.md`, in the file's existing entry format (a blank line between entries):

```
- State that two processes must agree on (a lock, a pid or signature file, a request or heartbeat file)
  lives under the per-user state dir (`${XDG_STATE_HOME:-$HOME/.local/state}/code-factory`, empty
  XDG_STATE_HOME treated as unset), never under TMPDIR, which differs between sandboxed sessions, the
  owner's shell, and the systemd bot. A test of it runs two processes with different TMPDIRs.
  Why: ENG-111 (board lock beside TMPDIR) and ENG-112 (serve.sh pid dir from TMPDIR) each let two sessions
  miss each other's state; ENG-114 followed.
  Paths: scripts/**, bot/**
  Retire when: an acceptance test fails on any `TMPDIR` or `gettempdir` use in scripts/ and bot/ outside a
  per-process `mktemp`.
```

**Out of scope:** any code, test, or doc change in the code repo; changing other LESSONS.md entries; adding the acceptance test named in `Retire when`.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `LESSONS.md` ends with the entry from Scope, with its `Why:`, `Paths:`, and `Retire when:` lines, and every earlier entry is unchanged.
- [ ] The code repo has no diff from this ticket; pre-existing tests keep their assertions.
- [ ] No INVARIANTS.md regressions

## Open questions

none

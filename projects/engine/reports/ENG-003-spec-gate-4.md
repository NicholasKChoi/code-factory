# ENG-003 spec-gate report 4 (delta check)

Verdict: READY

Checked only the Re-spec 4 changes against design/M1.md and INVARIANTS.md.

- Gap from report 3 (scope of "set" for clone `user.name`/`user.email`): closed. The criterion now defines "set" as `git -C <code repo> config --get <key>` printing a value at any scope. This matches design line 127 ("the code repo's effective values, each only when set"). The "without" case removes both keys from the fixture global gitconfig (design line 217 says it sets both) and from the code repo's local config. The "with" case compares the clone's local `.git/config` to what the code repo reports. Both outcomes can be observed and the two readings can no longer diverge.
- Invariants line: "State upgrades are never skipped" exists in INVARIANTS.md (line 22). The added clause (migration 005 in ENG-005 owns the upgrade) is consistent with Scope and Out of scope, and no criterion contradicts it.
- No contradiction found. The new wording uses no stale pins, no search criteria, and no quoted code names. The Unverified assumptions already list `git config --local --get` reading only the clone's own config. The clone's local-only check does not conflict with the "set at any scope" source reading, because the source is read with the effective command and the clone is checked with the local one.

Notes: none new.

# Tech-lead gate: batch ENG-270 to ENG-302

Decision: no blockers, no untested hotspots. Five independent draft PRs opened on main (each branch holds only its own commits; no stacking).

Reviewed: origin/main...each branch; five branches, scripts, commands, agents, pipelines, references, and acceptance tests. Non-test change about +370/-315 LoC. Checked for stale references to the deleted scripts in the diffs, allow.py's rules for the `.py` forms, and the invariants (none touched).

## PRs (bottom to top, all base main, all new)

- #358 https://github.com/NicholasKChoi/code-factory/pull/358 eng-270-retire-wrappers, head c45d36e793351bf1ebdd75e3b86e9184a9e393cc
  - Merge risk: **medium** - removes two script entry points from the public surface (a running `drive-loop.sh` or a user allow rule that still names the `.sh`); backward-compatible through the `.py` allow rules and revertible.
  - Review focus: No hotspots: mechanical rename of call sites; the new models and `test_retired_wrappers.py` pin the `.py` behavior and the allow-rule resolution.
- #359 https://github.com/NicholasKChoi/code-factory/pull/359 eng-291-port-pass-context, head b623b680fdb73981e3641f8f310e2ea4364d218c
  - Merge risk: **medium** - the context cap check runs from a PreToolUse hook and every drive-pass checkpoint, so a defect silently lets a pass run past the cap; backward-compatible and revertible.
  - Review focus: `scripts/pass-context.py` - a wrong token sum or exit code lets a pass exceed the cap - pinned by `tests/acceptance/test_pass_context_model.py`.
- #360 https://github.com/NicholasKChoi/code-factory/pull/360 eng-298-port-test-parallel, head ba692edb83ae5fd9e29bbc960575a9daeed7c435
  - Merge risk: **low** - local developer tool, revertible, tests pin output and exits.
  - Review focus: No hotspots: a local test runner; its model test compares old and new.
- #361 https://github.com/NicholasKChoi/code-factory/pull/361 eng-301-port-decided, head dd35144d07fddd3964b0f1d324eddbe3eafe39fb
  - Merge risk: **medium** - removes a script the research agent calls; backward-compatible and revertible.
  - Review focus: No hotspots: a read-only state reader; the model pins whitespace folding, design lookup, and exit codes.
- #362 https://github.com/NicholasKChoi/code-factory/pull/362 eng-302-port-fold-knowledge, head c8ff891615fd18df12d9bc75d68aa15fb0b51d0e
  - Merge risk: **medium** - rewrites a user's state dir on a pre-knowledge-layer upgrade; idempotent, commits nothing, revertible.
  - Review focus: `scripts/fold-knowledge.py` - a section split that differs from the shell version moves or drops content - pinned by `tests/acceptance/test_fold_knowledge_model.py`.

## Non-blocking notes

- Each branch is cut from main, so docs in one branch still name scripts another branch retires (for example `commands/manage.md` call lines for `pass-context.sh`, `next.sh`). Whichever merges later needs a rebase onto the earlier ones; the rebase agent resolves the manager.md hub-file conflicts.
- `scripts/fold-knowledge.py` is mode 100644, `decided.py` 100755; callers use `python3`, so no effect.
- `commands/upgrade.md` lines in each branch conflict textually with the other four (adjacent lines); mechanical.

## Verdict
verdict: OPENED
pr: ENG-270 358 c45d36e793351bf1ebdd75e3b86e9184a9e393cc new
pr: ENG-291 359 b623b680fdb73981e3641f8f310e2ea4364d218c new
pr: ENG-298 360 ba692edb83ae5fd9e29bbc960575a9daeed7c435 new
pr: ENG-301 361 dd35144d07fddd3964b0f1d324eddbe3eafe39fb new
pr: ENG-302 362 c8ff891615fd18df12d9bc75d68aa15fb0b51d0e new

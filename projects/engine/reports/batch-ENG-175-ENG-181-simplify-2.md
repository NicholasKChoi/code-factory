# Simplify batch ENG-175..ENG-181 (pass 2)

Read references/common.md (simplify row) and LESSONS.md. Ran the /simplify skill with its four review agents (reuse, simplification, efficiency, altitude) in each of eng-180 and eng-181. Each branch is the same tip as after pass 1. Nothing was pushed.

## Trimmed

- eng-180-board-followup-same-thread: /simplify changed nothing this pass. Tip e065efb4276ead02b43a1b0643b67926fb05cde2. Unit tests (`python3 -m unittest discover -s bot/tests`): 127 run, OK, 38 skipped. Skipped as optional or behavior-changing:
  - dropping the `current` tie-break in `Sync.own`
  - sharing a notice helper in the `Sync.post` withdrawn branch
  - `bool()` and `QID` nits
- eng-181-requirechecks-unrun-workflow: /simplify changed nothing this pass. Tip 534ed38228cdea411540c3a8d1f103e9a8e00a0c. Every finding was a cross-file refactor outside the diff or a behavior change, so none was applied:
  - a shared REPO.md reader
  - the double run of required-checks.sh
  - the stderr round trip in checks-evidence.sh
  - the CONFIG=5 constant
  - the migration scaffolding that repeats earlier migrations
  
  No tests were run for eng-181, because nothing changed.

simplify-proof: eng-180-board-followup-same-thread no-change The /simplify skill's four review agents found nothing worth applying on eng-180, and it changed nothing.
simplify-proof: eng-181-requirechecks-unrun-workflow no-change The /simplify skill's four review agents found only out-of-diff refactors on eng-181, and it changed nothing.

## Skipped trims (not touched)

- eng-175-board-decided-so-far
- eng-176-discovery-record-scanned-sha
- eng-179-ticket-agent-doc-search-and-test-case

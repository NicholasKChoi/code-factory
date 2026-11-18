# ENG-082 review 5

Branch eng-082-graph-rework-guard, tip 75c99dcafa29bbd1c39c7151e9fab02f3bba2269, base origin/main. Full review.

**Verdict: APPROVE**

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

- Rework section with unticked item passes and writes the row: PASS. `history_state` returns `open` (scripts/graph.sh:47), guard allows it (:60-61); table rows "unticked item", "ticked earlier then unticked later" assert rc 0 and `status=rework` read back.
- Refusals (no history, stale ticked-out section, empty ticket cell, missing file): PASS. Exit 1, id in each message (:57, :59, :62), the guard runs before the write, so the graph is untouched; tests assert rc, id in stderr, and byte-identical graph. The "every box ticked" row fails if `ticked` is accepted.
- Re-spec last passes even after a ticked Rework: PASS (:43, :61; row "re-spec after ticked rework").
- (respec 1) Fenced headings and boxes ignored, indented box counts: PASS (:35-40, :47; rows "only a fenced Rework", "fenced Rework after a ticked one", "fenced Re-spec ...", "unticked box only in a fence", "other fence marker inside a fence", "indented unticked item").
- (respec 1) No bare `## Rework` append instruction in commands/ or agents/: PASS. The babysit ESCALATE line now reads `## Rework N` (manage.md:1364); the remaining bare `## Rework` hits (implementer.md:15, ticket.md:189, retro.md:25, docs.md:15) read sections and append none.
- Only the last history section decides: PASS (kind reset on each numbered heading, :42-43; rows "ticked earlier then unticked later" pass, "unticked earlier then ticked later" refused).
- Other sets, add/list/get/archive unchanged with no ticket file: PASS. The guard is gated on `cmd == set` and the last `status=` arg being `rework` (:52-55); test_rework_guard_leaves_other_sets_alone covers set of another column and another status on a `rework` row, and the existing add/list/get/archive tests run without ticket files.
- Usage header and manage.md no longer imply rework works without the section: PASS (graph.sh:10-12; manage.md:686-687, :723).
- commands.lint and commands.acceptance pass; pre-existing tests keep assertions: lint PASS (ran it, incl. shellcheck -S warning, clean). Acceptance: unverified by me (review runs no acceptance tests); implementer reports 370 pass. `git diff` on tests shows only additions; no pre-existing assertion changed.
- No INVARIANTS.md regressions: PASS (below).

Chore check: no pre-existing test assertion changed; the only behavior change is the refusal the ticket defines for the wrong manager sequence.

## Invariants touched

- Merging stays gated (scripts/**, commands/manage.md): holds; no gh call added.
- Rules agree across agents (commands/**): holds. Re-spec sentence (manage.md:723) agrees with ticket.md:201 (re-spec appends `## Re-spec N` at the end). Step 2 agrees with step 1 and the guard.
- State upgrades / plugin paths / owner answers: not touched (no REPO.md field, template, or state format change; no new plugin path reference).

## Bot reconciliation

REPO.md has no `reviewBot` block; skipped.

## Non-blocking notes

- scripts/graph.sh:35-37: fence tracking matches by character only, not fence length, so a ```` fence containing a bare ``` line, then a `## Rework N` with `- [ ]`, then ``` closes early and counts the fenced heading. I probed a variant that happened to pair up and was correctly refused; the unpaired shape would be accepted. Very unlikely in tickets; CommonMark closes only on a fence at least as long as the opener.
- scripts/graph.sh:35: any indentation opens a fence (4+ spaces is an indented code block in CommonMark, not a fence). Harmless in practice.
- commands/manage.md:1364: the babysit ESCALATE sentence says "append a `## Rework N` with the failing check" without the `- <date> (babysit)` suffix or the Required-fixes checklist that "Rework in place" step 1 and ticket-lint require. A manager following it literally writes no unticked box and graph.sh refuses (fails safe, message says what to add). Pre-existing wording beyond this ticket's numbered-form fix; a pointer to "Rework in place" would remove the gap.
- Known limitation per scope (not a finding): after a re-spec sets `rework`, a later bounce that skips its Rework section is still accepted because the ticket still ends in `## Re-spec N`.

## Edge probes run (scratch graph, not test files)

- CRLF ticket with open Rework: accepted.
- `set Z status=rework` on unknown row: exits 1 with `no row: Z` (get fails under pipefail before the guard).
- `set D status=rework status=ready` accepted; `status=ready status=rework` refused: guard uses the last `status=` arg, matching the awk writer's last-wins behavior.

## Conventions

Tests follow the exemplar tests/acceptance/test_lock.py:147-159 table + subTest shape; helper `ticket()` beside existing `run_graph`/`ok`/`text` helpers. The guard's message shape (`<id>: refusing ...` on stderr, exit 1) matches the script's existing `echo ... >&2; exit 1` style (graph.sh:18-30). LESSONS: fail-closed rule holds (a failed `get` aborts under set -e/pipefail; missing cell/file refuse); CHANGELOG entry reread against the whole diff and accurate; no git-version-dependent test behavior.

## Coverage

Reviewed: scripts/graph.sh, commands/manage.md (changed hunks plus Rework in place and Re-spec route sections), tests/acceptance/test_graph.py, CHANGELOG.md; grepped agents/, commands/, pipelines/, references/, docs/guide.md for rework-setting instructions. Checklist sections applied: Every diff, Engine prompts, Scripts. No UI; inspection not applicable (`commands.preview` empty). Did not run acceptance tests (role rule).

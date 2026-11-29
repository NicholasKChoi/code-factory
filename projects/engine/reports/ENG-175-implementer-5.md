# ENG-175 implementer report 5

- Ticket ENG-175, branch `eng-175-board-decided-so-far`, tip `2bf8241374065cd7c710d830c4b76bcca536fe9d`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-175-board-decided-so-far`

## Files touched
- `scripts/decided.sh` (new): state-file-only collector; project Decisions, design Defaults, answered board items (imports `bot/board.py` via `../bot`).
- `scripts/allow.sh`: always-allowed rule for `decided.sh`, named in header list.
- `commands/init.md`, `commands/upgrade.md`: list `decided.sh` in the always-allowed lists; upgrade "What each missing rule costs" clause added.
- `agents/research.md`: Board item step calling `decided.sh` and writing up to 3 `Decided so far:` lines.
- `templates/QUESTIONS.md`: rule in the body rules list; `Decided so far:` line in the item shape.
- `docs/guide.md`: research row, Files behind the boxes prose, Answering questions from Discord.
- `tests/acceptance/test_decided.py` (new): 8 tests.

## Tests
- `cd tests/acceptance && python3 -m unittest test_decided test_allow_coverage test_allow`: 33 tests OK (test_decided 8 tests, rows via subTest). `bot/tests` unit: 113 OK (36 skipped, discord.py absent).
- Whole acceptance suite was started once (not required of me), timed out the tool call; not relied on.
- Invariants encoded: Owner decisions never printed; wrapped Defaults entries joined; comments skipped; archive/graph milestone lookup; `none`/unknown/missing design yield nothing; blocks matched by exact first token per comma part (both directions: `ENG-17` vs `ENG-175`); dedup across ids; exit codes 0/1/2.

## Bug regression
Test file `tests/acceptance/test_decided.py`, base `7992c246c2b59631c9cc89128da1e7709697f17f` (origin/main) in scratch `regress-eng-175`, `python3 -m unittest test_decided.Sources.test_all_three_sources_for_a_task`: fails at `assertEqual(done.returncode, 0, done.stderr)` with `127 != 0 ... scripts/decided.sh: No such file or directory`. Scratch removed.

## Doc claims
- `docs/guide.md` research row: "a drafted board item also carries up to 3 `Decided so far` lines, the owner's earlier decisions on the same ticket or milestone, picked from the output of `decided.sh`" (`agents/research.md` Board item).
- `docs/guide.md` Files behind the boxes: "`decided.sh <PROJECT_DIR> <id>...`: it prints the project's `PROJECT.md` Decisions, the `## Defaults` of the ticket's or milestone's design, and answered board items that block those ids" (`scripts/decided.sh` python heredoc).
- `docs/guide.md` Discord section: "An item carries up to 3 `Decided so far` lines" (research.md).
- `scripts/decided.sh` header states line forms, exits, research behavior; matches code.

## Mutation checks
Run in scratch `mutate-eng-175` (branch tip plus the test file at the final commit, committed in the scratch). `tree-record.sh` of the task checkout before and after: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` (empty status listing, clean tree), identical. No provisioning needed (no dependencies). Lines are `tests/acceptance/test_decided.py`.

| item | break (`scripts/decided.sh`) | failing assertion |
|---|---|---|
| 94 all-sources test (whole list) | wrapped entry cut (drop continuation append) | 94 |
| 94 | comment lines not skipped | 94 (and 148) |
| 94 | project bullet marker kept | 94 |
| 94 | unanswered item printed | 94 |
| 94 | answer's whole text, not first line | 94 |
| 94 | Owner decisions section read as Defaults (section break removed) | 94, 105, 108 |
| 103-105 archive test | ARCHIVE.md not read | 105 (design line equality) |
| 108 milestone id directly | no-row id mapped to none | 108 |
| 111-113 none/unknown/missing rows | `none` milestone not skipped (design/none.md exists) | 113 (and 148) |
| 116 dedup | dedup removed | 117 |
| 120-129 blocks test | substring (`id in blocks`, rejected alternative) | 129 |
| 126 | raw glossed value, no first token | 126 |
| 126 | only first comma part | 126 |
| 133 usage rows | one id accepted / empty arg accepted | 133 |
| 139-141 missing PROJECT.md | check removed / exit 3 | 141 / 140 |
| 145 no entries | prints when empty | 148 |

(Line numbers in the break output ran against the final file: 94, 105, 108, 113, 117, 129, 133, 140/141, 148 correspond to the item lines after the 2-line shift from the last test edit; the failing assertion is each item's own.)

## Codegen/build/lint
No codegen/build configured. Lint pieces: `bash -n scripts/*.sh`, `shellcheck -S warning scripts/*.sh`, `py_compile` of the test: pass. Whole acceptance suite not run by me.

## Invariant check
Rules agree across agents: research.md and QUESTIONS.md state the same rule (call per blocks ids, skip with no ids, at most 3, owner's terms, none if irrelevant, continue on non-zero exit). Allow lists in allow.sh, init.md, upgrade.md all name `decided.sh`. No migration/stateVersion (format unchanged). Paths portable (`${CLAUDE_PLUGIN_ROOT}`). Merging untouched.

## Unverified assumptions
None added.

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: 2bf8241374065cd7c710d830c4b76bcca536fe9d

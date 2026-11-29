# ENG-175 review 6

Branch `eng-175-board-decided-so-far`, tip `2bf8241374065cd7c710d830c4b76bcca536fe9d`, base `origin/main`. Full review, Type Bug.

## Blocking findings

1. `tests/acceptance/test_decided.py:83,104,112,127,135,136,142,143` - test - The implementer's Mutation checks table (`reports/ENG-175-implementer-5.md`) does not hold a matching failing break for every item `mutation-items.sh` prints:
   - No row at all: item 83 (the `lines` helper's `returncode == 0` assertion); rows `ENG-3`, `ENG-99`, and `backlog` of the subTest at 112 (the only break recorded for 111-113, "`none` milestone not skipped", fails the `ENG-2` row alone); row `()` of the subTest at 135 ("one id accepted" and "empty arg accepted" leave `()` exiting 2).
   - Row whose failing line is not the item's own: "ARCHIVE.md not read" is recorded as failing at 105, but with ARCHIVE unread `design("ENG-4")` is `[]` and `design("ENG-1")` has 3 lines, so 104 fails first; 105 is only matched by the Owner-decisions break. "raw glossed value" and "only first comma part" are recorded at 126, which is not an assertion (the assertion is 127). The usage rows are recorded at 133 (assertion 136), and the missing-PROJECT.md breaks at 141/140 (assertions 142/143). The table's footnote about a 2-line shift does not fit these: the offsets are 1, 3 and 2.
   - Why it matters: an item with no recorded break may be dead, and review cannot match rows to items by guessing shifts.
   - Direction: re-run the breaks against the final file and record one row per item with the line that fails:
     - 104: ARCHIVE.md not read. Before: equal lists. After: `[]` vs 3 lines.
     - 127: raw glossed value, and only the first comma part.
     - 136: rows `()` (drop the `[[ $# -ge 2 ]]` check, so `dir=$1` trips `set -u` and exits 1, not 2), `(p,)`, `(p,"")` and `("","ENG-1")`.
     - 142/143: the missing-PROJECT.md breaks.
     - 83 plus row `ENG-3`: `read` treats a missing design file as unreadable and exits 1. Precondition: `design/M9.md` is absent. Before: exit 0. After: exit 1.
     - Rows `ENG-99` and `backlog`: in `milestone_of`, when no row matches, return the milestone of the last data row read instead of the id. In the fixture that row is ARCHIVE's `ENG-4 | M1`. Before: `[]`. After: the 3 M1 design lines, failing 113.
     - Any row no break fails gets rewritten or deleted. Criterion 2 still needs one none row, one unknown-id row and one missing-file row.

2. `templates/QUESTIONS.md:35` - contract (text) - "Nothing relevant, or `blocks` names no id: no lines, no call." says an item with nothing relevant also skips the call. You only learn there is nothing relevant from the call's output. `agents/research.md:52-57` makes the call for every item with blocks ids and writes no lines only when nothing is relevant. Criterion 7 requires the two files to state the same rule (invariant "Rules agree across agents"). Facts to keep: nothing relevant means no lines; `blocks` naming no id means no lines and no call; a non-zero exit does not stop the draft. Replace with: "Nothing relevant: no lines. `blocks` names no id: no call and no lines. A non-zero exit from the script does not stop the draft."

## Acceptance criteria

1. pass (code; test record gap above): `test_all_three_sources_for_a_task` (94) pins project lines, the joined wrapped Defaults entry, the comment skipped, Owner decisions omitted and the unanswered item omitted. It fails at the base (implementer record: 127 at 83, script absent, which is the bug the criterion names).
2. pass in code, test incomplete: archive lookup (`decided.sh:87-98`), milestone id direct, and none/unknown/missing all yield nothing. Three of the four subTest rows have no recorded break (finding 1).
3. pass: `blocked` set of first tokens per comma part (`decided.sh:113`), tests 127/129. The substring break fails 129.
4. pass: `seen` dedup (`decided.sh:39-44`), test 117.
5. pass: `decided.sh:22-28`, tests 136/142/143/148. The record's lines are off (finding 1).
6. pass: rule at `allow.sh:66`, and the header, `init.md:177` and `upgrade.md:38,47,58` all name `decided.sh`. `test_allow_coverage.py` picks the research call up through `CALL` (implementer ran it: OK).
7. fail: `templates/QUESTIONS.md:35` disagrees with `agents/research.md` on when the call is skipped (finding 2). The other parts agree: at most 3 lines, owner's terms with no ids, drafting continues on a non-zero exit.
8. pass: `guide.md:159-162` (Files behind the boxes prose names `decided.sh` and its three sources), `:292` (research row) and `:327-329` (Discord section). Each matches `decided.sh` and `research.md`.
9. pass: `board.py` is unchanged and the bot unit suite runs 113 OK (36 skipped, discord.py absent), which I ran. The item format is unchanged, so no migration is needed.
10. pass: see invariants below.

## Invariants touched

- Rules agree across agents: holds for the allow lists; violated by `templates/QUESTIONS.md:35` (finding 2).
- State upgrades are never skipped: holds. The template change is body prose only; no field or format change.
- No owner answer is lost: not touched (`bot/` is unchanged; `decided.sh` only reads through `board.parse`).
- Merging stays gated: holds (no gh calls).
- Plugin paths stay portable: holds (`${CLAUDE_PLUGIN_ROOT}` in research.md).

## Bot reconciliation

`REPO.md` has no `reviewBot` block; skipped.

## Non-blocking notes

- `scripts/decided.sh` is committed as mode 100644, while most of `scripts/*.sh` are 100755 (`mutation-items.sh` is also 644). Every caller runs it with `bash`, so nothing breaks.
- `milestone_of` (`decided.sh:94`) skips a row whose cell count differs from the header, for example a title holding an escaped `|`. That id then silently gets no design lines. This is acceptable under the "no row yields nothing" rule.
- `docs/guide.md:328-329` "so you are not asked to settle it twice or against yourself" states the purpose, not a guarantee. Project-wide Decisions are also not "about the same ticket or milestone". Fine as owner-facing wording.
- `agents/research.md:26` "At `frame`, gather nothing new" has an explicit exception at line 58 ("`frame` included"), as the ticket requires.

## Coverage

- Reviewed: `scripts/decided.sh`, `scripts/allow.sh`, `agents/research.md`, `templates/QUESTIONS.md`, `commands/init.md`, `commands/upgrade.md`, `docs/guide.md` and `tests/acceptance/test_decided.py`. Also read for context: `bot/board.py` (parse, Item.answer, escape_answer), `templates/DESIGN.md` Defaults, `scripts/discovery.sh` and `scripts/control.py` (exemplar and import precedent), `tests/acceptance/test_allow_coverage.py` and the real engine `PROJECT.md` / `TASK-GRAPH.md` shapes.
- Lint (`commands.lint`, shellcheck present): clean. Unit: 113 OK.
- I ran no acceptance tests, by role. The test_decided and test_allow_coverage results come from the implementer's record.
- UI inspection: not run, since `commands.preview` is empty and there is no browser UI.
- No `REVIEW.md` at the repo root. The REPO.md checklist's Every diff, Engine prompts and Scripts sections were applied: readers of the allow list were updated; no destructive step; no git; no reliance on login PATH beyond `python3`, as siblings do.
- spec-checklist: Contracts, Scope, Naming and Engine invariants all hold, except the Rules-agree item (finding 2).

## Required fixes

- [ ] tests/acceptance/test_decided.py:83 - Re-run the mutation breaks against the final test file and record one row per item that `mutation-items.sh` prints, each with the item's own failing line: 83; 104 (ARCHIVE.md not read fails here, not at 105); 112 rows `ENG-3` (missing design file exits 1, which fails 83 inside the row), `ENG-99` and `backlog` (when no row matches, `milestone_of` returns the last data row's milestone, ARCHIVE's `M1`: `[]` becomes 3 design lines at 113); 127 (raw glossed value; only first comma part); 135/136 every row including `()` (drop the `$# -ge 2` check: exit 1, not 2); 142 and 143. Rewrite or delete any row no break fails, keeping one none, one unknown-id and one missing-file case for criterion 2.
- [ ] templates/QUESTIONS.md:35 - (text) Replace "Nothing relevant, or `blocks` names no id: no lines, no call. A non-zero exit from the script does not stop the draft." with "Nothing relevant: no lines. `blocks` names no id: no call and no lines. A non-zero exit from the script does not stop the draft."

## Verdict
verdict: REQUEST_CHANGES
tip: 2bf8241374065cd7c710d830c4b76bcca536fe9d
text-only: no

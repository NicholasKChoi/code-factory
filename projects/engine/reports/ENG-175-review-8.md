# ENG-175 review 8

Branch `eng-175-board-decided-so-far`, tip `42ce9bbccff047a0c9b8b0ba27ce3e1c94264fdf`, base `origin/main`. Type Bug, rework 1. This gate bounced the task (review-6 at `2bf8241`), so this is a full review. The delta `2bf8241..42ce9bb` is one line in `templates/QUESTIONS.md`.

## Blocking findings

None.

## Review-6 required fixes

1. Mutation record (`test_decided.py:83`): landed. `mutation-items.sh origin/main` prints 23 items. Each one has a row in `reports/ENG-175-implementer-7.md` with a break that fails on the item's own line:
   - 83: a missing design file exits 1.
   - 94: the project emit is dropped.
   - 104: ARCHIVE.md is not read.
   - 105: `[:2]`. 104 still passes under this break, so only 105 catches it.
   - 108: no row resolves to `none`.
   - Row ENG-2 of 112/113: `none` is not skipped. `design/none.md` exists in setUp, so the row can fail.
   - Row ENG-3: the missing-file exit fails 113 through 83, which is what the fix asked for.
   - Rows ENG-99 and backlog: a miss falls through to the last row's milestone.
   - 117: no dedupe.
   - 127: the raw comma part.
   - 129: a substring match.
   - Every row of 135/136, including `()`.
   - 142: exit 3.
   - 143: the path is left out of stderr.
   - 148: the script always prints.

   I traced each break against `decided.sh` and the fixture, and each one moves the asserted value as recorded. No row was dead, so the test file did not change. The test file across the whole branch is unchanged from review-6, and every test in it meets the Bar.
2. `templates/QUESTIONS.md:35` (text): landed word for word ("Nothing relevant: no lines. `blocks` names no id: no call and no lines. A non-zero exit from the script does not stop the draft."). The delta changes nothing else.

## Acceptance criteria

1. pass: `test_all_three_sources_for_a_task` (94). It covers the project lines, the joined wrapped Defaults entry and the skipped comment, and it shows that Owner decisions and the unanswered item are left out. Bug record (implementer-5): at base `7992c24` it fails at 83 with exit 127 because the script is absent.
2. pass: the archive lookup is at `decided.sh:87-99`, and a milestone id resolves directly. The `none`, unknown-id and missing-file cases yield nothing; tests 104/105/108/113 cover them, each with its break recorded.
3. pass: first tokens per comma part (`decided.sh:114`), tests 127/129.
4. pass: the `seen` dedup (`decided.sh:38-44`), test 117.
5. pass: `decided.sh:22-28`, tests 136/142/143/148.
6. pass: the rule is at `allow.sh:66`. The `allow.sh` header, `init.md:177` and `upgrade.md:38,47,58` all name `decided.sh`. `test_allow_coverage.py` passing comes from the implementer's record; I did not run it.
7. pass: `agents/research.md:52-59` and `templates/QUESTIONS.md:32-36` now state the same rule:
   - call the script with the item's blocks ids;
   - no id means no call and no lines;
   - at most 3 lines, in the owner's terms;
   - nothing relevant means no lines;
   - a non-zero exit does not stop the draft.
8. pass: `docs/guide.md:159-162`, `:292` and `:327-329` match `decided.sh` and `research.md`.
9. pass: `board.py` and the item fields are unchanged. The only template change is body prose, so no migration is needed.
10. pass: see the invariants below.

## Invariants touched

- Rules agree across agents: holds. I grepped agents/, commands/, pipelines/, references/ and templates/: every statement agrees.
- State upgrades are never skipped: holds (the item format is unchanged).
- No owner answer is lost: holds. The script only reads, through `board.parse`.
- Merging stays gated: holds (no gh calls).
- Plugin paths stay portable: holds (`${CLAUDE_PLUGIN_ROOT}` in research.md).

## Bot reconciliation

There is no `reviewBot` block in REPO.md, so I skipped this step.

## Non-blocking notes

- `decided.sh:116` `next(...)` would raise on an answer that is all whitespace. `Item.answer` strips it (`bot/board.py:63`), so that cannot happen.
- Review-6's notes still apply:
  - `decided.sh` has file mode 644.
  - A graph row whose cell count differs from the header is skipped.
  - The guide's purpose wording.

## Coverage

- I reviewed every file in `git diff origin/main...HEAD`: `agents/research.md`, `commands/init.md`, `commands/upgrade.md`, `docs/guide.md`, `scripts/allow.sh`, `scripts/decided.sh`, `templates/QUESTIONS.md`, `tests/acceptance/test_decided.py`. I also checked `bot/board.py` `Item.answer` and implementer reports 5 and 7.
- Lint (`commands.lint`) exits 0. Shellcheck ran and printed no findings.
- By role, I ran no acceptance tests and no mutations.
- UI inspection did not run: `commands.preview` is empty and there is no browser UI.
- There is no REVIEW.md at the repo root. I applied the REPO.md checklist sections Every diff, Engine prompts and Scripts, and the spec-checklist items. All hold.

## Verdict
verdict: APPROVE
tip: 42ce9bbccff047a0c9b8b0ba27ce3e1c94264fdf

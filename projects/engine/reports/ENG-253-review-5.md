# ENG-253 review 5

- Branch `eng-253-backlog-py-match-tag-tally`, tip `fd7fc6472fc7b797c360cc36e26d4604e802ba30`, base `origin/main` 3ddccee5 (one commit). Full review, risk standard.
- Scratch: `$FACTORY_DIR/worktrees/review-eng-253-backlog-py-match-tag-tally` (removed after this report).

## Blocking findings

1. `scripts/backlog.py:171-172` (and header line 25) - contract (spec gap) - `tickets()` compares the whole `## Scope` section, which in the ticket template (`templates/ticket.md:50-54`) holds the `**Out of scope:**` paragraph. A file a ticket explicitly excludes therefore matches that ticket, and the finding is skipped and lost. Reproduced on the live state: `backlog.py match <engine PROJECT_DIR> 'declines.py accepts a 39-character head'` prints `match ticket ENG-260`, and ENG-260's Scope says "**Out of scope:** ... any change to `merge.sh`, `declines.py`, or `ci-wait.sh`" (its Scope names no symbol, so a file-only finding matches). This is the wrong way to fail: the design Default accepts a duplicate filed, not a finding dropped. The ticket and the design say "the `## Scope` section" without deciding about this paragraph. `scripts/ticket-lint.py:157` `scope_paths` already cuts at `**Out of scope:**`. Direction: the spec decides whether the Out of scope paragraph is compared (see Spec gaps). Then the code cuts at it or keeps it, with a `test_backlog.py` case: a ticket whose Out of scope alone names `b/y.py`, and a finding `b/y.py` that prints `file`.
2. `pipelines/discovery.md:49-50` - checklist(Engine prompts) (spec gap) - step 2 now runs `backlog.py match "$PROJECT_DIR" '<item text>'`. `commands/init.md:226-229` (step 5, First discovery) follows "its steps 2 and 3" with no project: "No project exists yet, so the launches pass no `PROJECT_DIR`" (also `pipelines/discovery.md` First runs). Traced on every `/code-factory:init`: the reader runs `backlog.py match "" '<item>'`. That prints `backlog.py:  is not a directory` and exits 2 (probed), never prints a `match` line, so every item is filed. Before the diff, the reader applied manage.md's rule by hand against BACKLOG.md, so two scanners that return the same item, or an item already in a pre-existing BACKLOG.md, were deduplicated. Step 2 also says nothing about exit 2 for this caller. The ticket put the call in step 2 without covering the no-project launch it already names for `agents/discovery.md`. Direction: the spec states what step 2 does with no `PROJECT_DIR` (see Spec gaps). Then the prose states it, criterion: new: `pipelines/discovery.md` step 2 states how init's First runs, which have no `PROJECT_DIR`, decide a match.
3. `tests/acceptance/test_backlog.py:114` - test - `test_ticket_run_url_in_source_matches_by_number` claims a run URL in a ticket's Source line matches, and matches by number. The implementer's record has item rows for :114 and :117 but no claim row for :114's name claims. Direction: run and record, as `claim tests/acceptance/test_backlog.py:117` rows: (a) "Source read for ids": break `scripts/backlog.py:174`, drop `source` from the id text; :117 must fail (`match ticket T-1` before, `file` after). (b) "by number": break `RUN_URL`/`_read_ids` (`backlog.py:72,119`) so the id is the whole URL instead of its number; the finding `<RUN>/job/3` and the Source `<RUN>` then differ, and :117 must fail.
4. `tests/acceptance/test_backlog.py:197` - test - `test_missing_backlog_and_missing_ticket_file_do_not_fail` claims two things. The record has claim rows only for the ticket-file half (:203, :204). Nothing records "a missing BACKLOG.md does not fail". Direction: break `scripts/backlog.py:142-143` (drop the `except FileNotFoundError` in `bullets()`, so the OSError reaches `main` and exits 2). Record a `claim tests/acceptance/test_backlog.py:203` row whose failing line is the `match()` helper's exit assertion (:58; exit 0 before, 2 after). Also record the `test_match_table` row "name() differs from another name" (:88) explicitly. Today only the item row's "..." covers it. Use a working wrong implementation, for example `matches()` returning True whenever both sides name symbols (`backlog.py:129-130`), which fails :98 for that row (`file` before, `match backlog 1` after).
5. `tests/acceptance/test_backlog.py:163-169` - test - `test_board_answered_is_skipped_and_queued_is_compared` depends on the board helper's data: Q3 is queued only because `board()` writes `maxOpenQuestions: 1` (:43) and board.py's cap and promotion rules queue the third item. The test never asserts that condition (common.md Tests: a test whose meaning depends on the data first asserts it). If board.py's queueing changes, or the helper's cap line is dropped, :169 keeps passing on an open item and no longer checks queued items. Direction: after `self.board(...)`, run `board.py <QUESTIONS.md> list` and assert Q1's state is `answered`, Q2's `open`, and Q3's `queued`. That precondition fails when the `maxOpenQuestions: 1` write at :43 is removed (Q3 becomes `open`). :169 stays the check that fails when `board_items()` (`backlog.py:201`) skips every non-open item (`match board Q3` before, `file` after).

## Acceptance criteria

1. Match table rows - pass. Rows `test_backlog.py:66-80` assert the printed line for each table row. The symbol-less-item row (:68) and the shared-symbol-without-file row (:71) are present, and the record has a failing break per row.
2. Several files, flat symbols - pass. Rows :81 and :82. Per-file pairing, run as a working rejected alternative, failed :98.
3. Extraction - pass. Rows :84, :86, :87, :89, :90. `#<n>` matches a bullet (:73-74) and a ticket's Source (:106). The run URL matches a bullet (:76) and a Source line (:117). A Source line never gives a file or symbol (:108-109).
4. Order and candidates - pass. Bullet beats ticket (:140), ticket beats board (:153), and the first bullet wins (:140). A multi-line bullet reports its first line and its continuation line is compared (:145). Closed statuses are skipped (:159), another project's ticket matches (:161), an answered item is skipped and a queued one is compared (:167-169). No single case holds all three kinds. The two pairwise orders fix the only allowed order of three sequential loops, so the three-way case follows. The queued case carries finding 5.
5. Board off or missing, malformed graph, missing files - pass on code and tests (:184, :187, :194-195, :203-204). The `questionBoard: true`, no-QUESTIONS.md case asserts exit 0 and the stderr line but not stdout `file` (note below). The missing-BACKLOG.md half lacks a claim row (finding 4).
6. tag - pass (:217-233): all five tags at the start and later in the first line, a second-line tag, an unknown word, leftmost of two.
7. tally - pass (:237-250): distinct values; exit 2 with empty stdout for a wrong count, a negative number, a non-number, `+3`, `1_0`, and a non-ASCII digit.
8. next.py and run-pass.py through `tag()` - pass. Both `TAG` constants are deleted and both call `backlog.tag`. `test_next.py:66` covers a second-line tag. run-pass scans only `- ` lines, so its half holds at the base too. `git diff origin/main...HEAD` touches neither `test_next.py` nor `test_run_pass.py`, so no assertion was edited. I did not rerun these suites; the implementer's record shows them green (58 and 112 OK).
9. `test_allow_coverage.py` and `test_load_budget.py` - pass (run in `commands.lint`: 19 OK, 4 OK). The `Bash(python3 $scripts/backlog.py *)` rule is at `scripts/allow.sh:89`.
10. Prompt text - pass. The manage.md Backlog intake no longer states the table, the extraction, or the count fields, and reaches them through `backlog.py` and its header. The three pipelines and `agents/discovery.md` point at the script or its header. Tag meanings, Triage, Follow-ups, Intake placement, the evidence-merge sentence, and the per-item `triage:` lines are intact. Finding 2 is a separate defect in the discovery.md call.
11. No INVARIANTS.md regressions - pass with finding 2 (see below).

## Invariants touched

- Rules agree across agents: holds. The match rule and count line are stated once, in the `scripts/backlog.py` header, and every former statement points there. A grep of agents/, commands/, pipelines/, references/, and docs/ found no other statement. `agents/discovery.md:83` still sends triage recommendations to manage.md, which is correct.
- Merging stays gated: holds (no gh pr call added).
- Plugin paths stay portable: holds (every new call uses `${CLAUDE_PLUGIN_ROOT}`).
- State upgrades: not touched (no template, migration, or state format change).

## Lint

`commands.lint` was run in the scratch through run.sh: `bash -n`, `py_compile`, shellcheck, `test_allow_coverage.py` (19 OK), `test_load_budget.py` (4 OK), and `migration-check.sh` all came back clean.

## Mutation record

`mutation-items.sh check <task checkout> origin/main reports/ENG-253-implementer-4.md` exited 0 with no output: every item has an item row and the hash is current. There is no earlier acceptance-test report, so nothing is skipped. I read the claim rows against the test names. The gaps are findings 3 and 4. The other claim rows cite an assertion that checks the claim.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- `tests/acceptance/test_backlog.py:187` checks the stderr line for `questionBoard: true` with no QUESTIONS.md but not that stdout is `file`, which criterion 5 names. Comparing the whole `self.match(...)` tuple's first element to `file` closes it.
- `tests/acceptance/test_backlog.py:146` (`tail text a/x.py \`bar\`` gives `file`) fails only on a trivial "always match" break. It adds little beyond :145.
- `tests/acceptance/test_backlog.py:200`: `if os.path.exists(BACKLOG.md)` is always false in `ScratchCase`, because `init-state.sh` writes no BACKLOG.md. It is harmless, but a plain absence assertion reads better.
- Extraction edge cases, all within the token rule and the design Default (a missed extraction files a duplicate):
  - a backticked span with spaces that holds a `/` becomes one file string (`` `bash scripts/checkout.sh scratch` ``);
  - double-backtick code spans mis-pair `TICKED` and can yield an empty-string symbol (seen on the live ENG-253 Scope);
  - `and/or`, `N/A`, and `12/20` count as files;
  - `##14` reads as issue 14.
  Two items that share such a token and name no symbols would match.
- `scripts/backlog.py:134-136` `read_text` uses the locale encoding with `errors="replace"`; `run-pass.py` opens BACKLOG.md with `encoding="utf-8"`. Under a C locale, non-ASCII text in a path or symbol would not compare equal to the finding's. Low impact.
- `scripts/run-pass.py:657`: `tag()` splits with `str.splitlines()`, which also breaks on `\x0c`, `\x1c`, and ` `. A BACKLOG line holding one of these before a `(milestone)` tag would read `none` where the base found the tag. No production writer emits these, so it is not reachable in practice.
- `commands/manage.md` "Exit 2: the state is unreadable" omits that exit 2 is also a usage error (a malformed call). Filing the finding is still the right action.
- `agents/discovery.md:16-18` compares every project's QUESTIONS.md, while the script compares only `PROJECT_DIR`'s board when `questionBoard` is true. This was already so before the diff, which now points the rule, not the candidate set, at the header.
- `scripts/backlog.py:186-190` `board_call` has no subprocess timeout. Sibling board calls are also untimed, and board.py reads take no lock.

## Coverage

- Reviewed: `scripts/backlog.py`, `scripts/next.py`, `scripts/run-pass.py`, `tests/acceptance/test_backlog.py`, `commands/manage.md` (Backlog intake in full), `pipelines/discovery.md`, `pipelines/retro.md`, `pipelines/standalone.md`, `agents/discovery.md`.
- Also read: `commands/init.md` step 5; siblings `scripts/state.py`, `scripts/ticket-deps.py`, `scripts/ticket-lint.py` `scope_paths`, and `bot/board.py` list/get; `tests/acceptance/fixture.py` and `test_next.py`.
- Probes: extraction on the live BACKLOG.md and graph; `match` with an empty `PROJECT_DIR` (exit 2); the ENG-260 Out of scope match.
- REPO.md Review checklist: the Every diff, Engine prompts, and Scripts sections were applied. The destructive-step item does not apply (no destructive step). Bot and Hook do not apply.
- No UI (`commands.preview` empty), so no UI inspection ran. No acceptance suite was run (review runs none). LSP was not available; callers of the deleted `TAG` constants were found by grep (none left).

## Spec gaps

- Ticket Scope (Candidates, "the `## Scope` section of its ticket file") - whether the `**Out of scope:**` paragraph inside `## Scope` (templates/ticket.md) is compared when matching a finding to an open ticket. As written, a finding about a file a ticket explicitly excludes matches that ticket and is dropped: live repro `match ticket ENG-260` for a `declines.py` finding. `scripts/ticket-lint.py` `scope_paths` cuts at that paragraph. Proposed fix: compare Scope only up to `**Out of scope:**`, with a criterion that a ticket whose Out of scope alone names a file does not match a finding on that file. The ticket agent decides.
- Ticket Scope (Prompt edits, `pipelines/discovery.md` step 2) - what step 2 does on init's First runs, which pass no `PROJECT_DIR` (`commands/init.md` step 5 follows steps 2 and 3), where `backlog.py match` exits 2 and every item is filed undeduplicated. Proposed fix: either step 2 states that with no `PROJECT_DIR` the reader compares each item with BACKLOG.md bullets under the `scripts/backlog.py` header's rule by hand, as `agents/discovery.md` does, or `backlog.py match` gains a form that takes `FACTORY_DIR`. Add a criterion naming the case. The ticket agent decides.

## Verdict
verdict: NEEDS_SPEC
tip: fd7fc6472fc7b797c360cc36e26d4604e802ba30

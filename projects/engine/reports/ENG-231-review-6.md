# ENG-231 review 6

- Ticket: ENG-231 (Bug, risk high). Branch `eng-231-next-py-chat-design-wait`, tip `931a0961d43c04280e99ee545b44f097bb8907c5`, base `origin/main` 2828c80 (the current origin/main).
- Mode: full review. This is the first review of the ticket, so delta mode does not apply.
- Scratch: `worktrees/review-eng-231-next-py-chat-design-wait`.

## Blocking findings

None.

## Acceptance criteria

1. Regression: drive pass, chat, design stage, open handoff, and a tagged chore give `pick: run`, `forced: yes`. **pass**. Test: `test_next_chat.py:61-64`. The implementer's base run failed at C:64 with `('milestone M5','no') != ('run','yes')`, which is the assertion that names the bug. The fix is in rule 1 (`next.py:blocked`), the cause the ticket names.
2. **pass**.
   - `wait` / `no` with a why that names M5, the step, and Q1, for all 5 stages: `C:66-73`. At the base this failed for all 5.
   - Each of the 13 no-fire conditions has a row in `C:106-120`. Every row first asserts that the starting state is blocked (`C:126`), then asserts that the milestone pick stands (`C:129`) and that no handoff appears in the why (`C:130`).
3. **pass**.
   - Unknown value: exit 1, stderr names the value, stdout is empty (`C:133-136`).
   - Rows for drive-pass unset, step 3, and lean each exit 0 (`C:138-148`).
   - In `next.py:230-241` the read is gated on drive pass, plain form, and a design stage.
4. **pass** for the parts I could check by reading and probing.
   - `git diff origin/main -- tests/acceptance/test_next.py` is empty.
   - The per-rule break table covers all 16 rows of `RULES`, and a test that runs locally catches each break.
   - I did not run test_next (review runs no acceptance tests). The implementer records 52/52 passing.
   - My own differential probe (below) found no parity difference.
5. **unverified**. It needs the CI acceptance run on the PR head to show `test_next_property` ran and passed. That is tech-lead's to confirm. My oracle probe (below) found no counterexample.
6. **unverified**, for the same reason as 5.
7. **pass**. `C:151-175`: a stub package shadows hypothesis.
   - With `CI` unset the module skips, and the skip reason names the package and the requirements file.
   - With `CI=true` it fails with `failures=2`.
   - The stub bodies of `P:170` and `P:173` call `self.fail`, so a setUp that neither skips nor fails is caught.
8. **pass**.
   - `requirements_problem` and the tests at `test_ci_shard.py:177-193` have three negative subtests: no step, step after the shard call, and step only in another job.
   - At the base this failed at S:178 (recorded).
   - `requirements.txt` holds `hypothesis==6.100.0`.
9. **pass**.
   - `next.sh` is `exec python3 "$(dirname "${BASH_SOURCE[0]}")/next.py" "$@"`.
   - `commands.lint` passes in my scratch: bash -n, py_compile (which includes next.py), shellcheck -S warning (which includes the wrapper), allow coverage, and migration-check.
10. **pass**.
    - manage.md rule 1 states the chat blocked case.
    - The **design** terminal states `blocks=<milestone id>`.
    - The guide's chat paragraph, `pick: wait` sentence, and Developing note match the code.
    - The declines.py docstring is true: merge.sh does `sys.path.insert`, and next.py runs from `scripts/`.
    - The next.py docstring carries the full former header plus the new rule.
11. **pass**.
    - manage.md is 175144 bytes at the tip and 175146 at the base.
    - `test_load_budget.py` exists at the base with `MANAGE_LIMIT = 175146`, and the check is `size <= limit`.
12. **pass**. No INVARIANTS.md regressions (see below).

## Invariants touched

- **Rules agree across agents: holds.**
  - manage.md Mode `next` rule 1, the drive **design** terminal, docs/guide.md, and the next.py docstring all state the chat-blocked case the same way.
  - The only other `blocks=` filing rule is the retro handoff (manage.md:1405), which is keyed by its own milestone. It is consistent.
  - `retro-gather.sh` never reads `blocks` (its header, line 126).
  - pipelines/milestone.md "Design stages in chat" stays true.
  - The `drive-loop.sh:46` header ("nothing can move until the owner answers") is one of the files the ticket keeps unchanged. See the notes.
- **Merging stays gated: holds.** No gh calls were added.
- **Plugin paths stay portable: holds.** No command or agent path changed.

## Probes run (review's own, no test files)

- **CLI parity** (`/tmp/review-ENG-231/cli.sh`). I ran base next.sh (copied from origin/main into the scratch's `scripts/`) and the branch next.sh across 19 argument forms:
  - no args, `""`, a nonexistent dir, trailing slash, empty subcommand, lean with an extra arg, unknown subcommand;
  - report with count `003` and `0`, an uppercase agent, an empty agent, an id holding `/`;
  - gaps with an extra arg, a bare `report`, and a report with 5 args.
  - Every form gave the same exit code and stdout.
- **State differential and oracle** (`/tmp/review-ENG-231/probe.py`, seed 7). I ran 400 random states drawn like the Hypothesis strategy, plus random lean (20%) and an unset drive pass (15%).
  - Every state outside the chat-rule condition gave byte-identical stdout and the same exit code from base and branch.
  - On the 320 or so drive-pass plain-form states, both property assertions held: 56 forced cases, 22 waits, 12 states where the chat rule fired.
  - 0 failures.
- **Prose checks.** I read `board.py` list (column 4 is `blocks`), `gloss` (`M5 (title)`, comma-joined, which is the form `open_handoffs` splits), and `free`/`load_cap`/`is_open` (they match the oracle's slot rule).

## Mutation record check

- `mutation-items.sh` over `origin/main..HEAD` prints `at 931a0961d43c04280e99ee545b44f097bb8907c5 3b3a63037d475d7b`. That equals the hash quoted in implementer-5's Mutation checks.
- No acceptance-test report exists for this ticket.
- Every item the script prints has a row whose failing `file:line` is the item's own:
  - S:177/178/181/187/188/190/193;
  - C:58 through C:193, including all 5 rows at C:68, 7 at C:86, 13 at C:122, and 3 at C:143;
  - P:109/149/153/155/159/162/170/173.
- Each test name's claims have claim rows that point at the asserting line. For example C:66 has "with nothing else", "waits", "naming milestone", "step", and "handoff", and C:182 has "after the tagged item rule" at C:193.
- Rejected alternatives appear where a name states a choice: prefix match, any token, any kind, open-only, no comma split, any env value, all stages 0-4, and reading the graph first.
- One mutation reproduces the base: the chat branch set to `if False:`.
- P-file rows ran against a stand-in hypothesis. Criterion 4 rests on none of them, as required.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- `tests/acceptance/test_load_budget.py:7`: its comment says "Lower whenever the file shrinks; never raise it". manage.md shrank by 2 bytes, and `MANAGE_LIMIT` stays at 175146. The ticket keeps pre-existing tests unchanged, so this is a follow-up, not this ticket's fix. The implementer flagged it too.
- `tests/acceptance/test_next_property.py:149-162`: each property checks only the examples that hit its case (forced in the first, blocked and idle in the second). Nothing asserts that the generator produced such examples. With 100 derandomized examples and the `quiet` split, my random analogue hit both cases often (56 forced and 22 waits in about 320 examples), so the risk is low. Hypothesis `event()` or a per-run count would make a generator change that starves the case fail loudly.
- `scripts/drive-loop.sh:46`: the header says `pick: wait` means "nothing can move until the owner answers". A chat design handoff waits on the owner running an interactive session, which is close to but not the same as answering. The ticket keeps this header unchanged by name, so this is no finding here.
- `scripts/next.py:348`: a `blocks` cell starting with a comma would give an empty first token. board.py's `gloss` never writes that form (it joins non-empty tokens with `, `), so production code cannot reach it.
- `scripts/next.py:224-227`: a failed `board.py list` now reads as empty output. The bash `$(... || true)` kept any partial stdout. The ticket and docstring state the new reading, and board.py prints nothing before its failure paths.

## Coverage

- **Files reviewed:**
  - `scripts/next.py`, line by line against the base `next.sh` embedded Python and prelude, rule by rule;
  - `scripts/next.sh`, `scripts/declines.py`, `commands/manage.md` (both hunks plus related lines 1069, 1137, 1147, 1389-1405, 1505-1515), `docs/guide.md`;
  - `.github/workflows/ci.yml`, `tests/acceptance/requirements.txt`, `tests/acceptance/test_ci_shard.py`, `tests/acceptance/test_next_chat.py`, `tests/acceptance/test_next_property.py`;
  - `bot/board.py` (list, free, gloss, cap) and `pipelines/milestone.md` "Design stages in chat", for context.
- **Checklists applied:**
  - spec-checklist Contracts, Scope, Naming, and Engine invariants (only the items whose paths apply);
  - REPO.md Review checklist: Every diff, Engine prompts (manage.md), and Scripts. Usage header against parsing: probed. Git commands, destructive steps, and systemd PATH: none added. next.py uses `bash` and `sys.executable` (the `python3` the wrapper execs), as the base used `bash`/`python3` from PATH.
  - LESSONS.md entries for `scripts/**` and `tests/acceptance/**`: no destructive step, script contract stated, no git-version dependence.
- **Exemplar:** `test_lock.py`, ScratchCase with subTest tables. It is followed.
- **Not reviewed or run:**
  - the acceptance suite, including `test_next`, `test_next_chat`, and `test_next_property` (review runs no acceptance tests);
  - the real Hypothesis run (not installed in the sandbox; criteria 5 and 6 rest on CI).
- **UI inspection:** not run. The diff changes no UI and `commands.preview` is empty.
- **LSP:** not available.

## Verdict
verdict: APPROVE
tip: 931a0961d43c04280e99ee545b44f097bb8907c5

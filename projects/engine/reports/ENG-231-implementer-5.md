# ENG-231 implementer 5

- Ticket: ENG-231 (Bug, risk high)
- Branch: `eng-231-next-py-chat-design-wait`
- Tip: `931a0961d43c04280e99ee545b44f097bb8907c5` (4 commits on base `origin/main` 2828c80)
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-231-next-py-chat-design-wait`
- The `checkout.sh task` call reused a checkout that was already there. It had no `origin/<branch>` ref and its tip was the base, so under the common.md Skips rule there was no pre-call record or own-commit check.

## Files touched

- `scripts/next.py` (new): the full former `next.sh` logic, prelude included. The reader builds one `State`. `RULES` is an ordered table of `Rule(name, when, pick, why, forced)` rows. `decide(state)` returns the first matching row. `merge`'s `then:` is `decide` over the rows after it. The rows that read an unreadable file raise `Failure` (exit 1) at the position where the bash raised it. Also adds the new chat-stage blocked rule and the lazy `designQuestions` read.
- `scripts/next.sh`: now a 4-line wrapper, `exec python3 .../next.py "$@"`. Its header points to next.py's docstring.
- `scripts/declines.py`: docstring importer sentence.
- `commands/manage.md`: Mode `next` rule 1 bullet (chat-mode blocked case, tightened) and the drive **design** terminal sentence (`blocks=<milestone id>`). Size 175144 bytes, base 175146.
- `docs/guide.md`: three edits. The `designQuestions: chat` paragraph, the `pick: wait` sentence, and a Developing line for the acceptance suite's optional dependency.
- `.github/workflows/ci.yml`: an "Install acceptance test dependencies" step (`python3 -m pip install -r tests/acceptance/requirements.txt`) before the shard step in the `acceptance` job.
- `tests/acceptance/requirements.txt` (new): `hypothesis==6.100.0`.
- `tests/acceptance/test_next_chat.py` (new): example cases for criteria 1-3, the property guard test (criterion 7), and a graph-error order test.
- `tests/acceptance/test_next_property.py` (new): Hypothesis properties for criteria 5-6, plus the skip/fail guard.
- `tests/acceptance/test_ci_shard.py`: two new tests (workflow install check, `==` pin). No existing test or assertion changed.

## Tests run

- `test_next` (parity, unchanged, `git diff origin/main -- tests/acceptance/test_next.py` is empty): 52 tests, all pass.
- `test_next_chat`: 8 tests, all pass. Invariants it checks:
  - In a drive pass, an open or queued handoff whose first `blocks` token is the milestone blocks a design-stage record. A tagged item then runs forced, and with nothing else `wait` is printed, naming the milestone, step, and handoff.
  - The milestone pick stands, with the chat rule not firing, when any of the 13 conditions fails.
  - An unknown `designQuestions` value exits 1 only when the rule's env and stage conditions hold. It exits 0 when unset, at step 3, and in the lean form.
  - With hypothesis unimportable, the property module skips locally and fails under `CI=true`.
  - A malformed graph row exits 1 only after the tagged-item rule.
- `test_next_property`: 2 tests, skipped locally (hypothesis is not installed; reason names the package and `tests/acceptance/requirements.txt`). That skip is the ticket's permitted condition (the On merge Tooling-gaps entry), not a pass. The module also ran 100 examples per property against a local random-draw stand-in for hypothesis (`/tmp/implementer-ENG-231/fakehyp`, not committed): 2 pass. The real Hypothesis run happens only in CI (criteria 5 and 6).
- `test_ci_shard`: 8 tests, all pass. `test_load_budget`, `test_allow_coverage`: pass.
- Callers of the wrapper: `test_drive_loop test_pr test_merge_message test_stale_body test_merge test_load_budget` 144 tests OK; `test_run_pass` 112 tests OK.
- `commands.unit` (`bot/tests`): 155 tests, OK (61 skipped: discord.py absent, the existing Tooling gap).
- Acceptance spec files added or edited (each run alone, `commands.acceptanceSetup` empty):
  - `cd tests/acceptance && python3 -m unittest test_next_chat`: OK, 8 tests.
  - `python3 -m unittest test_next_property`: OK, skipped=2 (condition: hypothesis not installed; the ticket permits this skip).
  - `python3 -m unittest test_ci_shard`: OK.
- The whole `commands.acceptance` suite was not run (that run belongs to acceptance-test).

## Pre-existing tests edited

- `tests/acceptance/test_ci_shard.py`: added `requirements_problem` and the tests `test_acceptance_job_installs_the_test_requirements_before_the_shard_step` and `test_requirements_pin_hypothesis_exactly`. The ticket's Scope allows the workflow check "beside the existing ones in test_ci_shard.py". No existing assertion changed.

## Doc claims

- next.py docstring, the whole former next.sh header with "next.sh" kept as the command name callers run. Added or changed sentences:
  - "Callers run it through scripts/next.sh, which passes its arguments and exit code through." True by `scripts/next.sh` `exec python3 .../next.py "$@"`.
  - "The rules are one ordered table (RULES); the first row whose condition holds gives the pick." True by `next.py:RULES` and `decide`.
  - "The record is blocked when its step waits on board items that are all still open (`open` or `queued` ...), or, in the plain form under CODE_FACTORY_DRIVE_PASS=1, when all of these hold: ... the milestone id." True by `next.py:blocked`, `open_handoffs`, and `read_milestone_mode`.
  - "Those stages run only in an interactive session then, so a pass would only file the handoff again." True by manage.md drive table rows 1343-1345 (terminal **design** under chat).
  - "The reasons name the milestone, its step, and the handoff ids." True by `next.py:blocked` (both strings).
  - "PROJECT.md is read only when the env and step conditions hold: ... no file, no frontmatter, no line, or `board` is board mode, `chat` is chat mode." True by `read_milestone_mode` and `frontmatter_value`.
  - "A failed `discovery.sh due` is not due, and a failed `board.py list` or `board.py free` reads as empty output." True by `read_state` and `board_out`.
  - Exit 1 list: "checkpoint.json that is not an object" and "a `designQuestions` value other than `board` or `chat` while it is read". True by `read_state` (raises `Failure`) and the "designQuestions unreadable" row.
  - The usage text: "1 when the <PROJECT_DIR> argument is missing or empty". True by `check_args`; bash `${1:?}` also failed on an empty string.
- next.sh header: "Runs scripts/next.py with this script's arguments and passes its stdout, stderr, and exit code through. next.py's docstring holds the usage and the full contract." True by `exec`.
- declines.py: "Imported by merge.sh decline and next.py, never run as a command; merge.sh puts this directory on sys.path first, and next.py runs from it." True by `merge.sh:74` (`sys.path.insert`) and next.py running from `scripts/`, so its directory is `sys.path[0]`.
- manage.md rule 1: "It is blocked while every `waiting` board item is open, or, in a drive-loop pass under `designQuestions: chat`, while its stage is before `3 tickets` and its **design** handoff is open: the rules below pick first; with nothing able to move, `pick: wait` (or `merge`, `then: wait`)." True by `next.py:blocked` and the `wait`/`merge` rows. "Open" covers open or queued, as before.
- manage.md design terminal: "... to run in an interactive session, its handoff filed with `blocks=<milestone id>`". This is a prompt rule; `next.py:open_handoffs` reads that cell.
- guide.md, chat paragraph: "While that handoff is open, a drive loop treats the milestone as waiting on you: other work is picked first, and when nothing else can move the loop ends on `pick: wait`." True by `next.py` RULES order and `drive-loop.sh` (wait ends the loop).
- guide.md, `pick: wait` sentence: "(only your answers, or the interactive session a design handoff asks for, can move the project)". True by the chat-blocked `wait`.
- guide.md, Developing: "next.py property tests run when tests/acceptance/requirements.txt is installed". True by the `test_next_property.py` import guard.

## Pinned outputs

None.

## Bug regression

- Base: `origin/main` 2828c809482eb74c9a5fe0dc34ce1fd7555fe618, scratch `regress-ENG-231` (removed afterwards).
- Copied `tests/acceptance/test_next_chat.py` and ran `cd tests/acceptance && python3 -m unittest -v test_next_chat.ChatDesignStageTest`. That was the file at commit 7b3f9d3; the regression assertions are unchanged since then.
- Results at base:
  - `test_open_handoff_lets_a_tagged_item_run` failed at its pick assertion: `('milestone M5', 'no') != ('run', 'yes')` (criterion 1).
  - `test_open_handoff_with_nothing_else_waits_naming_milestone_step_and_handoff` failed for all 5 stages: `('milestone M5', 'no') != ('wait', 'no')` (criterion 2).
  - `test_unknown_design_questions_value_fails_only_when_the_rule_reads_it` failed at `(returncode, stdout) == (1, "")` (criterion 3; the base exits 0).
  - The blocks-form and condition-row tests also failed, at their "is blocked" checks.
- The workflow check at the base `ci.yml` failed with `'no step installs tests/acceptance/requirements.txt' is not None` (`test_ci_shard.py:178`), and the pin test errored because there is no `requirements.txt` (criterion 8).

## Mutation checks

Built from: `at 931a0961d43c04280e99ee545b44f097bb8907c5 3b3a63037d475d7b`. A rerun at the final tip printed the same line.

Setup:
- The checks ran in scratch `mutate-ENG-231` (`checkout.sh scratch ... mutate-ENG-231 <branch> <branch>`). The task checkout was clean (empty status), so there was nothing to copy.
- Provisioning: none needed (stdlib only). `PYTHONDONTWRITEBYTECODE=1`, and the scratch `__pycache__` was cleared before each break. `test_next_property` breaks used the local stand-in hypothesis on `PYTHONPATH`.
- `tree-record.sh` before: empty listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`. After: identical.

How each break was checked:
- Each break was an exact text replacement, run, then `git checkout -- <file>` and `git diff --exit-code` (clean every time).
- A break counts only when the expected `file:line` is the innermost test-file frame of a FAIL for the expected subTest.

Abbreviations: `N` = scripts/next.py, `C` = tests/acceptance/test_next_chat.py, `P` = tests/acceptance/test_next_property.py, `S` = tests/acceptance/test_ci_shard.py, `Y` = .github/workflows/ci.yml, `R` = tests/acceptance/requirements.txt.

| item | break (file: change) | rejected alternative | failing assertion |
|---|---|---|---|
| S:177 test | Y: remove the install step | | S:178 |
| S:177 claim "installs the test requirements" | Y: remove the install step | | S:178 |
| S:177 claim "before the shard step" | Y: move the install step after the shard step | installed after use | S:178 |
| S:177 claim "acceptance job" | Y: move the install step into the `check` job | installed in another job | S:178 |
| S:178 | Y: remove the install step | | S:178 |
| S:181 | Y: rename the step to "Install test deps" | | S:181 |
| S:187 row "no step" | S `requirements_problem`: `return None` when no install found | | S:188 |
| S:187 row "step after the shard call" | S: order check `if False:` | | S:188 |
| S:187 row "step only in another job" | S: search all of `jobs` instead of the job | any job | S:188 |
| S:188 | S: order check `if False:` | | S:188 |
| S:190 test | R: `hypothesis>=6.100.0` | | S:193 |
| S:190 claim "pin exactly" | R: `hypothesis>=6.100.0` | a range | S:193 |
| S:190 claim "hypothesis" | R: `pytest==8.0.0` | | S:193 |
| S:193 | R: `hypothesis>=6.100.0` | | S:193 |
| C:58 | N `main`: `return 3` | | C:58 |
| C:61 test | N `blocked`: chat branch `if False:` (base behavior) | | C:64 |
| C:61 claim "open handoff" (blocks) | N: chat branch `if False:` | base | C:64 |
| C:61 claim "lets a tagged item run" | N: remove row "tagged item" | | C:64 |
| C:64 | N: chat branch `if False:` | | C:64 |
| C:66 test | N: chat branch `if False:` | base | C:71 |
| C:66 claim "with nothing else" | N: row "blocked milestone moves" `when` = `blocked(s)` (ignores movers) | blocked always keeps the milestone pick | C:71 |
| C:66 claim "waits" | N: chat branch `if False:` | | C:71 |
| C:66 claim "naming milestone" | N: wait why drops `mid` | | C:73 |
| C:66 claim "step" | N: wait why drops step | | C:73 |
| C:66 claim "handoff" | N: wait why drops handoff ids | | C:73 |
| C:68 row "0 criteria" | N `blocked`: stage set without "0 criteria" | | C:71 |
| C:68 row "1 design" | N: stage set without "1 design" | | C:71 |
| C:68 row "1b design approval" | N: stage set without it | | C:71 |
| C:68 row "2 plan" | N: stage set without it | | C:71 |
| C:68 row "2b design questions" | N: stage set without it | | C:71 |
| C:71 | N: chat branch `if False:` | | C:71 |
| C:73 | N: wait why drops handoff ids | | C:73 |
| C:75 test | N `open_handoffs`: token = whitespace split only | | C:90 |
| C:75 claim "blocks forms that name the milestone" | N: token = first whitespace word only when a gloss follows | | C:90 |
| C:86 row "M5" | N: token `""` unless the cell has a space | requires a gloss | C:90 |
| C:86 row "M5, M7 (other)" | N: token split on whitespace only | no comma split | C:90 |
| C:86 row "M5,M7" | N: token split on whitespace only | no comma split | C:90 |
| C:86 row queued | N: handoff state `== "open"` | open only | C:90 |
| C:86 row `"chat"` | N `unquote`: no quote strip | | C:90 |
| C:86 row `'chat'` | N `unquote`: no quote strip | | C:90 |
| C:86 row `chat   # ...` | N `unquote`: no comment strip | | C:90 |
| C:90 | N: token split on whitespace only | | C:90 |
| C:92 test | N: `drive_pass=True` | | C:129 |
| C:92 claim "milestone pick stands" | N: `drive_pass=True` | | C:129 |
| C:92 claim "when any condition fails" | rows below, one break each | | C:129 / C:130 |
| C:122 row "drive pass unset" | N: `drive_pass=True` | | C:129 |
| C:122 row "drive pass 0" | N: drive_pass = env var set at all | any value | C:129 |
| C:122 row "drive pass true" | N: drive_pass = env var set at all | any value | C:129 |
| C:122 row "designQuestions board" | N: `value in ("chat", "board")` | | C:129 |
| C:122 row "designQuestions absent" | N: `value in ("chat", None)` | missing = chat | C:129 |
| C:122 row "no PROJECT.md" | N: `value in ("chat", None)` | | C:129 |
| C:122 row "step 3 tickets" | N: `DESIGN_STAGES` to `STAGES` in `blocked` and the read gate | all stages 0-4 | C:129 |
| C:122 row "step 4 questions" | same | all stages 0-4 | C:129 |
| C:122 row "no board item" | N: chat branch without `and handoffs` | | C:129 |
| C:122 row "longer id sharing the prefix" | N: `token.startswith(mid)` | prefix match | C:129 |
| C:122 row "milestone only as a later token" | N: `mid in` all tokens | any token, not the first | C:129 |
| C:122 row "decision item blocking it" | N: drop the `kind == "handoff"` check | any kind | C:129 |
| C:122 row "answered handoff" | N: states include `"answered"` | | C:130 |
| C:126 | N: chat branch `if False:` | | C:126 |
| C:129 | N: `drive_pass=True` | | C:129 |
| C:130 | N: handoff states include `"answered"` | | C:130 |
| C:132 test | N: `elif value not in (None, "board")` to `elif False:` | | C:135 |
| C:132 claim "unknown value fails" | same | unknown = board | C:135 |
| C:132 claim "only when the rule reads it" | N: read gate without `state.drive_pass` | read whenever plain | C:146 |
| C:135 | N: unknown value treated as board | | C:135 |
| C:136 | N: error message without the value | | C:136 |
| C:143 row "drive pass unset" | N: read gate without `state.drive_pass` | read in interactive `next` | C:146 |
| C:143 row "step 3 tickets" | N: read gate uses `STAGES` | | C:146 |
| C:143 row "lean form" | N: read gate without `not state.lean` | | C:146 |
| C:146 | N: read gate without `state.drive_pass` | | C:146 |
| C:147 | N: remove row "milestone record" (row unset); also N: remove row "lean drained" (row lean) | | C:147 |
| C:166 test | P stub `setUp`: `skipTest` to `return` | | C:168 |
| C:166 claim "skips locally" | same | runs instead of skipping | C:168 |
| C:166 claim "naming the package" | P: MISSING says "a package" | | C:169 |
| C:166 claim "and requirements" | P: MISSING without the requirements path | | C:170 |
| C:168 | P: `skipTest` to `return` | | C:168 |
| C:169 | P: MISSING says "a package" | | C:169 |
| C:170 | P: MISSING without the path | | C:170 |
| C:172 test | P: CI check `if False:` | skips under CI | C:174 |
| C:172 claim "fails under ci" | same | | C:174 |
| C:174 | P: CI check `if False:` | | C:174 |
| C:175 | P: CI branch `raise RuntimeError` (an error, not a failure) | | C:175 |
| C:182 test | N: remove row "graph unreadable" | | C:188 |
| C:182 claim "malformed graph row exits 1" | same | | C:188 |
| C:182 claim "after the tagged item rule" | N: move row "graph unreadable" before "tagged item" | reading the graph first | C:193 |
| C:188 | N: remove row "graph unreadable" | | C:188 |
| C:189 | N: `graph_error = "malformed table row"` | | C:189 |
| C:193 | N: move "graph unreadable" before "tagged item" | | C:193 |
| P:109 | N `main`: `return 3` (stand-in hypothesis) | | P:109 |
| P:149 test | N: remove row "tagged item" | | P:153 |
| P:149 claim "forced pick runs" | N: remove row "tagged item" | | P:153 |
| P:149 claim "unless an earlier rule fires" | N: move "tagged item" before "milestone record" | forced run beats the live record | P:153 |
| P:153 | N: remove row "tagged item" | | P:153 |
| P:155 | N: "tagged item" row `forced` False | | P:155 |
| P:159 test | N: chat branch `if False:` | | P:162 |
| P:159 claim "wait" | N: chat branch `if False:` | | P:162 |
| P:159 claim "exactly when blocked" | N: wait row `when` = nothing moves (ignores blocked) | | P:162 |
| P:159 claim "and nothing moves" | N: "blocked milestone moves" `when` = `blocked(s)` | | P:162 |
| P:162 | N: chat branch `if False:` | | P:162 |
| P:170 test (stub) | P: `skipTest` to `return` | | P:171 |
| P:173 test (stub) | P: `skipTest` to `return` | | P:174 |

Notes:
- The P-file property rows ran against the local stand-in for hypothesis. Criterion 4 rests no claim on them: each per-rule break below is caught by tests that run locally.
- Per-rule breaks (criterion 4). Each removes one row of `RULES`. Each was run on `test_next` + `test_next_chat`, and each was caught:

| rule removed | caught at (first) |
|---|---|
| designQuestions unreadable | C:135 |
| milestone record | test_next.py:191 / :679 |
| rca | test_next.py:139 |
| debug item | test_next.py:102 |
| discover | test_next.py:276 / :679 |
| tagged item | C:193, test_next.py:679 |
| graph unreadable | C:188 |
| re-specced row | test_next.py:150 / :167 |
| maxMergeRisk unreadable | test_next.py:652 |
| merge | test_next.py:537 / :676 |
| gate-status row | test_next.py:688 / :247 |
| lean pass | test_next.py:328 / :739 |
| lean drained | test_next.py:234 / :739 |
| blocked milestone moves | test_next.py:739 |
| wait | test_next.py:185 / :739 |
| continue | test_next.py:33 (exit 1) |

Tests changed during the checks:
- Deleted two assertions no break could fail: `assertNotIn("slack", done.stdout)` and `assertNotIn("skipped", ...)` under CI.
- Deleted the guard's `returncode == 0` check; `OK (skipped=2)` implies it.
- Line 90 now checks the exit code, so a quote or comment break fails the row's own line, not the helper.
- Added `assertNotIn("handoff", why)` (C:130). Under the answered-handoff break the pick stays `milestone M5`, because the answered item counts as a mover.
- Renamed the property test to `test_forced_pick_runs_unless_an_earlier_rule_fires` and added an assertion for the earlier-rule case.
- Turned the stub bodies into `self.fail`, so a setUp that neither skips nor fails is caught.

## Codegen, build, lint

- codegen and build: not set.
- `commands.lint`: passes (bash -n, py_compile including next.py, `shellcheck -S warning` covering the wrapper, allow coverage, migration-check).
- No acceptance spec was left unrun.

## Invariant check

- Rules agree across agents: upheld. manage.md rule 1 and the design terminal, guide.md, and next.py now state the chat blocked case. drive-loop.sh, run-pass.py, pr.sh, merge-message.sh, stale-body.sh, and tech-lead.md stay true through the wrapper. manage.md `(scripts/next.sh header)` at the merge bullet still resolves through the wrapper's pointer to next.py.
- Merging stays gated: upheld; no gh calls added.
- Plugin paths stay portable: upheld; no command or agent path changes.

## Unverified assumptions added to the ticket

- `hypothesis==6.100.0` installs with pip on the runner's Python 3.12 and provides `HealthCheck.too_slow` and `HealthCheck.data_too_large`, plus `strategies.composite`, `sampled_from`, `lists(unique=, max_size=)`, `tuples`, and `booleans` as the module uses them.
- Fake standing in: the uncommitted stand-in package `/tmp/implementer-ENG-231/fakehyp`.

## Defects fixed in code this ticket adds

- `next.py` `read_state`: a `checkpoint.json` that is not a JSON object now exits 1 with a message. The bash version crashed with a traceback, also exit 1. No test covers it.

## Notes for the manager

- Version check: the Python 3.12 runtime matches CI. shellcheck is present.
- Tech-lead should confirm on the PR head's CI run that `test_next_property` ran and passed, not skipped (criteria 5 and 6).
- `test_load_budget.MANAGE_LIMIT` (175146) is left as is. The file is now 175144 bytes, and the test file's own comment says to lower the limit when the file shrinks; that is left to the owner or a follow-up.
- On merge (REPO.md Tooling gaps) is the manager's to apply.
- Shell-shape slip: I edited one test file once with a python heredoc instead of the Edit tool. It made no difference to the content.

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: 931a0961d43c04280e99ee545b44f097bb8907c5

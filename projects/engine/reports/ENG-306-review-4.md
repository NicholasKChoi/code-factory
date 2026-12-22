# ENG-306 review 4

- Branch: eng-306-port-retro-gather, tip cb520952aa60634e8607682f3523d9266b27651c, base origin/main f04bd5d8 (not stacked). First review, full diff.
- Scratch: review-eng-306-port-retro-gather.

## Blocking findings

- agents/retro.md:31 - contract (text) - The Gather call below this sentence now starts with `python3`, but the sentence still says "with nothing in front of `bash`". The diff makes it false: the call has no `bash`, so the rule it states ("nothing in front of the interpreter") no longer names the command's first word. Scenario: a retro agent wraps the call as `timeout 900 python3 ".../retro-gather.py" gather ...`. Nothing is in front of a `bash` (there is none), so it reads as allowed, but the base `allow.py` rule `Bash(python3 <scripts>/retro-gather.py *)` does not match, and the gather stops for the owner's approval. That is the failure the sentence exists to prevent and that commands/upgrade.md:77 names. The same file's drive-cost call (agents/retro.md:72) already uses the `python3` form. Replacement text: "Run, in its own Bash call with nothing in front of `python3`, so the base `allow.py` rule matches:". Facts kept: its own Bash call; nothing in front of the interpreter; the base `allow.py` rule matches.

## Acceptance criteria

1. Model loads, passes on the live `.sh` before the port and on both impls after; `origin.commit` is the base tip: **pass**. `origin.commit` f04bd5d8 equals `origin/main`. Commit b0fc3042 adds the model before any `.py` exists, and the implementer recorded 87 OK there and 227 passing over both impls (sh from the archive, py live). The later two commits were re-run in part. Per the role rules I ran no acceptance tests.
2. A transition for every case family, and exits 0-4 each observed: **pass**. I checked all 87 transitions against Scope item 1 one by one:
   - gather window-start forms, all 9 rejections, and since-sha equal to the pin;
   - failed gh and failed cost;
   - the pin taken once;
   - 7 usage forms (exit 2), 2 pin failures (exit 3), and the SIGTERM case (exit 4);
   - record ok, keeps keys, no checkpoint, 4 refusals, usage;
   - due yes/no and each reason, working tree, reintegration, archived history, 3 exit-1 forms, 2 usage forms;
   - trigger closing/opening/no, the active-milestone rules (checkpoint id, first section not done with a done M3 after it, otherwise the last), 3 exit-1 forms, usage;
   - handoff clear and every keep reason, the late answer (board.py exit 3), the walk and stop, the empty board, 3 exit-1 forms, 2 usage forms;
   - the unknown subcommand.
   Each check on a file effect is queued and read through the state predicates.
3. Window-start rules equal the `.sh`'s; a test fails if `stateSha` wins or the checkpoint is read with both flags: **pass**. `gather-sha-wins-over-state-sha` uses an unresolvable `stateSha`, and `gather-both-flags-skip-checkpoint` uses unreadable JSON. The implementer's breaks of both failed.
4. Pin taken before the collectors and used for every read: **pass**. `gather-pin-taken-once` (GIT_SHIM plus a late commit from gh) checks LATE-gh is absent. The `Repo.range` HEAD break failed it.
5. SIGTERM gives exit 4, `interrupted`, no manifest, and no live collector; kill before reap: **pass**. InterruptTest and ReapTest now run the `.py` under `sys.executable`, and the signal code is unchanged in the diff.
6. Stdin as an open pipe still finishes with exit 0: **pass**. `RunShapeTest.test_an_open_stdin_pipe_that_never_ends_does_not_hang_the_run` has a cost hook that reads stdin. Dropping `stdin=DEVNULL` at retro-gather.py:196 failed it at :577.
7. Helpers found through the file's own location, and the same result from another cwd: **pass**. `SCRIPTS = os.path.dirname(os.path.abspath(__file__))` (no realpath). The fake plugin dir sits under the scratch root, and `test_the_working_directory_does_not_change_the_result` compares cwd=code against cwd=root. board.py is found via `scripts/../bot` (retro-gather.py:951), and HandoffTest puts board.py in `plugin/bot`.
8. pr-comments goes through the resolver, and the PR set equals the `.sh`'s: **pass**. The body logic is unchanged: the rename diff touches only the header, `sys.argv`, USAGE, `die`, `main`'s first line, and the `__main__` guard. The existing pr-comments tests pass against the `.py` per the record.
9. `record`, `due`, `trigger`, `handoff` keep their output, exits, and file effects: **pass**. RecordTest, DueTest, TriggerTest, and HandoffTest are unchanged in assertions and run the `.py`. The model adds checks that the project or board is unchanged.
10. Messages and usage name `retro-gather.py`, and a test fails otherwise: **pass**. retro-gather.py:185 and USAGE are covered by UsageTest :529, SubcommandUsageTest :1151, and the model's `{script}` patterns. The break `.py`->`.sh` failed :529 and :1151.
11. The suite passes with only the four files in the fake plugin; AllowRuleTest finds the `.py` rule: **pass**. See setUp :112 and :1159. Full suite 119/119 at 94d6a4ce per the record.
12. No `retro-gather.sh` left in agents/commands/pipelines/references/templates, and call lines use the `python3` shape: **pass** for names and call lines. A grep finds `.sh` only in the model's `origin.path`. The surrounding prose at agents/retro.md:31 is wrong (blocking finding above).
13. Every other pre-existing test keeps its assertions: **pass**. Edited tests: RetroCase.setUp and RetroCase.cmd, the two Popen calls, the two stderr name checks, and AllowRuleTest's rule. All are named by Scope 3.
14. Full suite, allow_coverage, load_budget, and py_compile pass: **pass**. I ran `commands.lint` (py_compile, allow_coverage 20 OK, load_budget 8 OK, migration-check) and it exited 0. The full suite is per the implementer's record.
15. No INVARIANTS.md regressions: **pass** (below).

## Invariants touched

- Rules agree across agents: **holds** except agents/retro.md:31 (finding above). Every other statement agrees: upgrade.md:77, manage.md:330/583/728, pipelines/retro.md:24/50/53, and drive.md:85/92/148. allow.py already emits the `.py` rule.
- Plugin paths stay portable: **holds**. Every call uses `${CLAUDE_PLUGIN_ROOT}`.
- State upgrades are never skipped: **holds**. The two template comments change the name only; no field, format, or layout changes.
- No owner answer is lost: **holds**. bot/ is untouched, and handoff still parses through board.py and deletes via `board.py delete --unanswered` with stdin DEVNULL.
- Merging stays gated: **holds**. There is no new gh call; only `gh pr list` and pr-comments.

## Mutation record

`mutation-items.sh check <task checkout> origin/main ENG-306-implementer-3.md` printed nothing besides the JSON-model skip notice, and exited 0. The hash `2c551edb614dee56` at cb520952 is current. No acceptance-test report exists, so I passed no skips.

I checked the claim rows by reading:
- :564 has rows for "open stdin pipe that never ends" and "does not hang the run".
- :580 has rows for "the working directory" and "does not change the result".
- Each row's failing assertion checks its claim.
- The :578 break (`raise Failed`) fails the `source cost ok` assertion and leaves the exit at 0, so it is that assertion's own failure.

The model breaks, which the tool does not itemize, each fail their own transition.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff has no UI.

## Non-blocking notes

- tests/acceptance/test_retro_gather.py:571: the stdin test's cleanup kills gather's group and does not assert that the process is gone, as CLAUDE.md asks. It copies the sibling InterruptTest:543 and ReapTest:630 pattern, and the `proc.stdin.close` cleanup runs first and ends any reader. Low risk.
- The model's `gather-interrupted` input checks only that no manifest is written. That collectors were stopped is checked by InterruptTest, not the model.
- Out of scope, already listed by the implementer: `Scratch.old_scripts` extracts only `scripts/` (fixture.py `_extract_scripts`); drive-cost.py fails a gather when the project has no `reports/`.

## Coverage

- Files reviewed: every file in the diff:
  - agents/retro.md, commands/manage.md, commands/upgrade.md;
  - pipelines/discovery.md, pipelines/milestone.md, pipelines/retro.md;
  - references/manage/drive.md;
  - scripts/retro-gather.py (rename diff against the `.sh`);
  - templates/MILESTONES.md, templates/QUESTIONS.md;
  - tests/acceptance/models/retro-gather.json, test_retro_gather.py, test_retro_gather_model.py.
- Sibling conventions compared: scripts/batch-risk.py:40 and pr-comments.py:36 (`__main__` guard), and scripts/allow.py (the abspath scripts dir).
- LESSONS entries that apply: the script contract is unchanged and the header is kept, and the tests rely on no git-version-specific behavior.
- REPO.md Review checklist: Every diff (no REPO.md field change, plugin paths, rules agree) and Scripts (usage header matches the parsing; the git commands run in the state repo as before; no destructive step is added).
- Not run: the acceptance and model tests (role rule); I relied on the implementer's record. No LSP tool was available.

## Required fixes

- [ ] agents/retro.md:31 - (text) Replace the sentence with: "Run, in its own Bash call with nothing in front of `python3`, so the base `allow.py` rule matches:"

## Verdict
verdict: REQUEST_CHANGES
tip: cb520952aa60634e8607682f3523d9266b27651c
text-only: yes

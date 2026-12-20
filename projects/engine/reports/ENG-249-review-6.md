# ENG-249 review 6

- Branch `eng-249-manage-drive-next-checkouts-pointers`, tip `a8f79f5ce12098a69907d62cc92887e575943b9d` (task checkout at the same tip), base `origin/main` `2489f11c4affa0638cdeeb1ba73ef4e9a16ab3a3`. Full review. Type Chore.
- Diff: `commands/manage.md` only, 53 insertions, 138 deletions. 178,617 B before and 170,614 B after, so 8,003 B smaller (criterion 1 needs at least 8,000, which leaves a 3 B margin).

## Blocking findings

1. `commands/manage.md:1252` (cut at `:1113-1115`) - contract - The cut in Mode `next` step 2 removed the only prose definition of a re-specced `needs_spec` row: its latest `reports/<id>-ticket-<n>.md` is newer than its latest `<id>-spec-gate-<n>.md`. Mode `run` step 1 (`:1252`, "the spec check (Gate order) on `draft` and re-specced `needs_spec` tasks") and the Gate order row (`:827`, "`needs_spec` after re-spec") still act on that rule. It is now stated only in the docstring of the `awaits_gate` function in `scripts/next.py:175`. The module docstring the new pointer cites only says "a re-specced row" and never defines it, and no file under `agents/`, `pipelines/`, `references/`, or `docs/` defines it either. Trace: take a fresh-session `run`, or a drive pass whose pick comes from the `tagged item` rule. That rule sits ahead of `re-specced row` in RULES, so `why:` does not name the regate rows. Now take a `needs_spec` row whose ticket has a `## Re-spec 1` section and whose newest report is a later `spec-gate` NEEDS_SPEC that still waits on `[owner]` gaps. With no definition, step 1 reads "re-specced" off the `## Re-spec` heading and runs spec-gate again on an unchanged ticket on every pass. This fails criterion 3 ("each rule the manager acts on is stated once, where it is acted on") and criterion 4. Direction: state the rule where it is acted on, at Mode `run` step 1, for example "on `draft` and re-specced `needs_spec` tasks (latest `ticket` report newer than its latest `spec-gate` report, Files)". Then win back the added bytes with another cut inside the four owned sections, so criterion 1 still holds at 8,000 B or more. Name the new cut in the report's cut list.
2. `commands/manage.md:1321` and `:1492-1493` - contract - Two edited sentences now say every `drive-loop.sh` pass is a `drive once` session. In `## Mode: drive`, "`drive-loop.sh` runs each pass that way (Fresh-session loop)" dropped the base's exception for a `run` pick under `passDriver: script` outside `--lean`. In `### Fresh-session loop`, "instead runs each pass as a new headless `drive once` session" dropped "except under the pass driver below". The code contradicts both: `scripts/drive-loop.sh` (header, Pass driver) runs `run-pass.py` with no session for those passes, and this repo's REPO.md sets `passDriver: script`. Facts to keep: `drive once` runs a single pass and returns; the loop runs passes as `drive once` sessions; the Fresh-session loop citation; `--lean` / Lean. Direction: restore the exception in both sentences. In Mode drive use "`drive-loop.sh` runs each pass that way except a pass-driver `run` pass (Fresh-session loop)." In Fresh-session loop use "instead runs each pass as a new headless `drive once` session, except under the pass driver below." Not marked (text): with only a 3 B margin, the added bytes need a matching cut elsewhere to keep criterion 1.

## Acceptance criteria

1. pass: 8,003 B smaller than at `2489f11` (the report records the SHA and both counts). `test_load_budget.py` ran 4 tests, OK, as part of `commands.lint`. The margin is 3 B, so both fixes above need matching cuts.
2. pass (allow-coverage): `test_allow_coverage.py` ran 19 tests, OK. No test file is in the diff. I did not run the full suite (that run belongs to acceptance-test). No assertion was edited.
3. fail: finding 1. Finding 2 also touches this criterion: the pointer is right, but the sentence that carries it is false. The other cut passages check out against `drive-loop.sh`'s header (stop and cap, logging and board line, isolation, cap marker, retries, ERR_PROXY_TUNNEL, forced rerun, wait/drained, loop-start discovery and its flock, yield, drive request, driver exits and usage limit), `next.py`'s module docstring (blocked record, designQuestions chat, discover skip under `CODE_FACTORY_DRIVE_PASS=1`, merge candidates and order, `then:`), and `checkout.sh`'s header (sources, reconcile, clean's removal rules, kept reasons, stale-admin-dir line, Exit codes 0-5).
4. fail: finding 1, because Mode `run` step 1's "re-specced" lost its definition. Everything else Scope lists as staying is present: the pick-to-stage table, the terminal conditions, Handoffs, the retro handoff call, the `next.sh` call and `pick:` handling (`continue`, no override, the stale-milestone deletion, `pick: wait` as the Drained end, the log line), the Retro trigger call and its non-zero stop, No active milestone, the stage-0 milestone pick, Next milestone, the retro picks, the `run` fallback and its Needs you text, the scratch-name table, `remove` and exits 1/5, the `clean` call and the `cleanup:` rule, the legacy handoff, the `blocked` rules, and the `isolation: worktree` ban.
5. pass, with a gap in the report. I checked the report's list against the headers and found it holds. The report leaves out several cuts. I checked each myself and each is still stated elsewhere:
   - "A step whose `waiting` items are all still open changes nothing" lives in `next.py`'s `wait` and blocked rules.
   - "it prints `no` once `record` has moved `retro.sha` ..." lives in the `retro-gather.sh` due/trigger header.
   - "the retro and its proposals" is a wording trim.
   - The `/code-factory:manage <slug> milestone <id>` and Remote Control text is still in Handoffs, `:1381-1383`.
   - "Each agent removes its scratch after its report" is in each agent's own Setup.
   - "from the state files and the state branch's history, never from dates" and "(1 undecided, 2 usage)" are in the `retro-gather.sh trigger` usage header.
   - "or summary" in "never pick from a previous run log" is the one exception (Notes).
6. pass: no heading changed. The `manage.md` citations in `agents/`, `pipelines/`, `docs/`, `commands/upgrade.md`, and README (Mode `drive` Handoffs, Open-PR pass, terminal phase **design**, Mode `next`, Next milestone, Checkouts, Fresh-session loop) all name headings or phrases that still exist.
7. pass: `git diff --stat origin/main...HEAD` lists only `commands/manage.md`.
8. fail on "Rules agree across agents" (finding 1, and finding 2's sentences against `drive-loop.sh`). The other invariants hold (below).

## Invariants touched

- Rules agree across agents: does not hold at this tip. See findings 1 and 2.
- Merging stays gated: holds. No new `gh pr create`, `ready`, or `merge` call, and the Mode `merge` / Auto-merge text is unchanged.
- Plugin paths stay portable: holds. The only shown path added is `${CLAUDE_PLUGIN_ROOT}/scripts/run-pass.py`, and the bare `scripts/next.py` and `checkout.sh` mentions are header references, not paths a command runs.
- State upgrades: not touched (no REPO.md field or state format change).

## Chore check

No owner-visible behavior change and no test assertion change in the diff (prose only). That holds once findings 1 and 2 are fixed: as written, the re-specced gap could change which rows a fresh `run` re-gates.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Lint

I ran `commands.lint` through `run.sh` in the review scratch: `bash -n`, py_compile, shellcheck, allow-coverage (19 OK), load-budget (4 OK), and migration-check. No issues.

## Mutation record

`mutation-items.sh check <task checkout> origin/main ENG-249-implementer-5.md` exited 0 and printed nothing: the diff adds or changes no test item.

## UI inspection

Not run: `commands.preview` is empty, and the diff has no browser UI.

## Non-blocking notes

- `commands/manage.md:1122`: "never pick from a previous run log or summary" lost "or summary". In a single-session `drive`, earlier passes' summaries sit in context. "Start from the script" and the no-override rule still bound this, so it is low risk, but the words cost little.
- `commands/manage.md:1335`: the `discover` row says "`next.sh` skips it in a `drive-loop.sh` pass; its header says why". `next.sh`'s header only points on to `next.py`'s docstring, which is where the why is. "`next.py`'s docstring says why" would be one hop shorter.
- The commit subject is `docs:` on a Chore ticket. Similar prose-only engine changes on main use `chore:` (`c04359b`). Tech-lead writes the squash title, so this is not blocking.

## Coverage

- Reviewed: the whole diff of `commands/manage.md` (Checkouts, Mode `next` step 2, Mode `drive` above Open-PR pass, Fresh-session loop).
- Read against it: the headers of `scripts/drive-loop.sh`, `scripts/next.py` (module docstring, RULES, `awaits_gate`), `scripts/next.sh`, `scripts/checkout.sh` (usage and Exit codes), and `scripts/retro-gather.sh` (due/trigger); `pipelines/milestone.md:35-45`; `pipelines/debug.md`; `docs/guide.md:530-560`; and the citation grep over `agents/`, `pipelines/`, `references/`, `docs/`, `commands/`, and README.
- REPO.md Review checklist: Every diff and Engine prompts both applied. Scripts, Bot, and Hook are not touched. LESSONS.md: the script-contract entry matches `commands/**` but adds no script call, so it does not apply. No REVIEW.md exists.
- Not run: the acceptance suite (acceptance-test's job).

## Required fixes

- [ ] commands/manage.md:1252 - State the re-specced rule where Mode `run` step 1 acts on it, for example "on `draft` and re-specced `needs_spec` tasks (latest `ticket` report newer than its latest `spec-gate` report, Files)". Then make another cut inside the four owned sections so `commands/manage.md` stays at least 8,000 B under the base `2489f11` count of 178,617 B, and add that cut to the report's cut list with the header that holds it.
- [ ] commands/manage.md:1321 - Restore the pass-driver exception: "`drive-loop.sh` runs each pass that way except a pass-driver `run` pass (Fresh-session loop)." Keep `drive once` runs a single pass and returns, and the Fresh-session loop citation. Offset the bytes as in the first item.
- [ ] commands/manage.md:1492 - Restore the exception: "instead runs each pass as a new headless `drive once` session, except under the pass driver below." Keep the `--lean` / Lean clause. Offset the bytes as in the first item.

## Verdict

verdict: REQUEST_CHANGES
tip: a8f79f5ce12098a69907d62cc92887e575943b9d
text-only: no

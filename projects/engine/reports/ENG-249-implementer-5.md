# ENG-249 implementer report 5

- Ticket ENG-249, branch `eng-249-manage-drive-next-checkouts-pointers`, tip `a8f79f5ce12098a69907d62cc92887e575943b9d`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-249-manage-drive-next-checkouts-pointers`
- Base SHA `2489f11c4affa0638cdeeb1ba73ef4e9a16ab3a3` (origin/main). `commands/manage.md`: 178,617 B before, 170,614 B after (8,003 B smaller, criterion 1 needs at least 8,000).

## Files touched

- `commands/manage.md`: prose only; Fresh-session loop, Mode `next` step 2, Checkouts, Mode `drive` above Open-PR pass.

## Cuts and where each rule still lives

- Fresh-session loop: stop conditions, logging, env and plugin isolation, retries, ERR_PROXY_TUNNEL, usage-limit, loop-start discovery, lock, drive request, driver logging/exits: `scripts/drive-loop.sh` header (all present there). Kept: `--lean`, `questionBoard: true`, `driveOnAnswer`, the Pass driver manager facts (run pick, exit 10), `interactive` stages, no `model:`. Dropped "designer and planner bring their own models / owner decisions wait on the board" (restated from Risk and model choice and Question board) and the `/loop` remark.
- Mode `next` step 2: per-rule prose for milestone record, RCA, debug item, due discovery, standalone `run`, merge: `scripts/next.py` docstring (re-specced row, blocked record, designQuestions chat, merge candidates and `then:`). Kept: command call, `pick:` handling, wait handling, retro trigger, non-script rules, Otherwise fallback. Dropped a "reconcile" parenthetical in Otherwise (stated in Mode `run`).
- Checkouts: task/scratch/clean/remove behavior, clean's removal rules, kept reasons list, exit meanings 2-4: `scripts/checkout.sh` header; "tickets branches move by local fetch" stays in `references/common.md` Checkouts. Kept: scratch-name table, remove call and exit 1/5, clean call and `cleanup:` rule, legacy handoff, blocked rules, `isolation: worktree` ban.
- Mode `drive` above Open-PR pass: passDriver exception sentence (Fresh-session loop), discover-row detail (next.py header), merge-retry restatement and the Drained parenthetical. Table, terminal conditions, Handoffs, retro handoff call unchanged in substance.

## Tests

- `test_load_budget.py`: 4 tests OK. `test_allow_coverage.py`: 19 tests OK. No test or other file edited (`git diff --stat origin/main` shows only `commands/manage.md`).
- Full acceptance suite: I started it by mistake before remembering it is acceptance-test's run; result not relied on here.
- No test added: mutation-items.sh at `a8f79f5ce12098a69907d62cc92887e575943b9d e3b0c44298fc1c14` lists no items.

## Mutation checks

`at a8f79f5ce12098a69907d62cc92887e575943b9d e3b0c44298fc1c14`: no tests, rows, or assertions added or changed, so no table rows and no `mutate-` scratch was made.

## Doc claims

- "Its header is the contract for everything else it does." (Fresh-session loop): drive-loop.sh header covers stops, logging, isolation, retries, discovery, lock, drive request, pass driver.
- "`scripts/next.py`'s docstring is the contract for the picks the script decides (milestone record, RCA, `(debug)` item, due discovery, standalone `run`, `merge`)": next.py docstring and RULES.
- "The header of `checkout.sh` ... states every exit": checkout.sh Exit codes block.
- "`next.sh` skips it in a `drive-loop.sh` pass; its header says why": next.py docstring, env CODE_FACTORY_DRIVE_PASS=1 paragraph.

## Other

- Citations searched in `agents/`, `pipelines/`, `references/`, `docs/`, `commands/`, README: all `manage.md` references name headings that still exist; no heading changed.
- Codegen, build: not set. Lint: the allow-coverage and load-budget parts ran (above); not the full lint command.
- Invariants: no behavior change; plugin paths remain `${CLAUDE_PLUGIN_ROOT}` forms.
- Unverified assumptions added: none. Defects fixed: none. Out-of-scope findings: none.

## Verdict

verdict: needs_review
tip: a8f79f5ce12098a69907d62cc92887e575943b9d

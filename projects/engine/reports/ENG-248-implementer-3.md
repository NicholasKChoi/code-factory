# ENG-248 implementer report 3

- Ticket: ENG-248. Branch: `eng-248-manage-load-state-pointers`. Tip: `2795bebb59929b55df86aaa9d75a7a3b01351157`.
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-248-manage-load-state-pointers`.
- Base `main` = `2489f11` (the ticket names `c04359b`; both measured below).

## Files touched

- `commands/manage.md`: only file changed (168 insertions, 239 deletions). Prose only.

## Section bytes (heading to next heading, `/tmp/implementer-ENG-248/measure.py`)

| Section | c04359b | 2489f11 (branch base) | after |
|---|---|---|---|
| Load state | 5079 | 5177 | 4514 |
| New project | 693 | 693 | 655 |
| Manager lock | 2071 | 2164 | 1665 |
| Files | 7895 | 7895 | 5657 |
| Driver handoff | 6844 | 6844 | 5138 |
| Question board | 7183 | 7183 | 5087 |
| Total | 29765 | 29956 | 22716 |

Reduction: 7240 B against `2489f11`, 7049 B against `c04359b`. File: 178119 (c04359b), 178617 (2489f11), 171377 now.

## Tests

- `python3 -m unittest discover -s tests/acceptance -p test_load_budget.py`: 4 pass.
- `python3 -m unittest discover -s tests/acceptance -p test_allow_coverage.py`: 19 pass.
- The full `commands.lint` string ran through `run.sh` and its last stages passed; `commands.unit` (`bot/tests`): 160 run, OK, 63 skipped (discord.py absent locally).
- No test added or edited; no pre-existing test edited. `mutation-items.sh` at `2795bebb59929b55df86aaa9d75a7a3b01351157 e3b0c44298fc1c14` lists no item (no test changed), so there is no mutation table.
- Codegen and build: unset in REPO.md. No Bug-ticket steps (Chore).

## Cut passages and the header each points to

- Load state, Auto-upgrade step 2 (exit 0, 4, other meanings, the `stop` line, `current/target` line) -> `upgrade-plan.sh` header. Exit 4, other exit, and denied call now share one bullet (no migration; the fallback item names what stopped it). Step 1 lost its mode-name list (the mode's own name; `milestone <id>` with its id).
- Load state, Fallback "what stopped the auto-upgrade" bullet list -> one sentence listing the same five causes.
- Manager lock: lease and renewal wording, "Re-acquiring is fine", `drive-loop.sh` holds it for its loop, the design-lane parenthetical -> `lock.sh` header (acquire, `--wait`, lease, design lane); `pipelines/milestone.md` Design ahead also states the lane lock. Kept: the call, `ACQUIRED`/`HELD`/other-exit actions, `--force` only on the owner's word, `blocked: manager lock held`, `NOT HELD` handling, phase and release-last rules.
- Files: the `pass-context.sh` unit descriptions and "Never check between ..." paragraph -> `pass-context.sh` header (units and no-unit points). Kept: each call with its launch, the exit actions (0, 3 with `cap:` and **context cap**, 1/2/denied with one `issue:`). `agent-cap-guard.sh` paragraph -> its header (agents and why); kept "act as for exit 3". `run_in_background` denial sentence -> `scripts/agent-foreground-guard.sh` header. Verdict-block routing sentence -> `common.md` Reports. The `questionBoard` poll sentence moved to Question board (said once).
- Driver handoff: line grammar prose, exit meanings of `list`/`route`/`done`, the "checks behind it" sentence, the "list holds only unretired lines" sentence, the rationale text in the `done` timing -> `driver-handoff.py` docstring. Kept: call sequence, action per line and exit, routing by kind, `done` timing per kind, log line.
- Question board: Bot start rules (starts, restarts, skips, `--only`, `questionBot: manual`) -> `question-bot.sh` header; kept exit-0 success, exit 4 and 5 actions, other failure, Needs you setup. Cap mechanics (`queued`, promotion, handoff/repro always open) -> `board.py` docstring; kept **Cap** label, `$B free` sizing, `priority=` guidance. The poll-versus-board rationale sentence, the `repro` purpose sentence (the debugger agent states it), and some wording trimmed.
- New project: dropped "whether or not `$PROJECT_DIR` exists" (Load state states it).

## Doc claims

Pointer sentences added: "its header is the contract" (`question-bot.sh`), "`pass-context.sh`'s header is the contract", "`lock.sh`'s header is the contract for its output, `--wait`, and the lease", "`driver-handoff.py`'s docstring is the contract ...", "`board.py`'s docstring is the contract for the cap, `queued` items, and their promotion", "(`agent-cap-guard.sh`; its header lists them and why)", "`upgrade-plan.sh` ... Its header is the contract (what may run unattended, the repo guard, the exits)". Each header was read and states those contents (quoted above in the scripts' headers).

## Invariant check

- Rules agree across agents: `manage.md <section>` references checked (`pipelines/milestone.md` "Question board, Cap", "Manager lock", `pipelines/debug.md`, `docs/guide.md` "Driver handoff", `scripts/run-pass.py` "manage.md Files"); every heading and bold label (Bot, Cap, Filing, Closing board check, Auto-upgrade, Fallback, Context cap checkpoints) is kept.
- No owner answer is lost, Merging stays gated, Plugin paths stay portable: no behavior change; every `${CLAUDE_PLUGIN_ROOT}/scripts/` call these sections made is still present in the same shape (`test_allow_coverage.py` passes).

## Unverified assumptions added

none.

## Out-of-scope findings

none.

## Verdict
verdict: needs_review
tip: 2795bebb59929b55df86aaa9d75a7a3b01351157

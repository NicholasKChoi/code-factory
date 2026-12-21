# ENG-250 implementer report (9)

- Ticket: ENG-250 (first implementation, to the end state of Re-spec 3; spec-gate 8's notes applied: the sample stack is taken verbatim from `design/M6.md`, and the `checkout.sh task` fetch assumption is added to Unverified assumptions)
- Branch: `eng-250-batch-py-batch-gate-step-1`, base `origin/main` (3ddccee, ENG-246 and ENG-247 integrated there)
- Tip: `3c2564a0dbc1fe39b2fcfc5b463820e76d0bde43`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-250-batch-py-batch-gate-step-1`

## Files touched

- `scripts/batch.py`: new. Has `order` and `members`, the sync record, the own-commit check, and the membership walk. The usage header states the contract.
- `tests/acceptance/test_batch.py`: new. 13 `ScratchCase` tests with a test-local `gh` stub that answers per PR and records its arguments.
- `commands/manage.md`:
  - Batch gate step 1 is rewritten: `order`, then sync, then `members`, then a line-action table, then Risk.
  - Mode `run` step 5 now points at `batch.py members`.
  - Step 2's stop parenthesis now names `own-commits`.
  - Step 4's pre-call record pointer now names `references/common.md` Checkouts.
  - Recorded PR head's fill sentence is rewritten.
- `agents/tech-lead.md`: one sentence. Who batches a new task is now "Batch gate step 1", not "the manager".
- `docs/guide.md`: the BATCH row lists `batch.py`.
- `commands/upgrade.md`: a `batch.py` entry in "What each missing rule costs".
- Ticket (state dir): one assumption added to Unverified assumptions (below).

`commands/manage.md` is 165,915 B, down from 169,049 B at the base (-3,134 B). The ticket's "about 6 KB" is a target, not a criterion. Criterion 91 asks only for a file smaller than at the base, and it is.

## Tests

- `tests/acceptance/test_batch.py`, run alone: `python3 -m unittest discover -s tests/acceptance -p test_batch.py`, from the checkout under `timeout 300`. 13 tests, OK, at the final tip. `commands.acceptanceSetup` is empty, so no setup ran first. Nothing was skipped.
- Lint (`commands.lint`, the full chain including shellcheck, `test_allow_coverage.py`, `test_load_budget.py`, `migration-check.sh`): exit 0.
- Unit (`commands.unit`, `python3 -m unittest discover -s bot/tests`): 160 tests OK, 63 skipped. These are the discord.py skips that `REPO.md` Tooling gaps lists.
- `codegen` and `build` are empty in REPO.md, so they were not run.

Invariants the tests encode:
- Fill:
  - Only an absent head is filled, from `gh` state `OPEN`. A present head is kept and no gh call is made for it.
  - A dependency's PR is filled even when that dependency is not a candidate.
  - Every other checkpoint key is kept.
  - A merged PR or a failing gh writes a stderr line and still exits 0.
- Sync lines are bottom-up with ties by numeric id. Dep ids are taken only through candidates, transitively.
- A failed record write stops `order` before any gh call, and a later `members` exits 2.
- The hand-off check fails closed on each of these: an omitted id, an id in both flags, an unknown id, a synced id above a stopped one, a stale record, a missing record. A line skipped because its dependency stopped is accepted.
- Own-commit check:
  - A rewritten, dropped, or added own commit leaves the task with `own-commits`, and its dependents leave with `dep-stopped`.
  - A replay of the same patches passes.
  - A tip equal to the recorded head skips the task.
  - A record of case absent or no-origin gets no check.
- Membership rows: every `new`/`update`/`skip` path with each `leave` reason; one shared base-only line; the base taken from a member or from a base-only branch.
- The design sample stack, in both variants.
- `members` is deterministic and writes nothing.
- A cycle, a malformed graph, checkpoint, or REPO.md is exit 2 with nothing on stdout.
- gh is called only as `pr view <n> --repo <r> --json headRefOid,state`, and no task checkout ref moves.

Acceptance spec file added: `tests/acceptance/test_batch.py`.
- Single-file command: `timeout 300 python3 -m unittest discover -s tests/acceptance -p test_batch.py` (no setup, since `acceptanceSetup` is empty).
- Result: Ran 13 tests, OK.

No pre-existing test was edited.

## Doc claims

- `commands/manage.md` Batch gate step 1:
  - "`scripts/batch.py` decides this step, its header being the contract: the sync order, the recorded-head fill, the own-commit check, and each task's line." Backed by the `scripts/batch.py` module docstring (the order, members, and Rules sections).
  - "It takes each sync's pre-call record ... and fills absent recorded heads". Backed by `batch.py:write_record`/`Gate.pre_call` (called first in `order`) and `order` (gh fill, `state.update_checkpoint`).
  - "Take no pre-call record and run no own-commit check yourself: `members` runs the check." Backed by `batch.py:own_commits_pass`, called from `Walk.decide` for each `--synced` id.
  - "Skip a line whose dep ids name a task whose sync exited non-zero" and "a skipped line's id goes in neither". Backed by `batch.py:check_handoff`, which accepts an unnamed id only when a dep id is `--stopped`, and rejects a `--synced` one.
  - "Exit 2 from `order` or `members`, or a denied call, stops the whole gate". The script exits 2 on every `Fail` (`__main__`). The stop itself is the manager's action.
  - The line table rows match `Walk.run`/`Walk.decide` line forms. "`batch: none` ends the gate after the status changes": `Walk.run` prints `batch: none` when there are no members.
- Step 2: "a step 1 sync that exits non-zero, or a `leave <id> own-commits`, stops only its task and dependents". Backed by `Walk.decide`: the own-commits outcome is in `STOPS`, so dependents get `dep-stopped`.
- Step 4: "take a fresh pre-call record (`references/common.md` Checkouts)". That section defines the pre-call record.
- Mode `run` step 5: "`batch.py members` decides which join the batch and which are skipped (Batch gate step 1)." Backed by `Walk.decide`.
- Recorded PR head: "it is filled once from `gh pr view <n> --json headRefOid`: by `batch.py order` before step 1 decides (its header lists the PRs), and by babysit before its first CI wait." The first part is backed by `batch.py:order`/`gh_head` (`--json headRefOid,state`). The babysit part is Auto-merge Head pin's existing "babysit fills it per Recorded PR head when absent, before its first CI wait".
- `agents/tech-lead.md`: "Batch gate step 1 batches it only when its dependencies are in the batch or integrated". Backed by `Walk.decide`, the no-PR path (`new` only on integrated or member deps).
- `commands/upgrade.md`: "`batch.py`: the batch gate's `order` and `members` calls are denied, so the gate cannot decide membership and the pass stops that gate with an `issue:` line." Backed by manage.md step 1: "a denied call, stops the whole gate: one `issue:` line".
- `docs/guide.md` BATCH row: adds `batch.py`, which manage.md step 1 calls.
- `scripts/batch.py` header: each rule was reread against the code. Notes on the narrower points:
  - "compared to a tip as exact text" (`Walk.unchanged`, `decide`).
  - "A dependency with no graph row has status `missing`" (`Walk.status`).
  - "git is run only as rev-parse, log, and patch-id" (`git`/`own_commits`/`pre_call` are the only subprocess git calls).

## Pinned outputs

The design sample (`design/M6.md` Layouts) is pinned verbatim in `test_design_sample_stack`. Its inputs are ENG-301 (pr 401, head = tip) < ENG-302 (pr 402, head differs) < ENG-303 (no PR). With ENG-301 `tested`, the line `skip ENG-301 #401` comes first.

## Mutation checks

`at 3c2564a0dbc1fe39b2fcfc5b463820e76d0bde43 4bf0c037c97a55c0`

The checks ran in the `mutate-ENG-250` scratch: `checkout.sh scratch ... mutate-ENG-250 eng-250-batch-py-batch-gate-step-1 eng-250-batch-py-batch-gate-step-1`, at the task tip `3c2564a`.
- Before and after, `tree-record.sh` printed an empty status listing and `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`. The two match.
- Nothing needed copying, since the task tree was clean.
- No provisioning ran: stdlib only, no codegen, no `acceptanceSetup`.
- Each break replaced one text in `scripts/batch.py`, ran the named test with `python3 -m unittest test_batch.<Class>.<test>` in the scratch's `tests/acceptance`, then ran `git checkout -- scripts/batch.py` and `git diff --exit-code`.
- Break lines below refer to `scripts/batch.py` at the tip.

| item | break | failing line |
|------|-------|--------------|
| tests/acceptance/test_batch.py:56 | batch.py:330 `order` raises `Fail` in place of `write_record` (exit 2) | tests/acceptance/test_batch.py:56 |
| tests/acceptance/test_batch.py:64 | batch.py:472 `Walk.run` raises `Fail` first (exit 2) | tests/acceptance/test_batch.py:64 |
| tests/acceptance/test_batch.py:114 | batch.py:334 fill every open PR (`if gate.open_pr(i):`), overwriting a present head | tests/acceptance/test_batch.py:130 |
| claim tests/acceptance/test_batch.py:114 | "only absent": batch.py:334 condition drops the `headSha` absence test | tests/acceptance/test_batch.py:130 |
| claim tests/acceptance/test_batch.py:114 | "open": batch.py:322 `if False:` so a MERGED head is written | tests/acceptance/test_batch.py:130 |
| claim tests/acceptance/test_batch.py:114 | "of candidates": batch.py:332 loop skips candidates | tests/acceptance/test_batch.py:130 |
| claim tests/acceptance/test_batch.py:114 | "and their dependencies": batch.py:332 loop keeps only candidates | tests/acceptance/test_batch.py:130 |
| tests/acceptance/test_batch.py:129 | batch.py:315 a non-zero gh exit raises `Fail` (exit 2) | tests/acceptance/test_batch.py:129 |
| tests/acceptance/test_batch.py:130 | batch.py:351 `lines = []` (no `filled` lines) | tests/acceptance/test_batch.py:130 |
| tests/acceptance/test_batch.py:135 | batch.py:342 `fill` clears the checkpoint first (other keys dropped) | tests/acceptance/test_batch.py:135 |
| tests/acceptance/test_batch.py:138 | batch.py:334 gh is also asked for a present head (alternative: read present heads from gh) | tests/acceptance/test_batch.py:138 |
| tests/acceptance/test_batch.py:139 | batch.py:323 not-OPEN message omits `#<pr>` | tests/acceptance/test_batch.py:139 |
| tests/acceptance/test_batch.py:140 | batch.py:315 gh-exit message omits `#<pr>` | tests/acceptance/test_batch.py:140 |
| tests/acceptance/test_batch.py:142 | batch.py:352 sync lines sorted by id (alternative: id order, not bottom-up) | tests/acceptance/test_batch.py:149 |
| claim tests/acceptance/test_batch.py:142 | "bottom-up": batch.py:352 `sorted(gate.sync, key=natural)` | tests/acceptance/test_batch.py:149 |
| claim tests/acceptance/test_batch.py:142 | "with dep ids": batch.py:182 `self.chain[c] = []` | tests/acceptance/test_batch.py:149 |
| claim tests/acceptance/test_batch.py:142 | "through candidates": batch.py:181 direct candidate deps only (`found \|= {d}`) | tests/acceptance/test_batch.py:149 |
| claim tests/acceptance/test_batch.py:142 | "only" (alternative: through any row): batch.py:182 chain = every candidate reachable through any row | tests/acceptance/test_batch.py:149 |
| tests/acceptance/test_batch.py:149 | batch.py:248 ties broken by plain string order (alternative to numeric id ties) | tests/acceptance/test_batch.py:149 |
| tests/acceptance/test_batch.py:151 | batch.py:334 gh asked for present heads (stdout unchanged) | tests/acceptance/test_batch.py:151 |
| tests/acceptance/test_batch.py:153 | batch.py:353 `return lines` (no `none`) | tests/acceptance/test_batch.py:155 |
| claim tests/acceptance/test_batch.py:153 | "prints none": batch.py:353 `return lines` | tests/acceptance/test_batch.py:155 |
| tests/acceptance/test_batch.py:155 | batch.py:353 `return lines` | tests/acceptance/test_batch.py:155 |
| tests/acceptance/test_batch.py:156 | batch.py:183 `self.sync = []` | tests/acceptance/test_batch.py:156 |
| tests/acceptance/test_batch.py:158 | batch.py:296 a failed record write returns silently | tests/acceptance/test_batch.py:164 |
| claim tests/acceptance/test_batch.py:158 | "stops": batch.py:296 failure ignored | tests/acceptance/test_batch.py:164 |
| claim tests/acceptance/test_batch.py:158 | "before gh" (alternative: write the record after the fill): batch.py:330 gh calls run before `write_record` | tests/acceptance/test_batch.py:166 |
| tests/acceptance/test_batch.py:164 | batch.py:296 failure ignored | tests/acceptance/test_batch.py:164 |
| tests/acceptance/test_batch.py:165 | batch.py:297 message without the record path | tests/acceptance/test_batch.py:165 |
| tests/acceptance/test_batch.py:166 | batch.py:330 gh calls before `write_record` | tests/acceptance/test_batch.py:166 |
| tests/acceptance/test_batch.py:168 | batch.py:360 a missing record reads as every sync id `absent` | tests/acceptance/test_batch.py:168 |
| tests/acceptance/test_batch.py:169 | batch.py:361 message without the path | tests/acceptance/test_batch.py:169 |
| tests/acceptance/test_batch.py:171 | batch.py:310 gh `--json headRefOid,state,body` | tests/acceptance/test_batch.py:180 |
| claim tests/acceptance/test_batch.py:171 | "gh is only asked for heads": batch.py:310 extra json field | tests/acceptance/test_batch.py:180 |
| claim tests/acceptance/test_batch.py:171 | "no ref moves": batch.py:287 `pre_call` runs `update-ref refs/remotes/origin/<b> refs/heads/<b>` | tests/acceptance/test_batch.py:183 |
| tests/acceptance/test_batch.py:177 | batch.py:463 base-only line not appended | tests/acceptance/test_batch.py:177 |
| tests/acceptance/test_batch.py:180 | batch.py:310 extra json field | tests/acceptance/test_batch.py:180 |
| tests/acceptance/test_batch.py:183 | batch.py:287 `update-ref` of origin in `pre_call` | tests/acceptance/test_batch.py:183 |
| tests/acceptance/test_batch.py:187 | batch.py:413 base-only only for a skipped candidate | tests/acceptance/test_batch.py:201 |
| claim tests/acceptance/test_batch.py:187 | "design sample stack": batch.py:413 base-only requires `outcome == "skip"` | tests/acceptance/test_batch.py:201 |
| tests/acceptance/test_batch.py:189 | subTest bottom='in_review': batch.py:413 base-only requires a skipped candidate; subTest bottom='tested': batch.py:475 `skip` lines not printed | tests/acceptance/test_batch.py:201 |
| claim tests/acceptance/test_batch.py:189 | bottom='tested' (alternative: base-only judged on the graph status, not the in-memory skip): batch.py:413 `self.gate.rows[d]["status"]` | tests/acceptance/test_batch.py:201 |
| tests/acceptance/test_batch.py:201 | batch.py:475 `skip` lines not printed (fails bottom='tested') | tests/acceptance/test_batch.py:201 |
| tests/acceptance/test_batch.py:207 | batch.py:461 base-only printed once per update | tests/acceptance/test_batch.py:256 |
| claim tests/acceptance/test_batch.py:207 | "decision table": batch.py:461 drop `d not in self.based` | tests/acceptance/test_batch.py:256 |
| tests/acceptance/test_batch.py:251 | batch.py:461 drop `d not in self.based` (fails "one base-only line for two updates" only) | tests/acceptance/test_batch.py:256 |
| claim tests/acceptance/test_batch.py:209 | "new on integrated": batch.py:426 `if not ok(d):` (integrated not accepted; also fails "skip on integrated") | tests/acceptance/test_batch.py:256 |
| claim tests/acceptance/test_batch.py:211 | "new dep-open": batch.py:418 `if st not in WAITING or not moved_first:` (new on WAITING gives dep-status) | tests/acceptance/test_batch.py:256 |
| claim tests/acceptance/test_batch.py:213 | "new dep-status": batch.py:419 `dep-status <id>` without the status | tests/acceptance/test_batch.py:256 |
| claim tests/acceptance/test_batch.py:215 | "new above skipped is dep-open": batch.py:404 `if False:` (a skip does not count as in_review) | tests/acceptance/test_batch.py:256 |
| claim tests/acceptance/test_batch.py:217 | "update other head" (alternative: update only with no head): batch.py:455 `if g.head(c) is None:` | tests/acceptance/test_batch.py:256 |
| claim tests/acceptance/test_batch.py:218 | "update no head": batch.py:455 `if g.head(c) is not None and g.tip(c) != g.head(c):` | tests/acceptance/test_batch.py:256 |
| claim tests/acceptance/test_batch.py:219 | "update dep-moved": batch.py:420 `if False:` (moved gives dep-open) | tests/acceptance/test_batch.py:256 |
| claim tests/acceptance/test_batch.py:221 | "update dep-moved no head": batch.py:410 `head is None or tip == head` | tests/acceptance/test_batch.py:256 |
| claim tests/acceptance/test_batch.py:224 | "update dep-open above member": batch.py:414 own-deps-member clause dropped | tests/acceptance/test_batch.py:256 |
| claim tests/acceptance/test_batch.py:227 | "update dep-status": batch.py:418 `if st not in WAITING and not moved_first:` (gives dep-moved) | tests/acceptance/test_batch.py:256 |
| claim tests/acceptance/test_batch.py:229 | "update base is the member below": batch.py:464 base ignores members | tests/acceptance/test_batch.py:256 |
| claim tests/acceptance/test_batch.py:231 | "update base is the base-only branch": batch.py:464 base ignores base-only deps | tests/acceptance/test_batch.py:256 |
| claim tests/acceptance/test_batch.py:234 | "one base-only line for two updates": batch.py:461 drop `d not in self.based` | tests/acceptance/test_batch.py:256 |
| claim tests/acceptance/test_batch.py:238 | "skip on integrated": batch.py:426 `if not ok(d):` | tests/acceptance/test_batch.py:256 |
| claim tests/acceptance/test_batch.py:240 | "skip on an unbatched candidate" (alternative: candidate must be a member or skipped): batch.py:466 | tests/acceptance/test_batch.py:256 |
| claim tests/acceptance/test_batch.py:243 | "skip on unchanged open PR": batch.py:466 lambda `d in g.candidates` only | tests/acceptance/test_batch.py:256 |
| claim tests/acceptance/test_batch.py:245 | "skip dep-moved" (alternative: any open dep accepted): batch.py:466 drops `self.unchanged(d)` | tests/acceptance/test_batch.py:256 |
| claim tests/acceptance/test_batch.py:247 | "skip dep-status": batch.py:466 accepts any non-WAITING dep | tests/acceptance/test_batch.py:256 |
| tests/acceptance/test_batch.py:256 | batch.py:461 drop `d not in self.based` | tests/acceptance/test_batch.py:256 |
| tests/acceptance/test_batch.py:258 | batch.py:438 `if False:` (`--stopped` ignored) | tests/acceptance/test_batch.py:262 |
| claim tests/acceptance/test_batch.py:258 | "stopped task ... leave": batch.py:438 `--stopped` ignored | tests/acceptance/test_batch.py:262 |
| claim tests/acceptance/test_batch.py:258 | "its dependents leave": batch.py:440 `if False:` (no dep-stopped) | tests/acceptance/test_batch.py:262 |
| tests/acceptance/test_batch.py:262 | batch.py:440 `if False:` | tests/acceptance/test_batch.py:262 |
| tests/acceptance/test_batch.py:266 | batch.py:442 missing tip ignored for a PR-less candidate | tests/acceptance/test_batch.py:272 |
| claim tests/acceptance/test_batch.py:266 | "missing checkout is stopped": batch.py:442 `and g.open_pr(c)` | tests/acceptance/test_batch.py:272 |
| tests/acceptance/test_batch.py:271 | batch.py:443 missing tip raises `Fail` (exit 2) | tests/acceptance/test_batch.py:271 |
| tests/acceptance/test_batch.py:272 | batch.py:442 `and g.open_pr(c)` | tests/acceptance/test_batch.py:272 |
| tests/acceptance/test_batch.py:275 | batch.py:443 warn line removed | tests/acceptance/test_batch.py:275 |
| tests/acceptance/test_batch.py:277 | batch.py:382 `if False:` (omitted id accepted) | tests/acceptance/test_batch.py:294 |
| claim tests/acceptance/test_batch.py:277 | "hand off check": batch.py:382 omitted id accepted | tests/acceptance/test_batch.py:294 |
| tests/acceptance/test_batch.py:292 | per subTest: "a sync id omitted" batch.py:382 `if False:`; "an id in both flags" batch.py:373 `if False:`; "not a sync id" batch.py:376 `if False:`; "synced above a stopped id" batch.py:380 `if False:`; each fails only its own subTest | tests/acceptance/test_batch.py:294 |
| tests/acceptance/test_batch.py:294 | batch.py:382 `if False:` | tests/acceptance/test_batch.py:294 |
| tests/acceptance/test_batch.py:295 | batch.py:383 message without the id | tests/acceptance/test_batch.py:295 |
| tests/acceptance/test_batch.py:296 | batch.py:438 an unnamed sync id is treated as stopped (alternative: no dep-stopped for a skipped line) | tests/acceptance/test_batch.py:296 |
| tests/acceptance/test_batch.py:306 | batch.py:366 record checked only for ids it holds (a dropped id passes) | tests/acceptance/test_batch.py:306 |
| tests/acceptance/test_batch.py:307 | batch.py:367 message without the path | tests/acceptance/test_batch.py:307 |
| tests/acceptance/test_batch.py:310 | batch.py:360 missing record reads as every sync id `absent` | tests/acceptance/test_batch.py:310 |
| tests/acceptance/test_batch.py:311 | batch.py:361 message holds only `e.strerror` | tests/acceptance/test_batch.py:311 |
| tests/acceptance/test_batch.py:328 | batch.py:446 a failed check raises `Fail` (exit 2) | tests/acceptance/test_batch.py:328 |
| tests/acceptance/test_batch.py:343 | batch.py:393 lists compared by length | tests/acceptance/test_batch.py:361 |
| claim tests/acceptance/test_batch.py:343 | "own commit check": batch.py:393 `len(now) == len(rec)` | tests/acceptance/test_batch.py:361 |
| tests/acceptance/test_batch.py:358 | per subTest: "rewritten" batch.py:393 length compare; "dropped" batch.py:393 `set(now) <= set(rec)`; "added" batch.py:393 `set(rec) <= set(now)`; "same patches replayed" (alternative: any tip move fails) batch.py:393 `return False`; "rewritten onto the recorded head" batch.py:389 head not exempt; "no origin ref at order" batch.py:389 no-origin not exempt; "no checkout at order" batch.py:389 absent not exempt; each fails only its own subTest | tests/acceptance/test_batch.py:361 |
| tests/acceptance/test_batch.py:361 | batch.py:393 length compare (fails "rewritten") | tests/acceptance/test_batch.py:361 |
| tests/acceptance/test_batch.py:363 | batch.py:446 message without the branch | tests/acceptance/test_batch.py:363 |
| tests/acceptance/test_batch.py:365 | batch.py:469 `members` pops a skipped PR's head from checkpoint.json | tests/acceptance/test_batch.py:383 |
| claim tests/acceptance/test_batch.py:365 | "repeat call is stable": batch.py:469 head popped on skip | tests/acceptance/test_batch.py:383 |
| claim tests/acceptance/test_batch.py:365 | "writes nothing": batch.py:509 `members` rewrites the sync record | tests/acceptance/test_batch.py:384 |
| tests/acceptance/test_batch.py:382 | batch.py:419 `dep-status <id>` without the status | tests/acceptance/test_batch.py:382 |
| tests/acceptance/test_batch.py:383 | batch.py:469 head popped on skip | tests/acceptance/test_batch.py:383 |
| tests/acceptance/test_batch.py:384 | batch.py:509 record rewritten | tests/acceptance/test_batch.py:384 |
| tests/acceptance/test_batch.py:386 | batch.py:190 TableError read as an empty graph | tests/acceptance/test_batch.py:410 |
| claim tests/acceptance/test_batch.py:386 | "unreadable state ... exit 2": batch.py:190 empty graph | tests/acceptance/test_batch.py:410 |
| claim tests/acceptance/test_batch.py:386 | "cycles ... exit 2": batch.py:223 cycle check returns | tests/acceptance/test_batch.py:410 |
| tests/acceptance/test_batch.py:400 | per subTest: "cycle" batch.py:223 `return`; "graph" batch.py:190 empty graph; "checkpoint" batch.py:204 `{"openPRs": {}}`; "REPO.md" batch.py:161 defaults `main`/`worktrees`; each fails only its own subTest | tests/acceptance/test_batch.py:410 |
| tests/acceptance/test_batch.py:410 | batch.py:190 empty graph (fails "graph") | tests/acceptance/test_batch.py:410 |
| tests/acceptance/test_batch.py:411 | batch.py:190 `Fail("malformed graph")` | tests/acceptance/test_batch.py:411 |
| tests/acceptance/test_batch.py:413 | batch.py:223 cycle message names only the re-entered id | tests/acceptance/test_batch.py:413 |

Notes:
- The "cycle" break makes `_bottom_up` raise `ValueError`, so exit 1, not 2. It fails on 410's own `(returncode, stdout)` check.
- The `h-stale` break at 306 makes `members` crash with a `KeyError` (exit 1). It fails on 306's own check.

## Codegen, build, lint

- codegen: not set. build: not set.
- lint: exit 0, shellcheck included.
- The `test_allow_coverage.py` and `test_load_budget.py` runs both passed, separately and inside lint.
- Nothing could not be reproduced.

## Invariant check

- **Plugin paths stay portable:** upheld. Each new manage.md call is `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/batch.py" ...`, and `test_allow_coverage.py` passes.
- **Rules agree across agents:** upheld.
  - Step 1, steps 2 and 4, Recorded PR head, Mode `run` step 5, `agents/tech-lead.md`, `docs/guide.md`, and `commands/upgrade.md` now state the same split: `batch.py` decides, and the manager acts.
  - The step 4 re-check's own-commit check is still the manager's, and its pointer names common.md Checkouts.
  - `agents/tech-lead.md`'s description and its line-120 sentence still hold: the manager syncs in step 1 and acts on `own-commits` as a human-stop.
- **Merging stays gated:** upheld. `scripts/batch.py` calls `gh` only as `pr view` (pinned by the test at 180), and git only as rev-parse, log, and patch-id. There is no push, PR create, ready, or merge.
- **State upgrades are never skipped:** not touched. The sync record is a transient file under the gitignored worktreeRoot, so there is no migration (ticket Out of scope).
- LESSONS:
  - Fail closed: a failed git command in the record or the check fails the check.
  - Script contract stated: the header lists every line form and exit, and the caller's action on each.
  - No version-dependent git: tests check that `refs/remotes/origin/<branch>` exists after the push, and assert refs through `for-each-ref` on the checkouts they built.

## Unverified assumptions added to the ticket

- "`checkout.sh task` leaves the checkout's `origin/<branch>` at the fetched origin tip and the branch synced onto it before `members` reads them (tests stand in for the sync by moving the checkout's refs between the `order` and `members` calls)". In the tests, `rebase`/`commit --amend`/`reset`/`update-ref` in the test checkout stand in for that sync.

## Defects fixed in code this ticket adds or changes

- none found beyond the test fix committed as 3c2564a. The "an id in both flags" case could not fail on its own check, since another conflict in the same flags also named ENG-1. The case now marks ENG-2 `--stopped`.

## Choices the ticket left open (for review)

- A dependency id with no graph row is `dep-status <id> missing`.
- A `headSha` that is present but not hex is kept, never overwritten. `members` treats it as no head.
- Tips are compared to the recorded head as exact text.
- The record check also compares each id's branch.
- A PR-less candidate with no task checkout leaves `stopped`, the same rule as for one with a PR.
- `<group>`, flag ids, and `<host/owner/repo>` are validated by pattern. A `pr` cell must be a positive integer, and a branch must be safe, on each row the script reads.

## Out-of-scope findings

- none.

## Verdict

verdict: needs_review
tip: 3c2564a0dbc1fe39b2fcfc5b463820e76d0bde43

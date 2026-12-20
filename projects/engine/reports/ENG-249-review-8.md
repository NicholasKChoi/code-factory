# ENG-249 review 8

- Branch `eng-249-manage-drive-next-checkouts-pointers`, tip `67e8e892c8ac060564e7fb2446e320dfc2ac9b9b`. Base `origin/main` `2489f11c4affa0638cdeeb1ba73ef4e9a16ab3a3`. This is a full review (Rework 1, reworkCount 1). Type Chore.
- The branch is not stacked. `eng-246-state-py-shared-state-reader` is not an ancestor of the tip, and the merge base with `origin/main` is `2489f11`. I diffed against `origin/main`.
- Diff: `commands/manage.md` only, 55 insertions and 141 deletions. It was 178,617 B at the base and is 170,584 B at the tip: 8,033 B smaller, a 33 B margin over the 8,000 B criterion.

## Blocking findings

1. `commands/manage.md:1381-1384` (Handoffs, terminal phase **design** item; cut in rework commit `67e8e892`) - contract - The rework offset its added bytes partly by cutting two clauses from the Handoffs definition of the design handoff item:
   - "(reachable from a phone through Remote Control, docs/guide.md)" after "an interactive session in the code repo as where to run it";
   - ", whose polls are answered in that session," after "the milestone's design conversation".

   These clauses define what the board item tells the owner. The first commit had already cut the Mode drive copy ("from a phone through Remote Control if the owner wants", base `:1363-1364`). Review 6 accepted that cut only because Handoffs still held the text. After this rework, no prompt the manager reads mentions Remote Control. `docs/guide.md:619` mentions it, but the manager does not read that file when it writes the item.

   Trace: this project has `designQuestions: chat`. A drive pass reaches terminal phase **design**, and the manager files the design handoff per Handoffs.
   - At the base, the item tells the owner they can run the command from a phone through Remote Control, and that the design polls are answered in that session.
   - At the tip, the item says neither. The owner, who reads the board on a phone, loses both facts.

   That is a change the owner sees, so the ticket is not a Chore as written. The ticket's Scope also says the Handoffs paragraphs' behavior stays as it is (Scope item 1 and line 30), and criterion 4 lists Handoffs as staying.

   Direction: restore the base wording of that sentence. It must again read "an interactive session in the code repo as where to run it (reachable from a phone through Remote Control, docs/guide.md), and the milestone's design conversation, whose polls are answered in that session, as what waits on it". That adds about 107 B against a 33 B margin. Win back at least 74 B with another cut inside the four owned sections, of a passage a script header (`drive-loop.sh`, `next.py`, `checkout.sh`, `run-pass.py`) already holds. Do not take the bytes from Handoffs, the pick-to-stage table, the terminal conditions, or another rule Scope says stays. Add the new cut to the report's cut list with the header that holds it. This is not marked (text) because the byte offset needs a second, unspecified cut.

## Acceptance criteria

1. pass: 8,033 B smaller than at `2489f11` (178,617 to 170,584; the implementer report records the SHA and both counts). `test_load_budget.py` ran 4 tests, OK. Fixing finding 1 needs an offsetting cut to keep this criterion.
2. pass (allow-coverage): `test_allow_coverage.py` ran 19 tests, OK. `git diff --stat origin/main...HEAD` lists no test file, so no assertion was edited. I did not run the full suite; that run belongs to acceptance-test, and the Chore check below stands in for it.
3. pass:
   - Fresh-session loop now points to the `drive-loop.sh` header ("Its header is the contract for everything else it does"). The header holds the cut stop and cap rules, logging and the `board:` line, isolation, the context cap env, the cap marker, retries, ERR_PROXY_TUNNEL, the forced rerun, `wait` and `drained`, loop-start discovery and its flock, yield, the drive request, and the driver's exits and usage limit.
   - The list of what counts as a change sits in the `fingerprint()` comment, not the header. The ticket explicitly hands the stop conditions to the pointer, and the manager does not act on that list (note below).
   - Mode `next` points to `next.py`'s docstring for the merge rule and `then:`, the blocked record, and the discover skip.
   - Checkouts points to `checkout.sh`'s header for sources, reconcile, clean's rules, kept reasons, the stale-admin-dir line, and exits.
   - The Pass driver paragraph points to `run-pass.py`'s docstring for the fast path, including the one-row Batch gate at `run-pass.py:47`.
   - Rework fix 1 restates the re-specced rule where Mode `run` step 1 acts on it (`:1252`). It matches `next.py` and the Files counter rule (`:207`).
4. fail (finding 1): the Handoffs design item lost two of the facts it gives the owner. Everything else Scope lists as staying is present:
   - in Mode `drive`: the pick-to-stage table, the terminal conditions, the retro handoff call;
   - in Mode `next`: the `next.sh` call and `pick:` handling (`continue`, no override, the stale-milestone deletion, `pick: wait` as the Drained end, the log line), the Retro trigger call with its non-zero stop, No active milestone, the stage-0 milestone pick, Next milestone, the retro picks, and the `run` fallback with its Needs you text;
   - in Checkouts: the scratch-name table, `remove` with exits 1 and 5, the `clean` call and the `cleanup:` rule, the legacy handoff, the `blocked` rules, and the `isolation: worktree` ban.
5. pass for the cuts the report lists, checked against the headers and against `agents/`, `pipelines/`, `references/`, and `docs/`. The unlisted cuts review 6 named are still held elsewhere. The rework's Pass driver cut is held by `run-pass.py`'s docstring and the Driver handoff section (`:279-287`). The rework's two Handoffs cuts are covered by finding 1. The report says `docs/guide.md` holds them, but that is not a file the manager reads when it files the item.
6. pass: the list of `#` headings is identical at the base and the tip. The `manage.md` citations in `docs/guide.md:536`, `commands/manage.md:281`, and `:1311` (Fresh-session loop) name headings that still exist. Each now reaches its fact through the header pointer.
7. pass: `git diff --stat origin/main...HEAD -- scripts agents pipelines references bot tests` is empty.
8. fail on "Rules agree across agents" for finding 1: the design handoff's content is no longer defined anywhere the manager reads. The other invariants hold (below).

## Invariants touched

- Rules agree across agents: does not hold at this tip because of finding 1. Rework fixes 1 to 3 now agree with `next.py` (re-specced row) and with `drive-loop.sh` (pass-driver exception).
- Merging stays gated: holds. The diff adds no `gh pr create`, `ready`, or `merge` call, and Mode `merge` and Auto-merge are unchanged.
- Plugin paths stay portable: holds. The only shown path is `${CLAUDE_PLUGIN_ROOT}/scripts/run-pass.py`. Bare script names appear only in header references.
- State upgrades: not touched.

## Chore check

There is no test assertion change and no script change. One change is visible to the owner: the design handoff board item's content (finding 1). Restoring the two clauses keeps the ticket a Chore.

## Rework fixes (Rework 1)

- `:1252`: landed as directed.
- `:1321`: landed verbatim ("`drive-loop.sh` runs each pass that way except a pass-driver `run` pass (Fresh-session loop).").
- `:1491-1492`: landed verbatim ("instead runs each pass as a new headless `drive once` session, except under the pass driver below."). The `--lean` / Lean clause is kept.

## Bot reconciliation

REPO.md has no `reviewBot` block, so I skipped this section.

## Lint

I ran `commands.lint` through `run.sh` in the review scratch. It covers `bash -n`, py_compile, shellcheck, allow-coverage (19 OK), load-budget (4 OK), and migration-check. The chain exited 0 with no issues.

## Mutation record

`mutation-items.sh check <task checkout> origin/main ENG-249-implementer-5.md ENG-249-implementer-7.md` exited 0 and printed nothing. The diff adds or changes no test item.

## UI inspection

Not run: `commands.preview` is empty, and the diff changes no browser UI.

## Non-blocking notes

- `commands/manage.md:1490-1491`: the list of what counts as a pass that changed something (graph, board, BACKLOG.md, discovery.json, tickets, RCAs, stale-body files, `checkpoint.json` `milestone`) is now stated only in the comment above `fingerprint()` in `scripts/drive-loop.sh:222`, not in the header the pointer names. The manager does not act on it, so this does not block. A header line would make the pointer complete.
- `commands/manage.md` Fresh-session loop: "`/loop` reuses one session, so it does not help either" is cut, and no other file states it. It is advice rather than a rule the manager acts on, and the implementer listed it as dropped.
- `commands/manage.md:1122`: "never pick from a previous run log" lost "or summary" (carried over from review 6).
- `commands/manage.md:1335`: in "`next.sh` skips it in a `drive-loop.sh` pass; its header says why", the why is in `next.py`'s docstring, one hop past `next.sh`'s header (carried over from review 6).
- The commit subjects are `docs:` on a Chore ticket. Tech-lead writes the squash title, so this does not block.

## Coverage

- Reviewed the whole `commands/manage.md` diff: Checkouts, Mode `next` step 2, Mode `run` step 1, Mode `drive` above Open-PR pass including Handoffs, and Fresh-session loop.
- Read it against:
  - the headers of `scripts/drive-loop.sh` (and its `fingerprint()`), `scripts/next.py`, `scripts/checkout.sh`, and `scripts/run-pass.py`;
  - `docs/guide.md:530-560` and `:619`;
  - commit `29b5cb05`, which added the Remote Control text;
  - the citation grep over `commands/`, `agents/`, `pipelines/`, `references/`, `docs/`, and README.
- REPO.md Review checklist: I applied Every diff and Engine prompts. Scripts, Bot, and Hook are not touched. No LESSONS.md entry applies, since the diff adds no script call. No REVIEW.md exists.
- Not run: the acceptance suite (acceptance-test's job).

## Required fixes

- [ ] commands/manage.md:1381 - Restore the design handoff sentence to the base wording: "an interactive session in the code repo as where to run it (reachable from a phone through Remote Control, docs/guide.md), and the milestone's design conversation, whose polls are answered in that session, as what waits on it". Then make another cut of at least 74 B inside the four owned sections, outside Handoffs and every rule Scope keeps, of a passage a script header already holds. That keeps `commands/manage.md` at least 8,000 B under the base `2489f11` count of 178,617 B (at most 170,617 B). Add that cut to the report's cut list with the header that holds it.

## Verdict

verdict: REQUEST_CHANGES
tip: 67e8e892c8ac060564e7fb2446e320dfc2ac9b9b
text-only: no

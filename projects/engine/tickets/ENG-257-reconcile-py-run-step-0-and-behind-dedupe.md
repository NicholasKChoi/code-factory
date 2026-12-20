# ENG-257: reconcile.py does run step 0 bookkeeping and the behind: dedupe

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M6
- **Priority**: high
- **Risk**: high
- **Invariants**: No owner answer is lost (this ticket edits nothing under the bot directory; the manager prose it rewrites only mentions the bot restart handoff); Merging stays gated (`scripts/reconcile.py` is under `scripts/**` and `commands/manage.md` is edited; the script only reads PR state with `gh pr list` and writes graph rows and `checkpoint.json`; it opens, un-drafts, and merges nothing); Rules agree across agents (`commands/manage.md` `run`, Mode merge, Open-PR pass, and Rebases state the reconcile rules that `agents/rebase.md` and `docs/guide.md` repeat in part); Plugin paths stay portable (every new `manage.md` call uses `${CLAUDE_PLUGIN_ROOT}`)
- **Unverified assumptions**: `gh pr list --json number,state,isDraft,mergedAt,headRefName,baseRefName,mergeStateStatus` reports `state` as `OPEN`, `MERGED`, or `CLOSED`, `mergeStateStatus` as `DIRTY`, `BEHIND`, `UNKNOWN`, or another value, and returns at most `--limit` PRs (30 by default, so the call must set a limit that covers every tracked PR); `gh pr list --state all` returns merged PRs of the repo; `--json reviewDecision` and `--json labels` exist for a non-`undraft` `humanReviewSignal`; `git fetch --no-auto-maintenance -q origin <baseBranch>` moves `origin/<baseBranch>` in the code repo `code-repo.sh` prints. Tests replace `gh` with a stub and use a bare local origin for git, so none of this is exercised against GitHub
- **LOC estimate**: 380 (new `scripts/reconcile.py`: argument and state reading ~60, batched read and per-PR decisions ~170, graph and checkpoint writes with the write-last order ~80, `behind` subcommand and dedupe ~70; `commands/manage.md` edits are prose; business logic only, tests excluded)
- **Depends on**: ENG-246, ENG-251
- **On merge**: none
- **Source**: `design/M6.md` `scripts/reconcile.py` and Behavior rules, `plans/M6.md` outline F with DQ2 and DQ4 (accepted defaults now in the design); M6.6, M6.5

## Context

`commands/manage.md` `run` step 0 (0.1 to 0.5) is a fixed sequence of reads and writes: rows for tickets without one, merged and un-drafted PR rows, `openPRs` removal, archive, `lastBaseSha` with its `UNKNOWN` hold-back, and the Behind PRs selection with its `behind:` dedupe. It is 5.5 KB of prose the manager follows by hand, and Mode merge and Open-PR pass step 1 restate it. This ticket moves the mechanical part into `scripts/reconcile.py`, which does the writes and prints one line per action for the manager to act on; the prose keeps what only the manager can do (On merge, lessons, Decisions pruning, launching the rebase agent, babysit-in-flight skips).

## Scope

New `scripts/reconcile.py`: stdlib only, a module docstring and usage header that state the contract (shape of `scripts/declines.py` and the headers of `merge.sh`), imports `state` (ENG-246: `graph`, `deps`, `checkpoint`, `recorded_head`, `update_checkpoint`, `run_logs`, `StateError`) and the hex pattern of the decline reader from the script directory. It changes graph rows only through the graph script's `add`, `set`, and `archive`, and the checkpoint only through `state.update_checkpoint`. The allow rule for `reconcile.py` already exists (ENG-246); this ticket adds none.

`reconcile.py run <PROJECT_DIR> <host/repo> <baseBranch> [--always-read]`, per the M6 design:

- **Order**: read and decide first (state files, `git fetch --no-auto-maintenance -q origin <baseBranch>` in the code repo `code-repo.sh` prints, the one batched `gh pr list`), then write, with `lastBaseSha` the last write. A fetch or `gh` failure is exit 1 with nothing written and nothing on stdout. A malformed state file (`StateError`, `mdtable.TableError`) or bad arguments is exit 2 with nothing written and nothing on stdout. A `graph.sh` call that fails mid-way stops the script (exit 2, the call and its message on stderr) before `lastBaseSha` is written, so a rerun starts from the same base comparison.
- **0.1 rows**: a ticket file `tickets/<ID>-*.md` whose id has no row in `TASK-GRAPH.md` and none in `ARCHIVE.md` gets a `draft` row via `graph.sh add` (`id`, `title`, `milestone`, `criteria`, `component`, `risk`, `dependsOn`, `status=draft`, `ticket`). The values come from the ticket: the `# <ID>: <title>` heading and the `Milestone`, `Component`, `Risk`, and `Depends on` header fields (`none` gives an empty `dependsOn`); `criteria` is `none` for Milestone `none`, else the `<milestone>.<n>` tokens in the `Source` field. A header with a missing or unparseable field, or a milestone ticket whose `Source` names no criterion, gets no row and one stderr line naming the ticket and the field; the other tickets proceed. An id already in `ARCHIVE.md` is never re-added.
- **Read**: when the fetched base tip equals `checkpoint.json` `lastBaseSha` and `--always-read` is absent, one `gh pr list` call that checks only un-drafted PRs; otherwise the one batched read with the field list `number,state,isDraft,mergedAt,headRefName,baseRefName,mergeStateStatus` (plus `reviewDecision` or `labels` only when `REPO.md` `humanReviewSignal` is `approve` or `label:<name>`, which reads that field), for the tracked PRs (every graph row with a `pr` that is not retired, plus every `openPRs` key), with an explicit `--limit` at least the number of tracked PRs.
- **0.2 merges**: a tracked PR reported merged turns its row `integrated` (`graph.sh set`) and loses its `openPRs` entry (`headSha` and `rerunTally`), keeping the entry's `headSha` as the old tip for the printed line. A row already `integrated` before the call gets no line and no write. The human review signal (`humanReviewSignal`; `undraft` reads `isDraft`) turns an `in_review` row with an open, un-drafted PR to `awaiting_merge`, in both read forms.
- **0.3 retire**, only when the base tip moved: `graph.sh archive <id>` each `integrated` row that no live row depends on (live is not `integrated`, `superseded`, or `discarded`), including a row that became `integrated` in this call; a row a live row depends on stays and prints nothing. A `superseded` or `discarded` row, and the Decisions pruning, stay with the manager.
- **0.4 checkpoint**: `lastBaseSha` becomes the fetched tip when the base moved, except when the batched read reported `mergeStateStatus` `UNKNOWN` for an open PR whose row is `in_review` (any milestone), when it keeps its previous value (the `openPRs` removals above still happen). With the base unchanged it is not rewritten.
- **0.5 selection**, only when the batched read ran: `behind #<pr> <branch>` for each open PR whose `mergeStateStatus` is `DIRTY` or `BEHIND` and whose row is `in_review` (any milestone), unless the dedupe blocks it; then `refresh #<pr>` for each open PR the read reported. The dedupe key is the PR number and the base tip: the PR's latest `behind: #<n> ...` line across `state.run_logs` (logs in name order, lines in file order) blocks it when its result field is `failed` and its `at <tip>` is the same commit as the current base tip (one a prefix of the other, as `declines.py` compares heads); a `pushed`, `aborted`, or `deferred` result, a different tip, or a later non-failed line never blocks; a line with no result field (written before the field existed, shape `behind: #<n> exit <code> at <tip> ...`) blocks only when its exit code is non-zero.
- **Output**, per the design, one line each: `integrated <id> #<pr> old-tip <sha|none> base <baseRefName>`; `rebase-above #<pr> <merged branch> <old tip|none> <child>...` (children bottom-up: the open PR whose row depends on the merged row and whose base is the merged branch or `baseBranch`, then each open PR based on the one below; `none` when the merged PR had no `headSha`; no line when there are no children or when the merged PR's `baseRefName` is not `baseBranch`, where the `integrated` line's `base` field alone reports it); `awaiting_merge <id> #<pr>`; `archived <id>`; `behind #<pr> <branch>`; `refresh #<pr>`; and `base <sha> moved|unchanged`. Exit 0 whenever the call completes.

`reconcile.py behind <PROJECT_DIR> <pr> <call> <result> <base tip>`: prints `behind: #<pr> <call> <result> at <base tip>` for the manager to log with its time prefix, and writes nothing. `<call>` is `exit <code>` (an integer) or `merge`; `<result>` is `pushed`, `aborted`, `deferred`, or `failed`; anything else is exit 2 with nothing on stdout.

`commands/manage.md` (this ticket owns `run` step 0, Mode merge step 1, Open-PR pass steps 1 to 2, the Rebases reconcile caller's Cases list, and the `behind:` log-line paragraph of Rebases, which ENG-251 leaves as it is):

- `run` step 0: 0.1 to 0.5 become one `reconcile.py run` call (alone in its own Bash call, Plugin script calls) and a table of its output lines with what the manager does for each: `integrated` (apply `On merge`, retire lessons, run `merge-message.sh clean "$PROJECT_DIR" <n>` and handle a non-zero exit as today, prune Decisions when a design doc or API schema was added or changed, and the plugin-directory `pull-main.sh` handoff and `bot/` restart handoff stay prose here), `rebase-above` (the Rebases reconcile caller), `awaiting_merge` (nothing more), `archived` (nothing more), `behind` (the Rebases base-behind caller, skipped for a PR whose babysitting started in this session and has not returned), `refresh` (one `merge.sh refresh` call at a time with its existing timeout and re-read of `checkpoint.json`, same babysit-in-flight skip), `base`. Exit 1 logs an `issue:` line and the pass goes on without reconcile. Keep the five sub-step labels 0.1 to 0.5 with their meanings, since other sections and `scripts/merge.sh`'s header cite `run` step 0.2 and 0.5; the 0.3 sentence says the manager archives a `superseded` or `discarded` row whose successor is closed. The statement that Auto-merge's reconcile of a PR it merged makes no reconcile call is replaced: after each `merge.sh run` exit 0 the manager calls `reconcile.py run` and ignores its `rebase-above` line, since the Auto-merge caller rebases (the call sites in Auto-merge and Open-PR pass step 4 belong to other tickets, which cite step 0.2 as they do now).
- Mode merge step 1 becomes the same call with `--always-read` and states only what differs (0.3 on a moved base only, 0.4's `UNKNOWN` rule, `UNKNOWN` PRs not rebased).
- Open-PR pass step 1 becomes the same call and its two Open-PR-specific rules (a milestone PR found merged starts no stage and runs no gate; a `(rebase)` rework set by the base-behind caller waits for a later gate pass). Step 2 changes only where it cites `run` step 0.5.
- Rebases: the reconcile caller's Cases list becomes a pointer to the `rebase-above` line (no line means no call; old tip `none` means the rebase agent for the whole stack; otherwise the retarget step and `rebase.sh --caller reconcile`; an `integrated` line whose `base` is not `baseBranch` is filed under Needs you with no `pr.sh base` and no `rebase.sh` call). The `behind:` log-line paragraph calls `reconcile.py behind` and says its header defines the line, results, and dedupe key; the prose dedupe rule is removed there and from step 0.5.
- Net size: the sections above shrink by about 5 KB; the file only shrinks, so `tests/acceptance/test_load_budget.py` stays green.

Docs and comments the change makes untrue, as a rule: every statement that the manager performs 0.1 to 0.5 by hand, that Auto-merge's reconcile makes no reconcile call, or that the `behind:` dedupe is a prose rule of step 0.5. Sites found by search: `commands/manage.md` `run` step 0, Mode merge step 1, Open-PR pass step 1, Rebases (reconcile Cases, `behind:` paragraph), and the Lean section's reconcile sentences that cite 0.2 and 0.5 (labels kept, so they stay true; check that none describes the prose procedure). the rebase agent file, the guide's `PR` row, and the rebase and merge script headers name a reconciled merge or `run` step 0.5 without describing the procedure and stay as they are. The search of the guide and README found no list of the sibling scripts this one would join, so no doc beyond `commands/manage.md` changes.

Tests: new `tests/acceptance/test_reconcile.py` on `ScratchCase` (exemplars: the merge tests for the `gh` stub, the fixture module for rows) with a bare local origin for the fetch and a `gh` stub that answers `pr list` from a fixture and records its argv (extend the fixture module only with a helper another test also needs). Tests that already pin what this change touches (the load-budget and allow-coverage tests) keep their assertions; none is expected to change, and the `reconcile.py` calls in `manage.md` must match the existing allow rule. No migration and no `stateVersion` bump: no REPO.md field, state file format, or state dir layout changes.

**Out of scope:** `scripts/state.py` and `rebase.sh --caller` (ENG-246, ENG-251); the `plugin-changed` output line (dropped from the contract); Auto-merge, Batch gate, babysit, and Open-PR pass steps 3 to 5, including the `reconcile.py run` call site after `merge.sh run` exit 0 (their tickets); Backlog intake; `scripts/run-pass.py`'s prescan; `merge.sh refresh` itself; archiving `superseded` or `discarded` rows; porting any shell script.

## Diagrams

Changes a core control loop; the path grouped into read, act, record. `lastBaseSha` is the last record.

```mermaid
flowchart LR
  subgraph read
    A["state: graph, checkpoint, tickets, run logs"]
    B["git fetch origin base"]
    C["one gh pr list (batched, or un-draft only)"]
  end
  subgraph act
    D["draft rows for tickets without one"]
    E["merged: row integrated, openPRs entry removed"]
    F["un-drafted: row awaiting_merge"]
    G["moved base: archive integrated rows"]
  end
  subgraph record
    H["print integrated, rebase-above, awaiting_merge, archived, behind, refresh lines"]
    I["lastBaseSha last (held back on UNKNOWN)"]
  end
  A --> D
  B --> C --> E --> F --> G --> H --> I
  D --> E
  C -->|"fetch or gh fails"| X["exit 1, nothing written"]
```

## Acceptance criteria

- [ ] A tracked PR the read reports merged turns its row `integrated`, loses its `openPRs` entry (other PRs' entries and other keys stay), and prints `integrated <id> #<pr> old-tip <sha> base <baseRefName>` with the removed entry's `headSha` (`none` when it had none); a row already `integrated` prints nothing and writes nothing. A rerun after the first call changes no file and prints no `integrated` line.
- [ ] For a merged PR with open PRs above it, `rebase-above` prints once with the children bottom-up (a two-child stack in graph order opposite to PR number order, so a sort by number fails), including a lowest child GitHub already re-pointed to `baseBranch`; `none` stands in for an absent old tip; no line prints when no PR is above it, when the merged PR's `baseRefName` is not `baseBranch` (its `integrated` line carries that base), or when the row was already `integrated`.
- [ ] An `in_review` row with an open, un-drafted PR becomes `awaiting_merge` and prints `awaiting_merge <id> #<pr>`; a draft PR does not; the check also runs in the un-drafted-only read. With `humanReviewSignal` `approve` or `label:<name>`, the signal reads the review decision or the label instead, and a PR un-drafted without it stays `in_review`.
- [ ] With the base tip equal to `lastBaseSha` and no `--always-read`, the script makes exactly one `gh pr list` call, prints `base <sha> unchanged` and no `integrated`, `archived`, `behind`, or `refresh` line, and leaves `lastBaseSha`; with `--always-read` it makes the batched read and prints `behind` and `refresh` lines though the base did not move, without archiving or rewriting `lastBaseSha`.
- [ ] With the base moved, `lastBaseSha` becomes the fetched tip, except that an open PR reading `UNKNOWN` whose row is `in_review` (in a milestone and not) leaves it at its previous value while the `openPRs` removals still happen; an `UNKNOWN` PR whose row is `awaiting_merge` does not hold it back; `lastBaseSha` is written after every graph write, so a `graph.sh` failure (exit 2) leaves it unchanged and the rerun completes the same work without a duplicate row or line.
- [ ] Archive: on a moved base an `integrated` row that no live row depends on prints `archived <id>` and leaves `TASK-GRAPH.md` for `ARCHIVE.md`, including a row that became `integrated` in this call; an `integrated` row a live row depends on stays and prints nothing; with the base unchanged nothing is archived; a `superseded` or `discarded` row is not archived.
- [ ] A ticket file with no row (live or in `ARCHIVE.md`) gets a `draft` row whose id, title, milestone, criteria, component, risk, `dependsOn`, and ticket path match the ticket (a standalone ticket gets `none` criteria; a milestone ticket's criteria are the tokens of its `Source`); a ticket whose id is in `ARCHIVE.md` gets none; a ticket with an unparseable header field or a milestone ticket whose `Source` names no criterion gets none and one stderr line naming it while another ticket in the same call still gets its row.
- [ ] `behind #<pr> <branch>` prints only for an open PR reading `DIRTY` or `BEHIND` whose row is `in_review`; none for `UNKNOWN`, an `awaiting_merge` row, a draft row, or a PR whose row is not `in_review`; a PR of a milestone row and of a standalone row are both selected.
- [ ] The dedupe blocks a PR whose latest `behind:` line (across several run logs in name order) has result `failed` at the current base tip, including a base tip written as a prefix of the current one; it does not block for `pushed`, `aborted`, or `deferred`, for a `failed` line at another tip, or when a later non-failed line follows the failed one; a line with no result field blocks for `exit 3` and not for `exit 0`. A test fails if the first matching line rather than the latest decides, or if the tip is not compared.
- [ ] `reconcile.py behind` prints exactly `behind: #<pr> <call> <result> at <base tip>`, accepts `exit <code>` and `merge` as `<call>` and the four results, writes no file, and exits 2 with empty stdout for another result or `<call>`; a printed line, written to a run log, makes the next `run` dedupe a `failed` result at that tip (the two commands agree on the line format).
- [ ] A `git fetch` failure and a `gh` failure each exit 1 with empty stdout and no change to `TASK-GRAPH.md`, `checkpoint.json`, or the ticket files; a malformed graph row or a malformed `checkpoint.json` exits 2 with empty stdout and no write; the batched read's argv carries an explicit `--limit` of at least the number of tracked PRs.
- [ ] `commands/manage.md` `run` step 0, Mode merge step 1, and Open-PR pass step 1 each make one `reconcile.py run` call (Mode merge with `--always-read`) alone in its own Bash call and act on its lines by a table; the labels 0.1 to 0.5 remain; the Rebases reconcile Cases list points to the `rebase-above` line and the `behind:` paragraph points to `reconcile.py behind`; no section still tells the manager to make the batched `gh pr list` call, remove `openPRs` entries, set `integrated` or `awaiting_merge`, or apply the `behind:` dedupe by hand (review reads the prose; the decisions live in the script and the tests above). `test_allow_coverage.py` and `test_load_budget.py` pass.
- [ ] `bash -n` and `shellcheck -S warning` pass on every changed shell script, `python3 -m py_compile scripts/reconcile.py` passes, and the pre-existing acceptance tests pass without an edited assertion.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-19

- Underspecified: whether `reconcile.py run` prints a `plugin-changed` line (no input for plugin directories).
- Changed: the designer dropped the line from the contract; the plugin-directory check, the `pull-main.sh` call, and the bot restart handoff stay in the manager's prose as Scope already says. Open question deleted.
- Existing branch work: none yet.

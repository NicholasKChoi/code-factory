# ENG-039 implementer report 1

- Ticket: ENG-039 (bind a stale-body file to its PR head; count it in the drive loop's change check)
- Branch: eng-039-stale-body-head-and-pass-change
- Tip: d10ead4 (base origin/main 2bcdd9f)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-039-stale-body-head-and-pass-change

## Files touched

- scripts/drive-loop.sh: `fingerprint()` also cats `$project/reports/pr-*-stale-body-*.md` (same 2>/dev/null handling as `*-rca.md`); comment above it names "a saved stale PR body".
- tests/acceptance/test_drive_loop.py: claude stub gains a `stale_body` step key (`create` / `delete` of `reports/pr-7-stale-body-1.md`); new table `STALE_BODY_CASES` and `test_stale_body_file_counts_as_change`.
- agents/tech-lead.md, step 3: the saved file's first line is `<!-- stale-body head: <SHA> -->` (the SHA this run pushed for that PR); the rest is the complete body; the comment line is not Merge risk or Review focus content.
- commands/manage.md: Stale PR body rewritten (state+headRefOid read, SHA compare, equal -> PATCH, different/no SHA -> no PATCH and file kept, once-per-file head-moved `needs-you:` with the hand route, fixed `resolved: PR #<n> <file> (<reason>)` line for every closure and superseded deletion, sweep of open lines whose file is gone, open rule across all `reports/run-*.md`); Auto-merge and Final summary point at the open rule; Fresh-session loop names every hashed input.
- CHANGELOG.md: new Unreleased entry; the stale-body feature entry narrowed to "retries the PATCH (when the PR's head is still the one the body was written for)".

## Tests

The ticket's Scope names `tests/acceptance/test_drive_loop.py`, so I added the cases there (the ticket overrides the default of leaving harness tests to the acceptance gate). I ran only that file, plus `commands.unit`.

- `python3 -m unittest test_drive_loop` (from tests/acceptance): 3 tests, OK. Rows: create-only pass -> `["yes","no"]`; delete-only pass -> `["yes","no"]`; pass that leaves an existing file alone -> `["no"]`. Each row first asserts the file's presence after the loop (the precondition: the stub really created or deleted it).
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 71 run, OK, 18 skipped (discord.py absent, a known gap).
- Invariants encoded: a pass whose only effect is a stale-body file create/delete is a changed pass; a pass that touches nothing is still unchanged and stops the loop.

Pre-existing tests edited: none (only the STUB string gained a key; no assertion changed).

## Mutation checks

- Removed the `"$project"/reports/pr-*-stale-body-*.md` argument from `fingerprint()` (scripts/drive-loop.sh:86). Create and delete rows failed: `Lists differ: ['no'] != ['yes', 'no']`. Undone.
- Replaced `[[ $(fingerprint) == "$before" ]] && changed=no` with `true` (scripts/drive-loop.sh:174). All three rows failed on the changed= list (e.g. leave-alone row `['yes','yes','yes'] != ['no']`). Undone.
- Note: my first mutation was undone with `git checkout` on the file before the real edit was staged, which also reverted the real edit; I re-applied it with Edit, confirmed with `git diff`, staged it, and did the second mutation against the staged index. The committed diff is the intended one.

## Doc claims

- scripts/drive-loop.sh comment: "A pass changed something when the graph, the board, the milestone step record, the backlog, an RCA, a saved stale PR body, or the discovery schedule moved." True by `fingerprint()` (cat list + checkpoint `milestone`).
- manage.md Fresh-session loop: "It stops after a pass that changes none of the graph, the board, BACKLOG.md, `discovery.json`, the RCAs (`reports/*-rca.md`), the stale-body files (`reports/pr-*-stale-body-*.md`), and `checkpoint.json` `milestone`" — matches `fingerprint()` exactly. I dropped the old parenthetical "(a terminal pick changes none of them)": backlog intake now runs on terminal picks and can change BACKLOG.md, so it was no longer safe to keep.
- tech-lead.md: "GitHub does not render it when the file is applied as the body" — an Unverified assumption already in the ticket.
- manage.md Stale PR body / Auto-merge / Final summary and CHANGELOG sentences: prompt rules, not code claims; they state the ticket's Scope.

## Codegen, build, lint

- codegen, build: not set in REPO.md.
- lint (`commands.lint`, shellcheck present at /usr/bin/shellcheck): clean.

## Invariant check

- Merging stays gated: nothing added calls `gh pr create`, `ready`, or `merge`. A head-moved or no-SHA file stays in place, and Auto-merge's "no stale-body file exists" condition and the open-`needs-you:` condition both still block the PR.
- Rules agree across agents: tech-lead.md and manage.md use the same file name, the same first-line form `<!-- stale-body head: <SHA> -->` (manage.md points back to tech-lead.md for it), and the same apply/keep/delete rules. I grepped agents/, commands/, pipelines/, references/, docs/, and README.md: docs/guide.md:331 says "until one changes nothing", which is consistent and was not edited.
- State upgrades: no REPO.md field, state-file format, or layout change. Run-log lines are new text in an existing log, so no migration.

## Unverified assumptions added

None. The stub creating and deleting files is not an external behavior.

## Out-of-scope findings

- manage.md Stale PR body: a failed retry (head equal, PATCH fails) logs a new `needs-you:` line at every check point, so the same item can show repeated lines. One `resolved:` line closes all of them, but the log is noisy. The ticket's once-per-file rule covers only the head-moved line.
- The sweep that logs `resolved:` for a gone file runs only at the check points (tech-lead return, Batch gate entry, Auto-merge consideration). A session that reaches its Final summary without hitting any of them will still list the line under Needs you, even if the owner already deleted the file.

## Status

needs_review

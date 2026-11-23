# ENG-143 review 8

- Branch: eng-143-rebase-open-pr-onto-base, tip 95031ff8e9e676ef9ea0d48e477460d9e8edf4cb (one commit on 3af2768)
- Diff: `git diff origin/main...HEAD` in scratch `review-eng-143-rebase-open-pr-onto-base` (full review, first review)
- Verdict: **APPROVE**

## Blocking findings

None.

## Spec gaps (NEEDS_SPEC)

None.

## Acceptance criteria

1. Fork-form regression test - **pass**. `ForkTest.test_behind_pr_lands_its_own_commits_on_the_new_base` (tests/acceptance/test_rebase.py) asserts exit 0, `main~1..B` on origin = `m2, b1, b2`, and the exact `pushed B <new> from <old>` line. Implementer report 7 records it failing at the base with `2 != 0 : rebase.sh: bad branch name: '--expect'` (usage error, the assertion that names the bug).
2. Qualification table - **pass**. Rows awaiting_merge, milestone, no row, CLEAN, UNKNOWN, DRAFT each assert exit 4, refs unchanged, and a `base-mismatch B: <cause>` line; BEHIND asserts exit 0 and the rebased subjects. Mutation record has the two named realistic wrong selections (accept awaiting_merge; skip the mergeStateStatus check) plus a break per row.
3. `--expect` test - **pass**. A local-only commit SHA (not on origin) as `--expect`: exit 4, refs unchanged, regex. Break `true ||` on the expect check fails it (`0 != 4`).
4. Lease test - **pass**. `move_on_list("B")` moves origin during the gh read; asserts origin B ends at `moved`, exit 1, `failed B: push:`. Break `--force` fails on `'b2' != 'moved'`.
5. Already on the base tip - **pass**. `behind=False`: exit 4, `old tip is the new parent tip`. (No refs assertion: a no-op rebase pushes the same SHA, so it could not fail; the implementer removed it, correctly.)
6. Conflict - **pass**. exit 3, refs unchanged, `conflict B: ...s.txt`, scratch gone.
7. Scratch removed on every exit - **pass**. Table over clean, conflict, mismatch, lease, unreadable graph; usage exits make no checkout (criterion 6 test asserts it).
8. Usage table - **pass**. Six rows (fork without --expect, --expect with hex old tip, --merged before/after --expect, two children, malformed tip), each exit 2 with message, no `gh-calls` file, no worktree root.
9. checkout.sh regression - **pass**. `RepeatTest.test_origin_rewritten_with_no_commit_since_the_last_fetch_resets_to_it` (exit 0, `updated <path> <new>`, f.txt content) recorded failing at base with exit 4 from the replay guard; `test_origin_rewritten_under_a_local_commit_still_stops_at_the_guard` pins the guard, and the realistic wrong reset (`if true`, ignore the pre-fetch tip) fails it (`0 != 4`). Control assertion (cherry shows `+ created`) confirms the rewrite is not patch-identical.
10. Pre-existing tests keep their assertions - **pass**. The only pre-existing change is `move_on_list` moved from `RebaseTest` to `RebaseCase` with an identical body; no assertion edited.
11. manage.md consistency - **pass**. 0.2 reads `mergeStateStatus`; 0.4 holds `lastBaseSha` on `UNKNOWN` for an open `milestone=none` `in_review` row; 0.5 Behind PRs runs only when the batched read ran, selects DIRTY/BEHIND standalone in_review rows, skips in-flight babysitting; Rebases names the base-behind caller (`baseBranch`, `fork`, the PR's branch), syncs with `checkout.sh task` plus own-commit check first, reads the tip in its own call and writes it literally, records `headSha` first, syncs after exit 0, sends 1/3/4/other to Needs you, launches no rebase agent; the `(rebase)` kind and the aborted-branches line agree; Open-PR pass and Backlog intake now say 0.1 to 0.5; Batch gate Sync lists the new reset case.
12. Stack-only statements - **pass**. Edited: commands/init.md, commands/upgrade.md (two), scripts/allow.sh header, scripts/pass-context.sh header, README.md, docs/guide.md PR row, manage.md pass-context paragraph and Rebases opening. My grep of agents/, commands/, pipelines/, references/, docs/, scripts/ headers and README.md for `rebase.sh`/`Rebases` found no remaining stack-only statement that is now false (agents/rebase.md, docs/guide.md:288 rebase-agent row and agents/tech-lead.md:100-116 stay true).
13. No INVARIANTS.md regressions - **pass** (below).

## Invariants touched

- **Rules agree across agents** - holds. See criterion 11-12; tech-lead.md "only the rebase step force-pushes ... rebase.sh or the rebase agent" matches the new "Only `rebase.sh` and the rebase agent force-push".
- **Merging stays gated** - holds. rebase.sh adds only a `gh pr list` field and keeps the lease push through push.sh; no create/ready/merge.
- **Plugin paths stay portable** - holds. New prose uses `${CLAUDE_PLUGIN_ROOT}/scripts/...`.
- State upgrades / No owner answer is lost - not touched (no REPO.md field, state format, or bot change; `lastBaseSha` keeps its format, only when it is written changes).

## Contract and correctness notes (traced)

- Fork-form data path to the force push (scripts/rebase.sh): every check runs before the push loop and fails closed - python merge-state check (`states[children[0]]` is reached only after the one-PR check passed; a missing `mergeStateStatus` key is caught as exit 1); `graph.sh list` failure is exit 1; zero or several rows, wrong milestone, wrong status are exit 4; `rev "$expect"` failure becomes `none` and mismatches; no merge base is exit 4; a branch containing the parent tip trips `olds[0] != new`. The lease is on `tips[0]`, the step-1 fetched tip, which equals `--expect`. `graph.sh list branch milestone status` prints `id` first, so `$2 == b` and `read _ _ milestone status` index correctly (checked against scripts/graph.sh:7 and the engine TASK-GRAPH.md, where standalone rows carry `none`).
- Argument parsing: `(($# >= 4))` guarantees `$1` after `shift 3`; `--expect` outside fork and `--merged` anywhere in fork are refused before any checkout or gh call.
- scripts/checkout.sh `decide_reconcile`: the new reset runs only after the equal/ahead/ff cases, and only when `prev` is set and equals the local tip; dirty trees are still refused in `reconcile` (`action != none`), so "uncommitted changes behave as today" holds. `decide_reconcile` is not one of the listed critical symbols.
- Mutation record: implementer report 7, run at ab96861, whose tree equals the tip's (`a6d7bef...`, checked). Every added test, row, and assertion has a failing break on its own check; the controls left unbroken are data conditions.
- Doc claims checked against code: checkout.sh header and comment, rebase.sh header (Usage, `<old-tip>`/`--expect`, step 2, step 3 fork bullet, exit 1/2/4), manage.md 0.2/0.4/0.5/Rebases/Batch gate Sync, CHANGELOG entry. All true.

## Lint

`commands.lint` via run.sh: rc 0, no output (bash -n, py_compile, shellcheck -S warning).

## Bot reconciliation

REPO.md has no `reviewBot` block; skipped.

## Non-blocking notes

1. scripts/rebase.sh header, exit 1 line ("other failure: the checkout call, the fetch, gh, reading the graph (fork form), ...") runs to about 127 columns where its neighbors wrap near 100; likewise commands/manage.md:248 and the scripts/pass-context.sh:15-16 header wrap unevenly ("...standalone\n#   PR behind the base), between an\n#   owner..."). Cosmetic.
2. commands/manage.md 0.5: after a clean base-behind rebase, if a held `lastBaseSha` (another PR read `UNKNOWN`) forces a re-read before GitHub recomputes the rebased PR, a stale `BEHIND` would call the fork form again at the same base tip; the script then exits 4 (`old tip is the new parent tip`), which goes to Needs you as a spurious item. Transient and fail-safe (nothing pushed).
3. commands/manage.md 0.5/Rebases: a failed pre-call `checkout.sh task` logs an `issue:` but no `behind:` line, so under a held `lastBaseSha` it is retried and re-logged each pass until the base moves or the hold clears. Minor noise.
4. Rework in place `(rebase)` kind now says an open-PR branch that only fell behind "goes through Rebases"; Rebases has no caller for a milestone or `awaiting_merge` PR behind the base (out of scope by the ticket), so those still reach the owner via GitHub only. Ticket-prescribed wording; noted for a follow-up if it bites.
5. Implementer's out-of-scope note (usage table rows share one setUp, so a gh-calling break leaks the calls file into later rows) is accurate; it does not weaken the passing state, and every row had its own failing break.

## Coverage

- Reviewed: scripts/rebase.sh (whole file), scripts/checkout.sh (decide_reconcile, guard_replay, reconcile, cmd_task prev), scripts/graph.sh list, scripts/allow.sh, scripts/pass-context.sh, commands/manage.md (all hunks plus Batch gate Sync, Open-PR pass, Rework in place, Cap, Rebases, Auto-merge permission paragraph), commands/init.md, commands/upgrade.md, README.md, docs/guide.md, CHANGELOG.md, tests/acceptance/test_rebase.py (RebaseCase helpers, ForkTest), tests/acceptance/test_checkout.py (RepeatTest helpers and new cases), agents/tech-lead.md, agents/rebase.md references.
- Not run: acceptance tests (review runs none); judged from the implementer's run and mutation record.
- UI inspection: not applicable (no UI; `commands.preview` empty).
- LSP not available; callers found by grep (decide_reconcile: reconcile only; rebase.sh: manage.md Rebases only).
- REPO.md Review checklist: Every diff, Engine prompts, Scripts sections applied; no REPO.md field or state format change, CHANGELOG entry present.

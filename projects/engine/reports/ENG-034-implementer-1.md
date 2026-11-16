# ENG-034 implementer report 1

- Ticket: ENG-034 (Bug, high risk), Rewrite update PR bodies pushed before a non-fast-forward stop
- Branch: eng-034-update-pr-stale-risk
- Base: origin/main at 545f2bf (contains ENG-031, ENG-032, ENG-033, ENG-035)
- Tip SHA: 4f7621585ad3ec0413d88af123cf13272eca4460
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-034-update-pr-stale-risk

## Files touched

- agents/tech-lead.md: step 3's non-fast-forward sentences (rewrite update bodies before reporting, stale-body file on a failed PATCH, what "no PRs opened" means); Report back paragraph for the non-fast-forward stop.
- commands/manage.md: Batch gate step 4's non-fast-forward clause (bodies reported, failed rewrite goes to Stale PR body with a first retry now); new **Stale PR body** paragraph after **Recorded PR head**; one added Auto-merge condition.
- CHANGELOG.md: one Unreleased entry.

Diff: 3 files, +45 / -5 (before a reflow of two lines).

## Tests

Prose-only change; no unit tests written (nothing executable changed).
- lint: bash -n on scripts/migrations and py_compile passed. I did not change any script, so shellcheck has nothing new to check (it is installed at /usr/bin/shellcheck).
- unit (`python3 -m unittest discover -s bot/tests`): 71 run, OK, 18 skipped (discord.py missing).
- Acceptance: not run (the acceptance-test gate owns it). No acceptance file changed.
- Codegen and build: not set in REPO.md.

Pre-existing tests edited: none.

## Bug ticket regression test

The ticket names no regression test: these are agent instructions with no executable test ("No test covers it" in Context). So no scratch-checkout regression run was possible.

## Mutation checks

None: no tests were written.

## Doc claims (checked against the edited text)

- tech-lead.md step 3: "Before reporting, rewrite the body of each update PR this run already pushed, whole and from the current diff, by step 5's rule (Merge risk, Review focus, and the step 6 stack footer regenerated) and with step 5's `gh api` PATCH." Holds by tech-lead.md steps 5 and 6 (whole rewrite, footer).
- "A new-task branch pushed earlier has no PR and gets no body; a base-only branch was not pushed and its PR is not touched." Holds by step 3 ("Never push a base-only branch") and step 4 (PRs are created only after every push).
- "When a PATCH fails, save that body to `$PROJECT_DIR/reports/pr-<PR number>-stale-body-<k>.md`, `<k>` the next free number (never overwrite; the file lives outside the scratch, which you remove)." Report back removes the scratch with checkout.sh remove.
- "Here "no PRs opened" means no PR was created: an already-open update PR may have a new head and body."
- tech-lead.md Report back: "On a non-fast-forward stop (step 3), keep the list of pushed branches, each with its SHA and `new` or `update`, and state for each pushed update PR whether its body was rewritten or the rewrite failed, naming the saved ... file."
- manage.md step 4: "lists each with its SHA, and each pushed update with its body rewritten or its rewrite failed" matches tech-lead step 3 and Report back; "each update whose rewrite failed is handled by Stale PR body (below), first retry now".
- manage.md Stale PR body: the file, a still-open PR, an open item; record independent of run logs (Run log section: a new pass starts a fresh log); retry points: tech-lead return, each Batch gate entry before step 1, whenever Auto-merge considers the PR (covers babysit GREEN, because Mode babysit says "On GREEN, merge the PR if it qualifies under Auto-merge"); the PR state is read first; merged/closed closes with no PATCH; highest `<k>` kept, the others deleted; a failed retry gives a `needs-you:` line with PR, file, command, and the file stays; a later tech-lead rewrite report closes the item without applying the file; a new tech-lead file supersedes the older ones; closing = delete by exact path + log.
- Auto-merge: "no stale-body file exists for it after the retry Stale PR body (Batch gate) requires here;" is the only added condition.
- CHANGELOG entry summarizes the above. "A later body rewrite or the PR's merge or close also removes the file" matches the Stale PR body closure rules (merge/close is detected at the next retry point).

## Invariant check

- Rules agree across agents: tech-lead.md (step 3, Report back) and manage.md (step 4, Stale PR body, Auto-merge) use the same file name `pr-<n>-stale-body-<k>.md` under `$PROJECT_DIR/reports/`, the same pushed-SHA list, and the same per-update rewritten/failed status. Grep of agents/, commands/, pipelines/, references/, docs/, README.md found no other statement of the non-fast-forward stop, of "no PRs opened" on that path, or of Auto-merge conditions.
- Merging stays gated: nothing added calls `gh pr create`, `ready`, or `merge`; the only new gh calls are `gh api ... PATCH` (body) and `gh pr view --json state`.
- Plugin paths portable: no plugin paths added.
- State upgrades: no REPO.md field, state file format, or checkpoint/graph field changed. The stale-body file is a report file, and the ticket's On merge is none, so no migration was added.
- Scope fences: the "Blockers found" "Push nothing" paragraph, the front matter description, step 5's normal path, step 4's blockers-before-push clause and the "Both stops cover batch members only" sentence (ENG-033) are unchanged. Batch gate step 1 is untouched.

## Unverified assumptions added

None.

## Out-of-scope findings

- scripts/drive-loop.sh:85's "unchanged pass" fingerprint does not include `reports/pr-*-stale-body-*.md`. A drive pass whose only change is deleting a stale-body file after a successful retry might count as unchanged if nothing else moves. In practice the run log/state commit probably changes too; I did not verify. This is a low-priority follow-up.

## Status

needs_review

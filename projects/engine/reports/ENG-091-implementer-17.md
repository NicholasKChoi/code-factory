# ENG-091 implementer 17 (Rework 1)

- Ticket: ENG-091, Rework 1 (review-16)
- Branch: eng-091-squash-commit-type-badge-and-body
- Tip: 60816ca25a4e589ded3b8a9011be0750aa4f0e0b (one commit on f6ed61f; base origin/main 5a61016)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-091-squash-commit-type-badge-and-body
- Own-commit check: skipped. The checkout had no `origin/<branch>` ref before the call. `checkout.sh task` reported "reused ... f6ed61f", so the tip did not change.

## Required fixes (all ticked in the ticket)

1. Single-quote sentence at all three sites. The forms stay as they were.
   - agents/tech-lead.md step 4, after the `gh pr create` line: "Pass the title to the shell single-quoted, writing each `'` in it as `'\''`, so backticks, `$`, and `"` in a title reach gh as text."
   - agents/tech-lead.md step 5, after the `-f title=` sentence: "Pass the title to the shell single-quoted (`-f title='<PR title>'`), writing each `'` in it as `'\''`, so backticks, `$`, and `"` in a title reach gh as text."
   - commands/manage.md Auto-merge, in the exit-0 bullet after "taken from those lines.": "Pass the subject to the shell single-quoted, writing each `'` in it as `'\''`, so backticks, `$`, and `"` in a title reach gh as text."
2. manage.md:387 now reads, verbatim: "A `squash` or `merge` auto-merge's commit message is the one `merge-message.sh prepare` writes (Auto-merge)."
3. New prose-check rows:
   - The manage.md sentence is a new row in `PROSE`. It is checked by `test_auto_merge_states_the_merge_message_calls` and `test_each_dropped_phrase_is_missing`.
   - New `TECH_LEAD_PROSE` (two rows) and `TechLeadTitleQuotingTest`, which read the tech-lead section "## No blockers or untested hotspots: open the stacked drafts" through `tech_lead_sections()`. Each row is anchored to its own site: the create row starts at `--title "<PR title>" --body ""` bottom up.`, and the PATCH row includes `(`-f title='<PR title>'`)`.
4. Non-blocking items, both taken:
   - A `review` row in `test_source_kinds`.
   - A `partial write` row in the failures table. It runs a copy of the script beside a fake `next.sh`, which prints a `reports/pr-12-merge-body-1.md` symlink to `/dev/full`. The open succeeds and the write fails, so only the `rm -f` removes the file. The table rows are now (name, step, break), so two rows can share the step `write`. `MergeMessageCase` gained `self.script`, so a row can point the run at the copy.

## Files touched (this pass)

- agents/tech-lead.md: added the quoting sentences in steps 4 and 5
- commands/manage.md: added the Auto-merge subject quoting sentence; replaced the line-387 sentence
- tests/acceptance/test_merge_message.py: added the quoting prose rows, the tech-lead quoting test, the `review` row, and the partial-write row
- CHANGELOG.md: the branch entry now says the title and subject are passed single-quoted. I reread the whole entry against the whole branch diff, and it is otherwise accurate.

## Tests

- `python3 -m unittest test_merge_message` (from tests/acceptance): 20 tests, OK.
- Full `commands.acceptance` (`python3 -m unittest discover -s tests/acceptance`), run once at the end on the committed tip: 421 tests, OK.
- `commands.unit`: 83 tests, OK (21 skipped because discord.py is not installed locally).
- Invariants the tests encode:
  - Every site that puts a title on a shell command line states the single-quote rule.
  - `review` maps to review follow-up.
  - A failed write leaves no merge-body file.

## Pre-existing tests edited

None. test_merge_message.py belongs to this branch.

## Mutation checks

Each break was made by a script, the named test was run, and the file was restored. `git status` was clean afterwards apart from the scratch dir, which was then deleted.

- Removed the manage.md "Pass the subject ... as text." sentence. These failed:
  - `AutoMergeProseTest.test_auto_merge_states_the_merge_message_calls` with `['the merge subject is passed single-quoted'] != []`
  - `test_each_dropped_phrase_is_missing` [the merge subject is passed single-quoted], on its `assertIn` precondition
  Restored.
- Removed the tech-lead step 4 sentence. `TechLeadTitleQuotingTest` failed with `['the gh pr create title is passed single-quoted'] != []` (that row only). Restored.
- Removed the tech-lead step 5 sentence. `TechLeadTitleQuotingTest` failed with `['the PATCH title is passed single-quoted'] != []` (that row only). Restored.
- scripts/merge-message.sh:99, dropped `review|` from the alternation. `test_source_kinds` failed only in subTest [review], with `[] != ['Source: review follow-up']`. Restored.
- scripts/merge-message.sh:216, removed `rm -f -- "$path"`. `test_failures_exit_1_and_leave_no_body_file` failed only in subTest [partial write], on `assertEqual(self.bodies(), [])`, because the leftover body path was still there. Restored.
- The earlier mutation record for the rest of the spec is in implementer-15. This pass did not change the script or those rows.

## Doc claims

- "Pass the title/subject to the shell single-quoted, writing each `'` in it as `'\''`, so backticks, `$`, and `"` in a title reach gh as text." This is true of bash: inside single quotes nothing is expanded, and `'\''` closes the quote, adds an escaped quote, and reopens it.
- "A `squash` or `merge` auto-merge's commit message is the one `merge-message.sh prepare` writes": this is the review's exact text. It matches merge-message.sh:74 (rebase exits before writing anything) and lines 210-219 (squash and merge write the body and print the subject).
- CHANGELOG: "passing the title single-quoted" and "`--subject` (single-quoted)" are true of the tech-lead.md and manage.md sentences above.

## Codegen, build, lint

- codegen and build: not set in REPO.md.
- lint (`commands.lint` through run.sh, shellcheck present): exit 0.

## Invariant check

- Merging stays gated: upheld. No new gh call; the script still makes only `gh pr view`.
- Rules agree across agents: upheld. The quoting rule is stated at both callers, and the line-387 sentence now agrees with Auto-merge's rebase case.
- Plugin paths stay portable: upheld. No new paths.

## Unverified assumptions added

None.

## Out-of-scope findings

None new. The earlier one still stands: a merge-body file outlives its PR if the manager stops between `prepare` and `clean`.

## Status

needs_review

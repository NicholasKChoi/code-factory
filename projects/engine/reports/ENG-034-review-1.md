# ENG-034 review 1

- Ticket: ENG-034 (Bug, high risk), Rewrite update PR bodies pushed before a non-fast-forward stop
- Branch: eng-034-update-pr-stale-risk, tip 4f7621585ad3ec0413d88af123cf13272eca4460
- Base: origin/main at 545f2bf. ENG-031 and ENG-033, the dependencies, are both `integrated` and in
  this base, so the diff base is their end state.
- Diff: `git diff origin/main...HEAD`, 3 files, +45/-5 (CHANGELOG.md, agents/tech-lead.md, commands/manage.md)
- Mode: full review (first review)

## Verdict

**APPROVE**

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

1. tech-lead.md: on a non-fast-forward rejection, each update PR already pushed gets its body rewritten whole from the current diff, including Merge risk, before the report. **pass**. agents/tech-lead.md:90-93 ("Before reporting, rewrite the body of each update PR this run already pushed, whole and from the current diff, by step 5's rule (Merge risk, Review focus, and the step 6 stack footer regenerated) and with step 5's `gh api` PATCH").
2. The stop pushes nothing further, opens no PR, and does not force-push; new-task branches get no PR or body. **pass**. tech-lead.md:88-90 ("Never force-push", "push nothing further and open no PRs") and :93 ("A new-task branch pushed earlier has no PR and gets no body").
3. The report keeps the pushed-SHA list and gives each update's rewritten or failed status. A failed rewrite names `$PROJECT_DIR/reports/pr-<PR number>-stale-body-<k>.md`, which is never overwritten and not inside the scratch. **pass**. tech-lead.md:94-100 and Report back :220-222. Tech-lead has the Write tool and `PROJECT_DIR`.
4. The verdict `NEEDS HUMAN REVIEW - no PRs opened` is kept, and step 3 says it means no PR was created. The "Blockers found" "Push nothing" paragraph is unchanged. **pass**. tech-lead.md:97, :100-101. Lines 66-76 are not in the diff.
5. A stale-body file is an open item independent of any run log. The scenario "rewrite failed in an ended drive pass; a new pass starts a fresh log" yields: the item is found, retried on Batch gate entry, and the PR does not auto-merge while the file remains. **pass**. manage.md:851-856 ("The file, not a run-log line, is the record, so the item holds across run logs and sessions") and Auto-merge :877.
6. Retry points: tech-lead return, each Batch gate entry before step 1, and each time Auto-merge considers the PR. For babysit GREEN, Auto-merge retries and does not merge if the retry fails. **pass**. manage.md:855-857 and :877; Mode babysit :925 routes GREEN through Auto-merge.
7. Closure: the file is deleted on a successful retry or on a later tech-lead rewrite report (file not applied). A file for a merged or closed PR is no item. A failed retry gives a `needs-you:` line naming the PR, file, and command. **pass**. manage.md:854, :861-866.
8. The PR state is read first at each retry point. Merged or closed means delete with no PATCH. Scenario "owner merged between passes" yields deletion at the next Batch gate entry with no PATCH. **pass**. manage.md:857-858 plus :865-866 ("Closing means deleting that PR's stale-body files by exact path and logging the closure").
9. Auto-merge has exactly one added condition, and no checkpoint or graph field is added. **pass**. manage.md:877 is the only Auto-merge hunk.
10. Hunk placement. manage.md hunks fall only in the step 4 non-fast-forward sentences (:827-831), the new Stale PR body paragraph (:851-866), and Auto-merge (:877). "Both stops cover batch members only" and the blockers-before-push clause are untouched. Tech-lead step 5 is untouched. **pass**.
11. No INVARIANTS regressions, and tech-lead and manage agree. **pass** (see below).
12. CHANGELOG `## Unreleased` entry. **pass**. Every sentence holds against the prose. "the PR's merge or close also removes the file" is true at the next retry point.
13. Existing acceptance tests keep their assertions. **pass**. No file under `tests/` changed.

Bug-type regression record: the implementer recorded none. The ticket's Context says these are agent instructions with no executable test, and every criterion is a prose reading. I did not file this as a `test` finding, because no setup could produce such a test. ENG-031 review 1 and ENG-033 review 1 handled the same case this way.

Fix location: the ticket names the cause, the body rewrite ordered after all pushes with no rule for a partial-push stop. The fix lands there, in tech-lead step 3, and not in the manager's merge logic alone.

## Invariants touched

- **Rules agree across agents**: holds.
  - Both tech-lead.md (step 3, Report back) and manage.md (step 4, Stale PR body, Auto-merge) state the same file name, location, pushed-SHA list, and per-update rewritten/failed status.
  - I grepped agents/, commands/, pipelines/, references/, docs/, and README.md for non-fast-forward, "no PRs opened", stale-body, and Auto-merge qualification. The only other hits are:
    - tech-lead.md:29, :68, :71, :76: the other `no PRs opened` paths, where nothing is pushed and the meaning is unchanged.
    - manage.md:408 (Chore budget) and :925 (babysit): both defer to Auto-merge and pick up the new condition.
  - The front matter description is unchanged, as the ticket's Scope requires.
- **Merging stays gated**: holds. The only new gh calls are `gh api ... -X PATCH .../pulls/<n>` (body only) and `gh pr view <n> --json state`. Nothing adds `gh pr create`, `ready`, or `merge`.
- **Plugin paths stay portable**: holds. No plugin path added. The cross-reference "manage.md Batch gate, Stale PR body" names a section, not a path.
- **State upgrades are never skipped**: not triggered. The stale-body file is a report file, not a REPO.md field, a state file format, or a layout change. The ticket's On merge is none.

spec-checklist.md: all items applied. Contracts: no Key surface renamed, and no checkpoint field added. Scope: nothing out of scope implemented. Naming: OK. Engine invariants: as above.

## Lint

`commands.lint` was run through run.sh in the scratch and exited 0 (bash -n, py_compile, and shellcheck -S warning are all clean). The diff touches no script.

## Bot reconciliation

REPO.md has no `reviewBot` block, so I skipped this step.

## Conventions

- I compared the new paragraph with the sibling **Recorded PR head** paragraph (manage.md:843-849): same bold-lead paragraph shape, the same `gh` call form with `--hostname <host>` and "host and repo from `REPO.md`" as tech-lead step 5 (tech-lead.md:107-108), and the same "by exact path" deletion wording the repo uses elsewhere.
- The `needs-you:` line follows the Run log usage (manage.md:210-215).
- No ticket ids, factory pointers, or process history in shipped text.

## Non-blocking notes

1. CHANGELOG.md:10 has a blank line between the new entry and the next. No other Unreleased entry is separated this way, and in Markdown the blank line turns the list into a loose list. Delete the blank line.
2. manage.md:861-862: a failed retry logs a `needs-you:` line, and Auto-merge (:876) excludes a PR with an open `needs-you:` line. The paragraph says a later successful retry "closes the item" and logs the closure, but not that this closure also closes the earlier `needs-you:` line within the same run log. The reading that it does is natural, and how `needs-you:` lines close in general is not defined anywhere in manage.md (pre-existing), so this is a note.
3. A stale file can outlive its head in one edge case. Suppose a stale file exists, its retries keep failing, and a later tech-lead normal-path update pushes new commits but its own step 5 PATCH also fails. That report does not say the body was rewritten, so the old file stays and the next retry would apply a body written for an earlier head. A normal-path PATCH failure is out of the ticket's scope, and this needs two independent gh failures, so it is a possible follow-up only. One option: record the head SHA in the file and skip applying it when the head differs.
4. The Chore budget (manage.md:408) asks whether a PR "qualif[ies] for Auto-merge". Read literally, that is an Auto-merge consideration, so it would trigger a retry PATCH there too. This is harmless (an extra PATCH attempt), but it is a retry point the paragraph does not list.
5. The implementer's out-of-scope finding stands. scripts/drive-loop.sh:85's unchanged-pass fingerprint does not include `reports/pr-*-stale-body-*.md`, so a pass whose only change is a stale-body retry or closure may count as unchanged. Low priority.
6. tech-lead.md:98 runs past 100 columns. The file already has lines that long (:88), so this is not a finding.

## Coverage

- Reviewed in full:
  - agents/tech-lead.md: the whole "No blockers" section, Blockers found, Load, and Report back.
  - commands/manage.md: Run log, Final summary, Chore budget, Batch gate steps 1-5, Recorded PR head, Stale PR body, Auto-merge, Rebases, and Mode babysit.
  - CHANGELOG.md Unreleased.
- Greps for other statements of the rule: agents/, commands/, pipelines/, references/, docs/guide.md, README.md, scripts/.
- No UI in the diff, and `commands.preview` is empty, so the inspection did not run.
- No REVIEW.md at the repo root. REPO.md Review checklist: I applied Every diff and Engine prompts. Scripts, Bot, and Hook do not apply.
- Not runnable: the behavior is model-run prose, so every criterion was judged by reading against the scenarios the ticket names.

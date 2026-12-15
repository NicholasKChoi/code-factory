# ENG-236 ticket (report 3, re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-236-refresh-checks-failed-prs-after-base-moves.md

## Summary

ENG-236, "Give a checks-failed PR a fresh CI run once its base moved or its head changed" (Bug, scripts, high risk, ~150 LOC of business logic). It depends on ENG-234. It re-specs all five gaps in reports/ENG-236-spec-gate-2.md:

1. **Manager decisions were prose only (item 16).** Row selection, the failed-at-base-tip dedupe, and recording the head now all live in a new `merge.sh refresh <host/owner/repo> <pr> <project-dir> <base-branch> <base-tip>`. It reads the graph row through `graph.sh list` (milestone `none`, `in_review`/`awaiting_merge`), the latest decline (`checks-failed` carrying a head) and the run logs' `refresh:` lines. It writes `openPRs.<pr>.headSha` into `checkpoint.json` itself, by atomic replace, keeping all other keys.
   - It also records a head that already moved since the decline. This closes the case where its own push became visible only after its wait ran out.
   - Stdout forms are `refresh: #<pr> pushed|recorded at <tip> head <sha>` (exit 0) and `refresh: #<pr> failed at <tip>: <reason>` (exit 1). A skip prints nothing on stdout and exits 0. Usage errors exit 2.
   - manage.md step 0.5 only calls the script after the Behind PRs calls, applies the babysit-in-flight skip, logs the stdout lines, and handles exit 2 and a denied call.
   - Criteria now name tests that fail when the dedupe is dropped, when it ignores the base tip, when the head is not recorded (checked through `next.sh`), and when the row or class check comes after a `gh` call.
2. **Test-list contradiction ([mechanical]).** The stated fix is applied: every test the change touches is named, and the false "keep their assertions" examples are gone.
3. **Wait bound.** After the push it reads the head at most `CODE_FACTORY_REFRESH_READS` times (default 12), waiting `CODE_FACTORY_REFRESH_INTERVAL` seconds (default 5) before each read. Tests set both low.
4. **Byte budget.** The ticket's diff may not grow `manage.md` at all, so the budget holds in any merge order. It names the text to shorten (the Repeat rule's head-blind and final-class sentences, the Accepted cost paragraph) and keeps the step 0.5 text to a call plus a pointer to the script header. The implementer records the byte counts at the base and the tip.
5. **Ordering.** Covered under Overlap below.

The gate's notes are folded in too: `gh pr view` reads `state,headRefOid,baseRefName`, compare runs with two SHAs, and the Accepted cost names the cost of one push plus one evidence wait per base move.

Searches added the permission text that describes `merge.sh` to Scope: the `scripts/allow.sh` header, the `commands/init.md` `--with-merge` bullet, the `commands/upgrade.md` missing-rule cost entry, and the guide `PR` row. Also added: the manage.md `next` step 2 class list and the Recorded PR head paragraph.

There are 14 criteria in total. The run-time path was rechecked: `run-pass.py` hands off to a manager session whenever the base moves, so it needs no change.

## Diagrams

One Mermaid flowchart in read/act/record phases covering both triggers (changes a core control loop and crosses components): manager, `merge.sh refresh`, GitHub update-branch, `checkpoint.json`, `next.sh`, Auto-merge.

## Open questions

none

## Overlap

- **ENG-234** (dependency): it edits the same manage.md `next` step 2 bullet, the guide Fresh-session sentence, and `test_next.py` `MergePickTest`. Scope describes those as ENG-234 leaves them.
- **ENG-237**: it rewrites step 0.5's Behind PRs selection, Mode `merge` step 1's restatement of it, the guide `PR` row, and the same permission text. This ticket orders itself before ENG-237. It does not touch the Mode `merge` step 1 restatement, since step 1 already runs 0.5 whole. ENG-237's re-spec must add ENG-236 to its Depends on. I could not edit that ticket, and lint does not flag the pair because both depend on ENG-234.
- **Remaining ticket-lint warnings, left standing:**
  - `sibling-overlap` with ENG-224 to ENG-228 and ENG-233 on `commands/manage.md` and `docs/guide.md`. Both are REPO.md `hubFiles`, which get no dependsOn, and those tickets edit other sections.
  - `commands/upgrade.md` with ENG-224 and `tests/acceptance/test_load_budget.py` with ENG-233. Both tickets only name these files as searched or documented and edit neither.
  - `review-only` on the prose criterion for manage.md, guide, and permission text. That is prompt and doc text no test can run; every decision moved into the script has its own tested criterion.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-236-refresh-checks-failed-prs-after-base-moves.md
risk: high
questions: 0

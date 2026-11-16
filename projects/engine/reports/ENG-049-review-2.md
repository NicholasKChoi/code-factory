# ENG-049 review 2

- Branch: eng-049-retro-pick-reconciles-open-prs, tip 06cc700943c43e31ae010bac43f3b847dee44ea7
- Base: origin/main 9960960 (diff `origin/main...HEAD`, two commits: 86f9467, 06cc700)
- Mode: full review (as instructed; review 1 at ffe20c6 was NEEDS_SPEC)
- Verdict: **REQUEST CHANGES** (one text-only finding in CHANGELOG.md)

## Blocking findings

1. `CHANGELOG.md:16-19` - contract (text) - Two sentences in the new entry claim more than the diff does.
   - "`pipelines/retro.md` and `docs/guide.md` state that a pending retro blocks only the milestone pipeline": docs/guide.md:333-336 says only that a drive "stops when a milestone closes (retro), after merging the open standalone and docs PRs that qualify for auto-merge". It never says the retro blocks only the milestone pipeline. pipelines/retro.md:10-13 does say it.
   - "Before, open standalone and docs PRs sat unmerged until the owner ran the retro": running the retro did not merge them at the base either. Base Auto-merge is reached only from Batch gate step 5 (the PRs that batch opened) and from babysit GREEN, and a later `run` only reconciles. The defect the ticket fixes (ticket Context) is that the drive ended on the retro pick without reconciling or auto-merging them.

   Direction: replace lines 16-19, from "Before, open standalone" through "pipeline.", with exactly:
   "Before, a drive ended on the retro pick without reconciling or auto-merging them. Babysit's GREEN log line now names the PR and the head SHA. `pipelines/retro.md` states that a pending retro blocks only the milestone pipeline, and `docs/guide.md` says a drive merges the open standalone and docs PRs that qualify before it stops at milestone close."

   Facts that must survive: a before/after statement of the defect; the babysit GREEN line now names the PR and the head SHA; `pipelines/retro.md` states that a pending retro blocks only the milestone pipeline; `docs/guide.md` changed to describe the merge before the stop. Wrap at the entry's existing width, with a two-space continuation indent.

## Spec gaps (NEEDS_SPEC)

None.

## Acceptance criteria

1. (respec 1) Mode `drive` states the pass for both `retro` branches with a `milestone=none` row `in_review`/`awaiting_merge`, then reconcile 0.1-0.4, then Auto-merge over those rows only, before **milestone close** (manage.md:699, 743-756, 761): **pass**.
2. (respec 1) The table row covers both branches (manage.md:699), and `next` step 2 points from both (manage.md:625-626, 630-631). No sentence describes a drive `retro` that skips the pass: **pass**.
3. (respec 1) The candidate set, `openPRs` read only for the recorded head, and milestone rows never candidates (manage.md:748-751): **pass**.
4. (respec 2) Evidence per condition (manage.md:761-785). Checks require an exit 0 on the `headRefOid` read in the pass, and the recorded head is never taken as current (771-774). A logged GREEN counts only when `headRefOid` equals the recorded head and the GREEN SHA (775-777); otherwise there is a bounded `ci-wait.sh` run, `timeout 300` (5 minutes), with a matching Bash timeout (778-781). Pending or failing does not qualify (781-782). A reader cannot qualify a head that differs from every logged GREEN SHA without running ci-wait: **pass**.
5. (respec 2) ci-wait runs only with `babysit` true (778). With `babysit` false and no logged GREEN at the current head, the candidate does not qualify and goes to step 5 under Needs you (784-785, 791-793). Mode `babysit` "never watches CI on its own" (manage.md:1072) and `templates/REPO.md:57` are unchanged from the base: neither is in the diff, and `templates/` is not touched: **pass**.
6. (respec 2) The in-flight babysit skip (757-760). Not qualified stays as is (a draft stays draft), is logged `needs-you: #<n> not auto-merged: <reason>`, goes under Needs you, and the drive still ends on milestone close (791-794): **pass**.
7. (respec 2) A `not auto-merged:` line is never open for the pass's evidence, and the pass re-checks instead (765-767): **pass**. See note 1 for lines other Auto-merge callers write.
8. (respec 1) Merged means reconciled per Merges, and no Rebases step follows (788-790): **pass**.
9. (respec 1) The "A pick other than `run`" sentence names the exception: reconcile, then intake once (manage.md:181-184). The terminal-pick bullet places intake after the reconcile, once, and with no candidate before the drive ends, as today (177-180). The "picked by `next`" bullet defers to it (173-175). Step 6 (795): **pass**.
10. (respec 1) No re-evaluation, the next milestone does not start before the retro, and the retro never runs in a drive pass (796-799, 707-708): **pass**.
11. (respec 1) The interactive `next` is unchanged (745-746), and "A pick other than `run`" holds for every other pick (181-182): **pass**.
12. (respec 1) Auto-merge lists three callers (1038-1039). Its conditions, sequence, and denied handling are byte-identical to the base (the only hunk in that section is the callers paragraph). The pass adds no `gh pr ready` or `gh pr merge`, and launches no gate or babysitter (787): **pass**.
13. (respec 2) The scope of the retro block is the same in the drive paragraph (704-708), `next` step 2, Backlog intake, Auto-merge, and retro.md:10-13. retro.md is conditional ("in a drive with open standalone or docs PRs ... with none, it reconciles nothing extra"). My own sweep (below) found no untrue sentence in commands/, pipelines/, agents/, references/, docs/, templates/, or README.md. The implementer's report lists files and changes: **pass**.
14. CHANGELOG `## Unreleased` entry: **fail** (finding 1). The entry exists, but two of its sentences overstate.
15. Lint: **pass**. I ran `commands.lint` in the scratch (shellcheck present) and it exited 0. Acceptance and unit tests I did not run (review runs none); the implementer records 272 OK and 71 OK. No script or test changed.
16. No INVARIANTS.md regressions: **pass** (below).

Bug-type check: there is no regression-test record. The ticket's Cause states the pick logic is prose with no harness, and the diff changes no executable code. Not filed, as in review 1.

Review 1 findings carried by Rework 1: all landed. The headRefOid current head is at 771-777, the babysit-true gate at 778 and 784-785, the step 5 fixed form and never-open carve-out at 765-767 and 791-793, retro.md is conditional, and phases are named (752).

## Invariants touched

- Rules agree across agents: **holds**. The babysit GREEN line form (manage.md:1085-1086) matches the pass's reader (776). The `babysit` false statements stay true. Auto-merge's "stays draft" and the pass's "stays as it is (a draft stays draft)" reconcile.
- Merging stays gated: **holds**. Merges go only through Auto-merge, under unchanged conditions. The checks evidence is now tied to GitHub's head. No gate or babysitter launches from the pass.
- Plugin paths stay portable: **holds** (`${CLAUDE_PLUGIN_ROOT}/scripts/ci-wait.sh`).
- State upgrades are never skipped: **holds**. No REPO.md field, state file format, or layout changed. The GREEN line is run-log text.

## Bot reconciliation

REPO.md has no `reviewBot` block. Skipped.

## Non-blocking notes

1. Other callers' unqualified lines: Auto-merge's own "list it under Needs you with the reason" (manage.md:1055-1056, reached from Batch gate step 5 and babysit GREEN) has no fixed form. Real run logs in this project write it free-form, for example `needs-you: #31-#34 not auto-merged (requireChecks true, repo has no CI checks)` and `needs-you: #69 CI check fails ... not merged (requireChecks)`. Those lines do not match the pass's carve-out form `#<n> not auto-merged: <reason>`. No rule closes a non-stale-body `needs-you:` line, so a conservative manager reads them as open, and such a PR (for example #69 after its CI was fixed) is never auto-merged by the open-PR pass. This fails safe: the PR stays under Needs you, as at the base. The ticket scopes the carve-out to step 5, and review 1 noted the broader no-closure gap as pre-existing. Backlog candidate: give Auto-merge's Needs-you listing the same fixed form for every caller, and decide whether it is open for every caller.
2. With `autoMerge.maxMergeRisk` empty, nothing gates the pass on it, unlike Batch gate step 5 ("when ... is set", manage.md:971). It would still run up to 5 minutes of `ci-wait.sh` per candidate and log a `not auto-merged` line for each, though nothing can merge. Consider "only when `autoMerge.maxMergeRisk` is set" on step 3.
3. The babysit GREEN line logs the recorded head, while `ci-wait.sh` watched GitHub's head at that moment. If the two differed during babysitting, the line names a SHA that was not the one checked. The pass's `headRefOid == recorded == GREEN SHA` test makes this safe unless the PR head later returns to that exact SHA. Logging `headRefOid` read after exit 0 would close even that. The ticket left the choice to the implementer.
4. Log-line shape: the new `#<PR> babysit: GREEN at <SHA>` and `open-pr: #<n> skipped (...)` lines are exact forms, while existing logs write `babysit #57: ESCALATE (...)`. The pass matches only the new form, so a GREEN written in the habitual shape is not evidence (this fails safe).
5. Step 5's "with `questionBoard` true it becomes a handoff item only where Handoffs says so": Handoffs files everything under Needs you, so in practice every such line becomes a handoff (deduped by `$B list`). The sentence is accurate; "only" just reads as a limit that is not there.

## Coverage

- Reviewed in full: the diff of CHANGELOG.md, commands/manage.md, docs/guide.md, and pipelines/retro.md. In manage.md I also read the Manager lock phases, Run log, Final summary, Backlog intake, `next`, `run` step 0, `drive` and Handoffs, Batch gate step 5, Recorded PR head, Stale PR body and its open rule, Auto-merge, Rebases, `babysit`, and `retro`. I also read scripts/ci-wait.sh.
- Sweep (my own grep): terminal, milestone close, retro pick/pending/block, watching CI, and auto-merge across README.md, docs/, pipelines/, agents/, references/, templates/, commands/init.md, and commands/upgrade.md. Nothing is made untrue apart from finding 1.
- Applied: INVARIANTS.md (Rules agree, Merging stays gated, Plugin paths; State upgrades checked, no template touched); spec-checklist.md (all items); LESSONS.md (its one entry has Paths scripts/** and migrations/**, which do not match); REPO.md Review checklist (Every diff, Engine prompts). No REVIEW.md exists. Style sources: CLAUDE.md, references/common.md.
- I checked the project's run logs for real `needs-you:`/babysit line shapes (notes 1 and 4).
- UI inspection: not applicable (`commands.preview` is empty, and there is no UI).
- Not run: unit and acceptance tests (review does not run them).

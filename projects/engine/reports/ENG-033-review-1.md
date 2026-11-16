# ENG-033 review 1

- Branch: eng-033-tested-same-head-in-review, tip 023d680 (one commit)
- Base: origin/main (ENG-031 is `integrated`, so not stacked)
- Diff: commands/manage.md (+21/-4), CHANGELOG.md (+7)
- Mode: full review (first review)

## Verdict: REQUEST CHANGES

One blocking text-only finding. Everything else passes.

## Blocking findings

1. `commands/manage.md:782` - contract (text) - The sentence "Batch membership keeps the rule above; a candidate does not satisfy it." contradicts the rule it points to. Every `tested` dependency of a batch member is a candidate (line 779-781: "any `tested` task of the same standalone or milestone group, whether it ends up a batch member, ..."), and the membership rule at line 763 says a dependency "in the batch" satisfies it. Read literally, "a candidate does not satisfy it" means a `tested` lower batch member does not satisfy its upper's membership, so no stacked batch of `tested` tasks could form. The ticket only means that being a candidate is not a membership ground in its own right. This is the kind of inversion that looks correct and that a headless manager can apply literally. Direction: replace the sentence with exactly:
   "Batch membership keeps the rule above; the candidate wording does not apply to it."
   Facts kept: membership keeps the rule above (ENG-031's "in the batch or `integrated`" plus base-only), and candidacy is not a membership ground. Fact dropped: the literal "a candidate does not satisfy it", which is the defect. The replacement text is the ticket's own Scope wording.

## Spec gaps

None.

## Acceptance criteria

- (respec 1) Same-head task whose dependencies satisfy the skip rule becomes `in_review` in step 1, with no push or gate agent, and leaves the batch: **pass**. manage.md:777-790 ("set a skipped task `in_review` at once", "no agent runs and nothing is pushed", "It leaves the batch: it is not passed to simplify, suite, or tech-lead").
- (respec 3) The skip's dependency rule is `integrated`, a candidate, or `in_review`/`awaiting_merge` with an open PR at its tip; candidate is defined once, for the skip only; there is no update requirement; membership keeps ENG-031's wording; a `rework` dependency leaves the task `tested`: **pass, pending finding 1**. manage.md:777-783. The membership half is stated, but the sentence that states it contradicts the membership rule (finding 1). Rework reading: not `integrated`, not a candidate, not `in_review`/`awaiting_merge`, so "stays `tested` and unbatched" (line 783).
- (respec 1) Bottom-up order. Scenario "lower same-head, upper update": lower is skipped and set `in_review`. Upper is an update whose dependency is `in_review` with an open PR, a tip equal to the recorded head, and no dependency in the batch, so it is base-only (line 763-767). The batch is the upper alone with the lower as base only: **pass**. manage.md:784-786.
- (respec 2) Scenario "both same-head": lower skipped first. Upper's dependency is then `in_review` at its head (and was a candidate), so upper is skipped too. All are skipped, so the gate ends with no simplify, suite, tech-lead, or auto-merge: **pass**. manage.md:784-790.
- (respec 3) Scenario "lower update, upper same-head": upper's dependency is a candidate, so upper goes `in_review` in step 1. Lower is pushed by tech-lead, and step 4's unchanged "When an update push moved a branch that has open PRs above it outside the batch, rebase them (Rebases)" (line 823-824) covers the upper: **pass**.
- All-skipped batch runs no simplify, suite, tech-lead, or auto-merge: **pass**. manage.md:789-790.
- (respec 1) Step 4's human-stop and non-fast-forward clauses cover batch members only: **pass**. manage.md:830-831 ("Both stops cover batch members only: a task skipped in step 1 is already `in_review` and stays so."), placed after both clauses.
- (respec 1) Doc search finds no statement that leaves a skipped task `tested`, and every statement of the skip agrees: **pass**. I ran `grep -rn` over commands/ agents/ pipelines/ references/ docs/ README.md for skipped / recorded head / stays `tested` / pending batch. The skip is stated only in manage.md step 1, after step 5 (line 838-839, agrees and names the status change), and in run step 5 (line 669-671). The gate table row at line 420 and `next` step 2 (lines 617, 623) stay true, as the ticket says.
- (respec 1) No manage.md hunk outside the Batch gate unless a grep hit required it and the report names it; step 4's push transitions and `headSha` recording are unchanged: **pass**. The one hunk outside the gate, Mode `run` step 5 (line 669-671), is named in implementer report 1 with its reason, and it is required. At the base, step 5 launches the gate only on a batch whose dependencies are in the batch, `integrated`, or base-only *for an update task*. A same-head task above an `in_review` dependency matched none of these, so the gate never ran for it and the bug would persist. That launch condition is a statement that leaves a skipped task `tested`, so it falls under the ticket's grep bullet. Step 4's push and `headSha` text is unchanged; the only addition is the sentence at line 830-831.
- (respec 1) `commands.lint` and `commands.unit` pass; CHANGELOG has an entry: **pass**. Lint exit 0 (shellcheck present). Unit: 71 tests, OK, 18 skipped (discord.py absent). The entry is under `## Unreleased`.
- No INVARIANTS.md regressions: **pass** (below).

## Invariants touched

- Rules agree across agents: **holds, pending finding 1**. The three statements of the skip (step 1, run step 5, after step 5) agree. ENG-031's membership rule (line 763-772) is unchanged in text. The step 4 rebase rule is untouched. The `next` pick and the Drained condition keep working, because a skipped task leaves `tested`. Finding 1 is a contradiction inside step 1 itself.
- Merging stays gated: **holds**. The change adds no push, PR create, ready, or merge. A skipped task's PR and `headSha` are left as they are, and auto-merge does not run for an all-skipped group.
- Plugin paths stay portable: **holds** (no paths added).

## Ticket type (Bug)

- Fix location: it lands at the cause the ticket names (step 1's skip sentence and the restatement after step 5), plus the run step 5 launch condition that also blocked the fix.
- Regression test record: there is none. The ticket's Context states manage.md is prose with no executable check, and every criterion is a reading. Not filed as a `test` finding, since no test can exist for this surface.
- Pre-existing tests edited: none.

## Bot reconciliation

REPO.md has no `reviewBot` block; skipped.

## Non-blocking notes

- `commands/manage.md:670-671`: the run step 5 edit left a short ragged line ("would skip. Launch it as soon as such a batch" / "exists, ..."). Also, "such a batch" now follows "any `tested` task step 1 would skip", which is not a batch. A reflow would read better.
- `CHANGELOG.md:11`: the new entry is followed by a blank line, while the existing entries are contiguous. This makes the list loose in rendered markdown.
- `commands/manage.md:847-848` (pre-existing, unchanged) says "a dependency's PR whose task is not itself a batch candidate". The step 1 paragraph now defines "candidate" with a skip-only meaning, so the two uses of the word can be confused. The fill rule still covers the skip's dependency check ("also for a dependency's PR"), so behavior is right.
- By the ticket's design, a same-head upper task whose candidate dependency stays `tested` and unbatched (for example, its own dependency is in `rework`) is set `in_review` while the lower stays `tested`. The same holds when a lower update member is later bounced by suite or a human-stop. Step 4's rebase rule and Rebases cover the later move. This is spec-intended (Scope, "whether it ends up a batch member, is skipped, or is left unbatched"), so it is noted only.

## Coverage

- Read: ticket, implementer report 1, REPO.md (Review checklist: Every diff, Engine prompts), INVARIANTS.md, spec-checklist.md, LESSONS.md (its one entry is for scripts/migrations, not applicable), CLAUDE.md style rules, manage.md Mode `next`, `run`, `drive`, the whole Batch gate, and Recorded PR head; the gate table rows at line 420-421.
- Checklist: no REPO.md field, state format, or layout change, so no migration is needed. No plugin path is added. The CHANGELOG entry is present. Engine prompts: each new step is run by the manager in Batch gate step 1 and reads the row status, the branch tip, and `openPRs.<PR>.headSha`, which the Recorded PR head rule fills before step 1. It needs no input that the launch does not provide, and it is headless-safe.
- Spec checklist: Contracts, Scope (no Out-of-scope item implemented), and Naming checked; Engine invariants checked above.
- No milestone design (Milestone `none`). UI inspection: not applicable (no browser UI; `commands.preview` empty).
- No LSP; this is a prose change.
- Not run: acceptance tests (per gate rules).

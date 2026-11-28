# ENG-165 review 8

Branch eng-165-chore-type-mismatch, tip 7ccb92aac4cf6b9996c75d4e5c40271d64086ce8, base origin/main (e385c63).
Full review of the whole branch against the Re-spec 1 ticket. Review-4 returned NEEDS_SPEC, and the
re-spec then rewrote Scope and every criterion, so delta mode does not apply.

**Verdict: APPROVE**

## Blocking findings

None.

## Spec gaps

None. Both review-4 gaps are closed:
- Gap 1, the mismatch report had no handler. The ticket agent now retypes the Chore itself.
  `agents/ticket.md` Write sends the only case with no Type (standalone, new behavior) into the
  existing "needs a design decision" sentence. `pipelines/standalone.md:50` already handles that
  report: no row, delete the ticket file, keep the BACKLOG item and drop its tag, file a triage
  question. `pipelines/milestone.md` needs no change because the written ticket carries the Type.
- Gap 2, a re-spec could not change Type. `agents/ticket.md` Re-spec step 3 now folds a "not a
  Chore" finding in through the Write rule. The standalone new-behavior case becomes an `owner:`
  Open question (the template format) and goes through the existing Owner answers routing.

## Acceptance criteria

1. Standalone chore, message wrong today -> Bug, Milestone `none`, report names the retype: **pass**.
   Evidence: agents/ticket.md Write first sub-bullet ("write a Bug under every Bug rule (cause in
   Context, a regression test or prose-only scenario criterion, the `Docs:` line)") and "The report
   states the launch Type, the written Type, and the Scope change that forced it." This pairing
   matches ticket-lint.py:347 (a Bug must have Milestone `none`).
2. Standalone chore, new owner-visible output -> no ticket, reported as needing a design: **pass**.
   Evidence: the second sub-bullet ("so it needs a design decision. Report it instead of writing it")
   points to the unchanged standalone sentence at agents/ticket.md:109-111. The words "needing a
   design" match standalone.md:50, so the report lands in the existing path. That path keeps the
   BACKLOG item (tag removed, triage question filed).
3. Milestone outline launched as Chore -> Feature, same Milestone: **pass**. Evidence: the third
   sub-bullet. A milestone Chore must already cover a criterion (templates/ticket.md Milestone
   comment), so a Feature row loses nothing.
4. Re-spec of a Chore in needs_spec on an item-13 gap or a review "not a Chore": **pass**. Evidence:
   agents/ticket.md Re-spec step 3 new paragraph. The ticket is rewritten with the corrected Type,
   and the standalone new-behavior case gets an `owner` Open question with only re-spec-executable
   choices. The base had no leave to change Type: the base Write says "`Type` and `Milestone` come
   from the manager", and base Re-spec mode says nothing about Type.
5. spec-gate item 13 pairing; `mechanical` definition unchanged: **pass**. Evidence:
   agents/spec-gate.md:98-101. The diff touches only those 4 added lines, and Report back
   (lines 128-137) is untouched. The `owner` mark for standalone new behavior agrees with
   spec-gate.md:74 ("needs a design decision is an `owner` gap").
6. Bug checks read the ticket file's Type: **pass**. Evidence: pipelines/standalone.md:27-29 and
   commands/manage.md:857. Consistent with the readers that already read the file:
   scripts/run-pass.py:288 `ticket_type` and scripts/pr.sh:80.
7. The same kinds of change in ticket.md, spec-gate.md, and review.md; review.md untouched: **pass**.
   ticket.md: "rendered output, a message, owner-visible script output ... or edit a pre-existing
   test assertion". spec-gate.md: "rendered output, a message, owner-visible script output, or a
   pre-existing assertion". review.md:117-120: "no behavior the owner sees changes and no
   pre-existing test assertion changes". agents/review.md is not in `git diff --name-only`.
8. Implementer report quotes base prose (file and SHA) and changed prose per scenario: **pass**,
   with a note. implementer-7 quotes the base Write Chore sentence (agents/ticket.md at e385c63) and
   the changed prose for all four scenarios. For scenario 4 it describes the base Re-spec mode
   instead of quoting it; the absence of a rule cannot be quoted. It does not quote the base
   "come from the manager" sentence, which is the base text that decides scenario 4.
9. Prose only, no script or test touched, lint passes: **pass**. The changed files are CHANGELOG.md,
   agents/spec-gate.md, agents/ticket.md, commands/manage.md, and pipelines/standalone.md. I ran
   `commands.lint` through run.sh: exit 0, no output (shellcheck ran clean).
10. One CHANGELOG `## Unreleased` entry describing the end state: **pass**. I reread CHANGELOG.md:5
    against the whole branch diff, and every clause matches the diff: the retype pairing,
    design-report vs `owner` question, item 13 marking, the Bug checks reading the file Type, and
    review staying as the backstop.
11. No INVARIANTS.md regressions: **pass** (see below).

Chore check (review's Chore bullet): no owner-visible behavior of the product changes, and no
pre-existing test assertion changes, because no test is touched. Engine prompt-only Chores are the
repo's established practice (ENG-024, ENG-025). Pass.

Mutation record: n/a, because the diff adds or changes no tests. This is a Chore, so no Bug regression record is needed.

## Invariants touched

- Rules agree across agents (agents/**, commands/**, pipelines/**): **holds**.
  - What the ticket agent returns now matches what the manager expects in each case: a ticket file
    with the corrected Type, a "needing a design" report (standalone.md:50), or an `owner:` Open
    question (Owner answers routing).
  - I grepped agents/, commands/, pipelines/, references/, docs/guide.md, README.md, and
    templates/ticket.md for Chore and Type statements. They all agree: the launch Types at
    standalone.md:22 and milestone.md:161 state only the launch Type, the triage rule at
    manage.md:329-330 already sends new behavior to milestone, and the chore budget and the
    acceptance-test skip (manage.md:677, :709) read the ticket file.
- State upgrades are never skipped: holds (no template, REPO.md field, or state format change).
- Merging stays gated: holds (no gh pr call).
- Plugin paths stay portable: holds (no paths added).

## spec-checklist

- Contracts: ok. Agent verdict words and the `owner`/`designer` Open question marks are unchanged.
- Scope: ok. Nothing out of scope is implemented: review.md, milestone.md, templates/ticket.md,
  ticket-lint.py, and the standalone.md "over ~400 lines" paragraph and Sibling paths bullet are all
  untouched. No invented constants.
- Naming: n/a.
- Engine invariants: item 1 ok (above). The other items are n/a.

## REPO.md Review checklist

- Every diff: no REPO.md field change. No `${CLAUDE_PLUGIN_ROOT}` paths were added. Rule
  consistency was checked as above. The CHANGELOG has an entry.
- Engine prompts: every new step was traced to its actor and inputs. The ticket agent has the launch
  Type and Milestone in its prompt. On re-spec it gets the findings. The manager's Bug check reads
  the ticket file it already opens for ticket-lint. Nothing needs a dialog or a write outside the
  state dir.

## Bot reconciliation

REPO.md has no `reviewBot` block; skipped.

## Non-blocking notes

- Over-wide lines: commands/manage.md:857-858 is about 139 columns and pipelines/standalone.md:29 is
  about 122, while the nearby lines wrap at about 100. These are cosmetic: manage.md already has 124
  lines over 105 columns, and the owner kept long-line rewraps out of scope (ENG-023). Reflow them if
  the branch is touched again.
- agents/ticket.md Write, second sub-bullet: "as the sentence below says". The sentence that
  directly follows is the report sentence and then the Docs sentence. The intended target is the
  standalone "needs a design decision" sentence two sentences down. A reader finds it, but naming it
  ("as the standalone sentence below says") would be clearer. Also, "The report states ... the
  written Type" does not fit the report-only case. Neither changes behavior.
- The first commit (8643019) body still describes the superseded behavior ("reports the mismatch
  instead of writing the Chore"). This is harmless under squash merge (`autoMerge.method: squash`;
  pr.sh writes the PR body).

## Coverage

- Reviewed the whole branch diff (5 files). For context I read:
  - agents/ticket.md: Write, Re-spec mode, Bug rules.
  - agents/spec-gate.md: items 3, 7, and 13, and Report back.
  - agents/review.md: the Chore bullet.
  - pipelines/standalone.md (whole file) and pipelines/milestone.md `## 3 tickets` and `## 4 questions`.
  - commands/manage.md: Owner answers, the Re-spec route, the acceptance-test skip, and the chore budget.
  - templates/ticket.md Type, Milestone, and Open questions.
  - scripts/ticket-lint.py Type and Milestone checks, scripts/run-pass.py `ticket_type`, and scripts/pr.sh Type parsing.
- Unit tests not run: there is no code change, and the implementer recorded 113 OK. The acceptance suite was not run (it belongs to acceptance-test, which skips Chores).
- UI inspection: not run (`commands.preview` is empty; no UI).
- LSP: not used (prose diff).
- REVIEW.md: none at the repo root. The LESSONS.md CHANGELOG entry was applied (criterion 10). The other LESSONS entries' paths are not touched.

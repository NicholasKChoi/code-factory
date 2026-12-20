# ENG-247: Batch gate steps 2 to 4 and Stale PR body read as routing tables

- **Type**: Chore
- **Component**: commands
- **Milestone**: M6
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none (prose only; no external behavior is relied on)
- **LOC estimate**: ~0 business logic; prose in commands/manage.md, about -2.7 KB (Batch gate steps 2 to 4 are 13.1 KB and Stale PR body 1.9 KB at c04359b)
- **Depends on**: none
- **On merge**: none
- **Source**: M6 criteria M6.2, M6.6; plans/M6.md outline B2; design/M6.md Byte targets (Batch gate row) and Behavior rules "manage.md shrink"

## Context

`commands/manage.md` Batch gate steps 2 (Simplify), 3 (Suite), 4 (Tech-lead) and **Stale PR body** restate what `scripts/simplify-proof.sh` and `scripts/stale-body.sh` headers already define (exit meanings, output lines, which calls run when), and spell outcomes as long prose. M6 needs the file at or under 120,000 B, and this ticket owns its share of the cut. It is prose only and changes no behavior the owner sees or any script, so it is a Chore.

## Scope

All edits are in `commands/manage.md`; no script, test, or other prompt file changes.

- Step 2 (Simplify) and its **Proof check**: replace the restated `simplify-proof.sh` contract (the proof line kinds, the output lines, the exit-code list) with a pointer ("its header is the contract") plus a routing table of exit code to the manager's action (pass, relaunch, stop, error), and make the relaunch rules one short statement instead of repeating the first-run rules. Keep what only the manager decides: when no simplify runs (`simplify: none`), the brief's contents, the fork-point rebase-onto recipe the simplify agent runs, recording each member's tip after each run, the stop-wins-over-relaunch rule, and Needs you filing.
- Keep verbatim in meaning the brief sentence that bars deleting or merging a sentence in `agents/`, `commands/`, `pipelines/`, or `references/` that states a rule, an exception, or a pointer to one (a copy in another reader's file is that reader's only statement of it; design Behavior rules, last row). The brief is the simplify agent's only copy of the rule.
- Step 3 (Suite): one routing table keyed by the suite verdict and each `fail:` class (stale-test, impl-defect, spec-gap, environmental), BLOCKER, and `environment: mismatch`, preserving today's routes.
- Step 4 (Tech-lead): turn the re-check outcomes (move, no move, human-stops, the one suite re-run) and the per-verdict outcomes (OPENED, NEEDS_HUMAN_REVIEW with and without a push, NEEDS_SPEC, NOT_LINEAR, EMPTY) into routing tables; the two "rebase the PRs above, else start babysitting once per stack" passages are stated once and pointed to from the other. **Record origin's tip** keeps its rule (run `checkout.sh task` per pushed task bottom-up; a non-zero exit or a tip other than the pushed head goes under Needs you) in fewer words, pointing to `checkout.sh`'s header for the replay-guard mechanics.
- **Stale PR body**: keep the pointer to `stale-body.sh` ("its header is the contract"), the never-delete / never-PATCH / never-write-a-line rule, and one line per call point (tech-lead returns, Batch gate entry, Auto-merge consideration, Final summary, owner replaced a body) with the subcommand it runs; drop restated detail the header carries.
- Out of scope sections: step 1 and **Recorded PR head** (another M6 ticket owns them), step 5 and the Auto-merge, babysit, and Open-PR pass text (another owns them), and every other section. Do not rename the headings `Batch gate`, `Proof check`, `Record origin's tip`, or `Stale PR body`, or move them: other text points at them (manage.md Final summary and Auto-merge, Open-PR pass; `agents/tech-lead.md` line naming Stale PR body; the `scripts/stale-body.sh` header).
- Searched sites that stay true and need no edit: `agents/tech-lead.md` (names "manage.md Batch gate, Stale PR body"), the `scripts/stale-body.sh` and `scripts/simplify-proof.sh` headers (name the manage.md sections only), and `agents/rebase.md` (states its own fork-point rule). No doc, README section, or test states these steps; no test may assert this wording (CLAUDE.md).
- Run `python3 -m unittest discover -s tests/acceptance -p 'test_load_budget.py'` and the same with `-p 'test_allow_coverage.py'` before commit (CLAUDE.md). Every script call the prose keeps stays alone in its own Bash call shape, as before.

**Out of scope:** any script or test change, step 1, step 5, Recorded PR head, lowering `MANAGE_LIMIT`, changing any gate decision or outcome route.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Pre-existing tests keep their assertions; `test_load_budget.py` and `test_allow_coverage.py` pass.
- [ ] Batch gate steps 2 to 4 and Stale PR body together are about 2.7 KB smaller than at c04359b (13.1 KB and 1.9 KB there); the implementer's report records the before and after byte counts of those sections and of the whole file.
- [ ] Every outcome route of steps 2 to 4 at the base still has exactly one statement in the result: each `simplify-proof.sh` exit (pass, relaunch, stop, error), each suite verdict and `fail:` class, each re-check outcome and human-stop, each tech-lead verdict, and each Stale PR body call point; review compares the base and the new text route by route and files a finding for any lost or changed route.
- [ ] The simplify brief still tells the agent never to delete or merge a rule, exception, or pointer sentence in `agents/`, `commands/`, `pipelines/`, or `references/`.
- [ ] The text no longer restates the proof line kinds, the `missing` / `rerun` / `rebase` output lines, or `stale-body.sh`'s per-subcommand behavior, and points to the script headers instead; review checks this against the headers.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Rework 1 - 2026-12-20 (review, text)

Source: reports/ENG-247-review-4.md; bounced tip: ff653878e41c7c6a0d32673ecf47b6034b351107

### Findings
- commands/manage.md:1690: step 2 says every other member is trimmed and also that the brief names each `skip` member as not trimmed; the base sentence "It trims only `trim` members" was dropped, so the two conflict.

### Required fixes
- [ ] commands/manage.md:1690 - (text) Replace "Every other member, an update task with no member above it or only new tasks above it included, is trimmed; an update task's trim is a commit on its tip, so tech-lead's plain push of it is a fast-forward. The brief names each `skip` member (step 1 Risk) as not trimmed, but still rebased onto a moved member below it." with exactly: "Every other member, an update task with no member above it or only new tasks above it included, is trimmed, except that the brief names each `skip` member (step 1 Risk) as not trimmed but still rebased onto a moved member below it; an update task's trim is a commit on its tip, so tech-lead's plain push of it is a fast-forward."

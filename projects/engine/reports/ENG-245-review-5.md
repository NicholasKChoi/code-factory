# ENG-245 review 5

- Branch `eng-245-review-bar-traced-prose`, tip `32f07bd76cf57ce43a3ac0471fbd24cb3dd0a864`. Base `origin/main`. Full review, first pass.
- Diff: one commit, `agents/review.md` Bar paragraph (lines 197-202), +6/-2 lines. Prose only.

## Blocking findings

None.

## Acceptance criteria

1. Pre-existing tests keep their assertions; `test_load_budget.py` and `test_allow_coverage.py` pass: **pass**. The diff touches no test file. I ran both in the review scratch as part of `commands.lint`: 4 tests OK and 19 tests OK.
2. The Bar paragraph names a traced defect in a prompt line the diff adds or changes as counting as reproduced, with its blocking `correctness` finding; checked against the issue's three cases: **pass**. `agents/review.md:197-201` says that for agent, command, pipeline, or reference prose the diff adds or changes, "a trace is the reproduction" (quote the line, name the scenario, say what the reader does wrong), and that such a defect "counts as reproduced". The sentence before it makes a reproduced defect a blocking `correctness` finding with a `criterion: new:` line. The three cases:
   - ENG-236-review-10 (the `commands/manage.md:1255` refresh call had no Bash timeout, in a line that diff added): the reviewer quoted the line and traced the scenario (60 s of waits plus up to 14 gh calls against the 2-minute default). That is a trace under the new text, so it would now block. Covered.
   - ENG-239-review-8 note 2 ("I could not reproduce this, since no test runs the manager"): the new text's "nothing runs, so a trace is the reproduction" answers that reason directly. The note's scenario (a malformed babysitter report with no verdict word takes the quiet route) is concrete and production-reachable. Covered. Its other reason, "the behaviour follows the ticket", is left to the Verdicts rule (a contract that contradicts itself is NEEDS_SPEC). See note 1.
   - ENG-226-review-12 (crashed logs re-summarized each sweep, plus `lock.sh status` with no timeout, `bot/run.py:568` and `scripts/drive-end.py:82`): this is code, not prose, so the new sentence does not reach it. The base sentence "(a probe, an input, a trace)" already counted a trace for code, and the ticket puts changing how review treats code defects out of scope. The new text does not change this case. See note 2.
3. The "suspicion you could not reproduce" non-blocking route and the production-reachable-input condition remain in the Bar: **pass**. Lines 195-197 keep the condition unchanged, line 201 applies it to traced prose ("the same production-reachable-input condition"), and line 202 keeps the suspicion route and adds untraceable prose to it.
4. No INVARIANTS.md regressions: **pass** (below).

Ticket Type Chore: nothing the owner sees changes (the edit governs a reviewer agent), and no pre-existing test assertion changes. Holds.

## Invariants touched

- Rules agree across agents (agents/**): **holds**. I grepped `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, and `README.md` for reproduce, producer rule, and non-blocking note. The reproduce rule is stated only in the review.md Bar. `agents/review.md:189` ("Unsure means a non-blocking note") agrees, since a traced defect is not unsure. `agents/tech-lead.md:58-66` (producer rule) is tech-lead's own correctness-blocker condition. Review cites it only to define a reachable input, and the new text does not restate or change it. `agents/implementer.md:177`, `agents/debugger.md:64`, `agents/ticket.md:50`, and `references/common.md:253` use "reproduce" for other subjects. `commands/manage.md:957` routes review's blocking findings into rework, so the new blocking route fits it.
- Merging stays gated: **holds**. The diff adds no gh call.
- Plugin paths stay portable: **holds**. The diff adds no path.

Spec-checklist: Contracts (no Key surface touched), Scope (nothing from Out of scope; ticket Out of scope respected: no other Bar rule, tech-lead, spec-gate, or script changed), no open question, Naming (n/a), Engine invariants (as above): all hold.

## Mutation record

`mutation-items.sh check <task checkout> origin/main ENG-245-implementer-4.md` printed nothing and exited 0. The diff adds or changes no test, so there are no items and the hash is current. No acceptance-test report exists (Chore), so neither `--skip-hash` nor `--skip-item` applies.

## Doc claims

All three implementer Doc claims match the text at the tip (`agents/review.md:197-202`). The "same `criterion: new:` fix direction" and "same production-reachable-input condition" refer back to lines 194-197 of the same paragraph, which state both.

## Linter

`commands.lint` ran in the review scratch: `bash -n`, `py_compile`, shellcheck (present; no output), `test_allow_coverage.py` (19 OK), `test_load_budget.py` (4 OK), and `migration-check.sh` (no output). Exit 0, no issues.

## Bot reconciliation

`REPO.md` has no `reviewBot` block. Skipped.

## Conventions

- The new lines wrap at 96-108 characters, the same as the rest of the paragraph (lines 193-196 are 99-106).
- No REVIEW.md at the repo root. The LESSONS.md entry for `agents/**` covers script contracts and does not apply. Exemplars cover no prompt files.
- Shipped-artifact hygiene: the commit message and the prose hold no ticket ids or factory pointers.

## UI inspection

Not run: `commands.preview` is empty and the diff has no browser UI.

## Non-blocking notes

1. Issue #335 also proposed "When the ticket's Scope dictates the defective text, the verdict is NEEDS_SPEC". The ticket's Scope leaves that out. The Verdicts section already sends a self-contradicting contract to NEEDS_SPEC, but a reviewer in the ENG-239 situation could file a prose defect the ticket dictated as REQUEST_CHANGES with `criterion: new:`, and the implementer would have to depart from the Scope text. If that comes up, it could be a follow-up.
2. ENG-226-review-12 note (case 3) concerns code (`bot/run.py:568`, `scripts/drive-end.py:82`), not prose, so the ticket's Context is wrong to group it with the prose cases. The new sentence "For a line of ... prose ..., nothing runs, so a trace is the reproduction" could be read by contrast as meaning a code trace is not enough. The base clause "(a probe, an input, a trace)" still says otherwise. Changing the code rule is out of scope.
3. `agents/review.md:201-202`: "for code the diff does not touch, or a suspicion you could not reproduce, or for prose you cannot trace" has uneven parallelism (the second "or for" also breaks the list's shape). It is readable and the meaning is clear.
4. The commit subject uses `fix:` on a Chore ticket. This is cosmetic, and the PR squash title can differ.

## Coverage

- Reviewed: the full diff; `agents/review.md` Bar and Verdicts at the tip; `agents/tech-lead.md:50-85`; issue #335 body; ENG-236-review-10, ENG-239-review-8, and ENG-226-review-12 (the cited notes); repo-wide grep for the rule's subjects.
- REPO.md Review checklist: Every diff applied (no REPO.md field or format change, no migration needed, no plugin path, rule consistency checked above). Engine prompts applied: the rule is run by the review agent itself, reads only the diff it already has, and needs no new input or interactive step. Scripts, Bot, Hook, and Shared code do not apply.
- LSP: not applicable (prose).
- Not reviewed: nothing.

## Verdict
verdict: APPROVE
tip: 32f07bd76cf57ce43a3ac0471fbd24cb3dd0a864

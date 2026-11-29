# ENG-179 review 4

- Branch: eng-179-ticket-agent-doc-search-and-test-case; tip cca24308822e4b21af0390059358f0d695867b81; base origin/main
- Mode: full review (first review of this ticket)
- Diff: `agents/ticket.md` only (+6/-1), one commit

## Blocking findings

None.

## Acceptance criteria

1. Pre-existing tests keep their assertions; no script, template, or test file changes: **pass**. `git diff --name-only origin/main...HEAD` lists only `agents/ticket.md`. `commands.lint` exits 0. `mutation-items.sh` prints no items.
2. The Lint doc-and-comment search names the code repo's source doc comments as a target: **pass**. `agents/ticket.md:273-275` adds "The search for docs and comments the change makes untrue also covers the code repo's own source files (doc comments, docstrings, header comments at the seam, usage text) that name what the change alters." The directory list for rule-exception statements is unchanged, as Scope requires.
3. Write states each test criterion names a case that fails at the base, in agreement with spec-gate item 13: **pass**. `agents/ticket.md:156-158`. It quotes item 13's "case already holds at the base" (`agents/spec-gate.md:101`) correctly, and "leaves the test's setup to the implementer" matches both the "Do not dictate a test's setup" bullet (`agents/ticket.md:179`) and item 13's "Do not check whether a test criterion's setup can fail" (`agents/spec-gate.md:99`).
4. No INVARIANTS.md regressions: **pass** (see below).

## Invariants touched

- Rules agree across agents: **holds**. I grepped agents/, commands/, pipelines/, and references/ for statements of both rules. Base-failing case: `agents/ticket.md:51` (Bug regression test fails at the base), `agents/spec-gate.md:99-102`, and `agents/review.md:193` all agree. `references/common.md:184` is about assertions on pre-action state, a different subject that does not conflict. Doc search: `agents/spec-gate.md:90-92` (item 11 names code comments at the seam) and `agents/ticket.md:152-155` (Write bullet: "usage text, comments at the seam") agree with the widened Lint search. No other file lists the Lint search directories.
- Merging stays gated: **holds**. No gh call was added.
- Plugin paths stay portable: **holds**. No path references were added.

## Spec checklist

- Contracts and Key surfaces: n/a (no field, schema, or verdict change).
- Scope: nothing listed under Out of scope was implemented (spec-gate wording, the ticket template, and `scripts/ticket-lint.py` are untouched). No open questions.
- Naming: n/a.
- Engine invariants: rule agreement holds (above). No migration needed, since no REPO.md field or state format changed. No gh pr calls. `${CLAUDE_PLUGIN_ROOT}` usage is unchanged.

## Chore check

The diff changes no owner-visible behavior and no pre-existing test assertion. It is prompt prose for the ticket agent only.

## Test and mutation record

No tests were added or edited. `mutation-items.sh` on `origin/main` printed nothing, so no mutation rows were needed.

## Linter

`commands.lint` ran in the scratch: exit 0, no output. shellcheck was present, and the change touches no linted file.

## Bot reconciliation

There is no `reviewBot` block in REPO.md, so this section was skipped.

## Doc claims

Both claims in the implementer's Doc claims list match the added text and the rules they cite: item 13's wording, and the existing setup bullet. There are no other added doc or comment sentences.

## UI inspection

Not run: `commands.preview` is empty, and the diff has no UI.

## Non-blocking notes

- The commit subject uses the `docs:` prefix on a Chore ticket. Earlier prompt-only changes to `agents/ticket.md` used `chore:` (for example "chore: Ticket author's existing-tests search covers tests that pin a whole set the change adds to"). This is cosmetic. Tech-lead may retitle it when it squashes.
- The Lint paragraph's existing list ("`agents/`, `commands/`, ... and the tests") still reads as plugin directories for a downstream repo. The new sentence covers the gap the ticket targets. Making the list itself repo-neutral is out of this ticket's scope.

## Coverage

- Reviewed: `agents/ticket.md` (the whole Explore, Write, and Lint sections), `agents/spec-gate.md` items 2, 11, 13, and 17, `agents/review.md:193`, and `references/common.md` Tests.
- REPO.md Review checklist: Every diff and Engine prompts were applied. For Engine prompts, the ticket agent reads the code repo at `origin/<base>` (Explore first), so the widened search has its input. The Scripts, Bot, and Hook checklists are n/a.
- Not reviewed: nothing. There is no REVIEW.md at the repo root.

## Verdict
verdict: APPROVE
tip: cca24308822e4b21af0390059358f0d695867b81

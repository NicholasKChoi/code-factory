# ENG-217 review 4

- Branch eng-217-own-code-defects-block, tip 286086129b5c3f90db3e5198adfbf196d6f139a3, base origin/main (full review, not delta).
- Diff: `agents/review.md` (+5, one Bar paragraph), `agents/implementer.md` (+4 -2, Implement bullet and report bullets). Type Chore, prose only.

## Blocking findings

None.

## Acceptance criteria

1. pass: `agents/review.md:195-198` says a defect reproduced (probe, input, trace) in a line the diff adds or changes is a blocking `correctness` finding even when no criterion names the case, the fix direction adds the case with a `criterion: new:` line, and a non-blocking note is only for untouched code or an unreproduced suspicion. The Bar's first paragraph (`review.md:191`, "Unsure means a non-blocking note") stays true for the unreproduced case.
2. pass: `agents/implementer.md:55-56` (defect in code this ticket adds or changes is not out of scope: fix it and cover it with a test; a bug in code the diff does not touch goes under Out-of-scope findings) and `implementer.md:179-180` (report lists defects fixed with file, case, test; Out-of-scope findings only for code the diff does not touch). The two bullets agree.
3. pass: both files draw the boundary as code the diff adds or changes versus code the diff does not touch. `references/common.md:329` ("bugs or follow-ups outside your task") and `commands/manage.md:406-411` (out-of-scope findings "outside its ticket" appended to BACKLOG.md as `[follow-up <id>]`) stay true; the new "Defects fixed" report bullet is not an out-of-scope finding, so manage.md appends nothing for it, which is the intended effect. `agents/docs.md:70` keeps its own Out-of-scope findings for doc-exposed code bugs, consistent.
4. pass: `git diff --stat origin/main...HEAD` touches only the two agent prompts; no script, test, or ticket-lint rule changed. `mutation-items.sh` prints no items.
5. pass: no INVARIANTS.md regression (below).

## Invariants touched

- Rules agree across agents: holds. Grepped `agents/`, `commands/`, `pipelines/`, `references/` for out-of-scope, non-blocking note, follow-up; every statement agrees (see criterion 3). `agents/tech-lead.md:58-66` keeps a separate, scoped rule for its own correctness flag (needs a cited producer); see note 1.
- Plugin paths stay portable: holds; no path added.
- Merging stays gated: holds; no PR step touched.
- State upgrades / No owner answer is lost: paths not touched.

## Spec checklist

Contracts, Scope (nothing from CONTEXT.md, PROJECT.md, or ticket Out of scope implemented; verdict.py and manage.md routing untouched; no new tag), Naming, Engine invariants: all hold. No open question answered with a constant.

## Chore check

No pre-existing test assertion changes (no test file in the diff). The change alters which findings block, not what the owner sees, as the ticket's Context states.

## Linter

`commands.lint` exit 0, no output (shellcheck present or skipped silently; nothing printed).

## Review bot

REPO.md has no `reviewBot` block; skipped.

## Mutation record

`mutation-items.sh <checkout> origin/main` printed `at 286086129b5c3f90db3e5198adfbf196d6f139a3 e3b0c44298fc1c14` and no items (the empty-input hash). The implementer report records Mutation checks as not applicable and quotes no hash; with zero items there is no row to check and nothing for a hash to vouch for, so no stale-record finding.

## Non-blocking notes

1. `agents/review.md:195` vs `agents/tech-lead.md:58-66`: review now blocks on a defect reproduced with "an input", while tech-lead treats a correctness claim whose bad input has no cited production producer as a non-blocking note. Different gates may hold different bars, and review's own "material impact" (`review.md:191`) should filter a producer-less input, but the new paragraph does not say so; a reviewer could block on a direct-call probe production never reaches. Candidate follow-up: add "that production code can reach" to the review paragraph.
2. `agents/implementer.md:55-56` "cover it with a test": in this repo a defect in prompt prose cannot have a test (CLAUDE.md forbids wording tests). The wording is ticket-prescribed; a prose defect would fall to review's text-fix path instead. No action needed now.
3. `agents/review.md:197` "A non-blocking note is only for ...": read in context it scopes defects; a non-defect remark (a minor nit) on a touched line is still a note by the first paragraph. Fine as written.

## Coverage

Files reviewed: `agents/review.md`, `agents/implementer.md` in full around the edits; grepped rule statements in `agents/`, `commands/`, `pipelines/`, `references/`, `scripts/`, `tests/`, `docs/`, `README.md`. Read `commands/manage.md` Backlog intake, `agents/tech-lead.md` flag rules, `references/common.md` Reports. REPO.md Review checklist: Every diff (no REPO.md field or state format changed; no plugin path; rules consistent) and Engine prompts (no new step, nothing new read or written) applied; Scripts/Bot/Hook not touched. No REVIEW.md in repo. No UI; `commands.preview` empty, no inspection. Commit message carries no ticket id or factory pointer.

## Verdict
verdict: APPROVE
tip: 286086129b5c3f90db3e5198adfbf196d6f139a3

# ENG-232: Trim commands/manage.md under its load-budget limit

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: high
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 0 (prose only: a net deletion from `commands/manage.md` sized by the headroom rule in Scope, about 650 to 900 bytes as of 2026-12-15; no business logic)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "`commands/manage.md` is 175156 bytes, 10 over `MANAGE_LIMIT`" (babysit of #316, #317, 2026-12-15)

## Context

`commands/manage.md` is over `MANAGE_LIMIT` in `tests/acceptance/test_load_budget.py` at origin/main, so `test_manage_md_is_within_its_limit` fails at the base and every open PR's acceptance run is red. The cause is a prior merge that grew the file past the ratchet (the ratchet test was added with the limit equal to the then-current size, and the next growth landed without a matching trim); two open PRs grow the file further, so a trim that only clears the base leaves them red after they rebase. The fix is prose only: the file is a prompt no test runs, and the existing size test is the check that fails at the base.

As of 2026-12-15 (base 7154c9a): the file is 175156 bytes against a limit of 175146. Two open PRs change it, both branched from 2828c80 where the file was 175146 bytes: ENG-225 (#316, `eng-225-drive-end-classify`) grows it by 107 bytes and ENG-228 (#314, `eng-228-remote-control-docs`) by 415, 522 combined. Measured against 7154c9a they read +97 and +405, because that comparison nets out the 10 bytes 7154c9a added; the growth each PR brings on rebase is its own diff, measured from its merge-base.

Docs: none, `Document the manage.md load budget and how to trim under it`

## Scope

- Trim `commands/manage.md` so that, after the trim, the file is under `MANAGE_LIMIT` by at least the combined growth of every open PR's `commands/manage.md` diff plus a 100-byte margin. Measure each PR's growth as the file's size at the PR's head minus its size at the PR's merge-base with the base branch, taken when the implementer starts (open PRs from `gh pr list --state open`; a PR that does not touch the file counts zero). Then each of those PRs, rebased onto the trim, still passes `test_manage_md_is_within_its_limit`. The trim covers redundancy only: a sentence that restates a rule given elsewhere in the same file, a duplicated example, filler words, or a pointer that repeats its neighbor. Candidates are the longest paragraphs (Batch gate, Rebases, Auto-merge, Open-PR pass, Driver handoff are the largest sections); the implementer picks them.
- Delete no sentence that states a rule, an exception, or a pointer to one. A rule that other readers (an agent, pipeline, or reference file) do not also state keeps its sentence here. Where a restatement is cut, the remaining statement must carry the same rule and exceptions (INVARIANTS "Rules agree across agents"). When redundancy alone cannot reach the headroom, the implementer stops and reports the shortfall instead of cutting a rule.
- Do not change `MANAGE_LIMIT` in `tests/acceptance/test_load_budget.py`. The limit stays at its value so the headroom exists for the open PRs that grow the file; a later change that shrinks the file lowers it.
- Docs and comments made untrue: search `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, and `README.md` for statements that quote a `manage.md` section title, heading anchor, or line the trim removes or renames, and fix each. The one site found at the base is the generic pointer to manage.md "Plugin script calls" in `references/common.md` (Shell commands); keep that heading and every other `## ` and `### ` heading as is unless nothing refers to it. The one test that reads the file (`test_load_budget.py`) asserts size only; no test asserts manage.md wording, so no test needs an edit.

**Out of scope:** raising or lowering `MANAGE_LIMIT`; moving sections of manage.md into other files or splitting the file; any behavior change; the open PRs that grow the file (they pick up the trim by rebasing).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] (respec 1) `test_manage_md_is_within_its_limit` in `tests/acceptance/test_load_budget.py` fails at the base and passes after the trim, and the trimmed `commands/manage.md` is under `MANAGE_LIMIT` by at least the combined growth of every open PR's `commands/manage.md` diff (each measured as Scope states) plus the 100-byte margin. The implementer's report records the base size, the trimmed size, and each open PR's number and measured growth.
- [ ] `MANAGE_LIMIT` is unchanged by the diff.
- [ ] The diff only removes or shortens text in `commands/manage.md`, plus any reference fixes Scope lists; it adds no new rule, mode, step, or file.
- [ ] (respec 1) No rule is lost. Prose-only check: for each removed or shortened passage, the implementer's report quotes it from the base (file and base SHA) next to the sentence elsewhere that still states the same rule and exceptions, or says it was filler restating no rule. Review reads the full `git diff` against that record; a removed rule sentence, exception, or pointer with no remaining statement, or a missing record, is a review blocker.
- [ ] No other file's reference to a `manage.md` section is left dangling: each `manage.md` section a file in `agents/`, `commands/`, `pipelines/`, `references/`, or `docs/` names still exists under that title.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-15

- Underspecified: the headroom was sized to one PR's growth (about 97 bytes) and criterion 1 pinned a base size and a 300-byte margin; ENG-228 (#314) also grows the file, so a 300-byte trim left it red. Criterion 4 used review-severity jargon.
- Changed: Scope and criterion 1 set the target by rule (combined growth of every open PR's manage.md diff, measured from each PR's merge-base, plus a 100-byte margin); Context cites today's figures; LOC estimate updated; criterion 4 says review blocker.
- No branch work exists for this ticket.

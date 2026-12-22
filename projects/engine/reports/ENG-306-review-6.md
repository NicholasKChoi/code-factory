# ENG-306 review 6

- Branch: eng-306-port-retro-gather, tip 360f93fb59fc3bc0fdc097535f2b3a99c22d67d9. Task base: origin/main as the task checkout holds it, f04bd5d8 (not stacked). The remote main has since moved to 5defc1af, but the merge-base is still f04bd5d8.
- Mode: delta from the tip I bounced, cb520952 (text-only rework 1). Scratch: review-eng-306-port-retro-gather.
- Delta `git diff cb520952..360f93fb` is one commit (360f93fb) that changes one line in `agents/retro.md`.

## Blocking findings

- reports/ENG-306-implementer-5.md:12 - test (text) - `mutation-items.sh check <task checkout> origin/main ENG-306-implementer-3.md ENG-306-implementer-5.md` exits 1 and prints `no ## Mutation checks section in .../ENG-306-implementer-5.md`. The check reads the `at` line only from the newest implementer report, and implementer-5 has no `## Mutation checks` section, so the record has no current hash. implementer.md says the implementer runs this check over every report and never hands off with a problem standing. The record itself is sound. The rework changed no test file, the listing at 360f93fb prints `at 360f93fb59fc3bc0fdc097535f2b3a99c22d67d9 2c551edb614dee56` (the same hash implementer-3 recorded), and the check over implementer-3 alone exits 0. So the only fix needed is a section in the report. Direction: the next implementer report holds this section verbatim, and the implementer runs the check over all three reports, which must exit 0. Replacement text: a `Mutation checks` section (level-2 heading) whose body is the line "`mutation-items.sh` run: `at 360f93fb59fc3bc0fdc097535f2b3a99c22d67d9 2c551edb614dee56`" and the line "No test file changed since ENG-306-implementer-3.md; its item and claim rows stand." Facts kept: none are removed, since the section is new.

## Delta check

- Required fix `agents/retro.md:31` from review 4: **landed verbatim**. Line 31 now reads "Run, in its own Bash call with nothing in front of `python3`, so the base `allow.py` rule matches:", the exact replacement text. Every fact review 4 listed survives: its own Bash call, nothing in front of the interpreter, and the base `allow.py` rule matching. The call on line 33 starts with `python3`, so the sentence is true.
- The change touches nothing else: one file and one line, with no test file in the delta.

## Acceptance criteria

These are unchanged since review 4, which passed criteria 1-15 at cb520952. The delta touches no code or test, so those verdicts stand.
1-11: pass (review 4; no code or test in the delta).
12. No `retro-gather.sh` left in agents/commands/pipelines/references/templates, and call lines use the `python3` shape: **pass**. The prose gap review 4 found at agents/retro.md:31 is fixed.
13-15: pass (review 4). The implementer ran `test_load_budget.py` (8 OK) and `test_allow_coverage.py` (20 OK) after the prose change, per implementer-5.

## Invariants touched

- Rules agree across agents: **holds**. agents/retro.md:31 now agrees with commands/upgrade.md:77 and the `python3` call form.
- Plugin paths stay portable, State upgrades are never skipped, No owner answer is lost, Merging stays gated: **hold**. Nothing in the delta changes them.

## Mutation record

- Plain check over both reports: exit 1, finding above.
- Over implementer-3 alone: exit 0. Its only other output is the skip notice for the JSON model file.
- I passed no `--skip-hash` and no `--skip-item`: no acceptance-test report of ENG-306 exists.
- The claim rows were checked by reading in review 4. No test changed since, so they stand.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff has no UI.

## Non-blocking notes

- The remote main moved to 5defc1af (merge.sh port) after this branch's base f04bd5d8. That is for the rebase route at batch time; this delta has no conflict to judge.
- The notes from review 4 still stand: the stdin test's cleanup does not assert the process is gone; the model's interrupt input checks only the manifest; and `Scratch.old_scripts` extracts only `scripts/`.

## Coverage

- Reviewed: the delta cb520952..360f93fb (agents/retro.md), the implementer-5 report, and the mutation-items check over the full ticket range.
- Not run in this delta: lint, the acceptance tests (role rule), and LSP (not available).

## Required fixes

- [ ] reports/ENG-306-implementer-5.md:12 - (text) The next implementer report holds a `## Mutation checks` section whose body is these two lines verbatim, and `mutation-items.sh check` over all implementer reports of the ticket then exits 0:
  "`mutation-items.sh` run: `at 360f93fb59fc3bc0fdc097535f2b3a99c22d67d9 2c551edb614dee56`"
  "No test file changed since ENG-306-implementer-3.md; its item and claim rows stand."

## Verdict
verdict: REQUEST_CHANGES
tip: 360f93fb59fc3bc0fdc097535f2b3a99c22d67d9
text-only: yes

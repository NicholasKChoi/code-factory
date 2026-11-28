# ENG-172 ticket report 3 (re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-172-retro-gather-script.md

## Summary

"Move the retro gather into a parallel script that pins the window end". It is now a **Bug** (it was a Chore), Component scripts, Priority high (an edge path is broken: commits made mid-retro fall in no window), Risk high, about 280 business-logic lines, Depends on none. The new `scripts/retro-gather.sh` has two subcommands:

- `gather` takes the window start from `checkpoint.json`, unless an explicit flag overrides it. It pins `HEAD` once, then runs seven collectors concurrently. Every state read goes through the pin. It writes one file per source, and writes the manifest last.
- `record` writes the pin into `checkpoint.json`. The pipeline's step 4 calls it in place of its old "state-branch SHA" read.

The criteria cover:
- the regression in `record`: it writes the pin, not a later `HEAD`;
- the pin is taken before any collector starts;
- a table checking that each source reads at the pin;
- the since-sha range, plus the cases where it equals the pin or is not an ancestor of it;
- the checkpoint forms the script accepts and rejects;
- the union of graph PRs and merged PRs, each fetched once;
- the collectors run concurrently, using a fake `drive-cost.py` placed in a scratch copy of `scripts/`;
- one failed collector does not affect the others;
- cleanup on `TERM`;
- the `drive-cost` arguments;
- the `allow.sh` rule test in the `AllowRuleTest` style;
- the prose agreeing across files, plus lint and the acceptance suite.

Diagram: one flowchart. It shows the components and the order: pin before the collectors, and `record` after the apply stage.

## Gaps folded in (spec-gate-2)

1. **`retro.sha` against `retro.lastRun`.** I did not delete `retro.sha` as the gate proposed. The evidence goes the other way:
   - The real `projects/engine/checkpoint.json` holds `"retro": {"lastRun": "2026-11-21", "sha": "ea11c29"}`.
   - The state-branch history shows step 4 writing that same pair at the 2026-11-15 retro.
   - `manage.md`'s `next` compares `lastRun` as a date.

   So the ticket now defines the record as `lastRun` holding a date and `sha` holding a SHA. That is the form existing checkpoints already hold, so no migration is needed. Splitting the record into the two fields now happens in code: `gather` reads the checkpoint, and every other form is rejected with exit 1, naming the field. All `retro.sha`-as-a-new-field wording is gone.
2. **Pin-read tests and the `HEAD` record.**
   - (a) A table criterion covers every source.
   - (b) `record` is a tested subcommand. The regression criterion says it writes the pin after a later commit, and that it refuses a bundle with no manifest.
   - (c) A since-sha equal to the pin is an empty window with exit 0. A since-sha that is not an ancestor of the pin, or does not resolve, is a script failure: exit 1 before any collector runs.
3. **`allow.sh` rule test.** The criterion now names the `AllowRuleTest` style, and `test_allow_coverage` is exercised by the `gather` and `record` prompt calls. A search of `tests/` found no test that pins the whole rule list, so existing tests keep their assertions.
4. **Substituting a fake `drive-cost.py`.** The test uses a scratch copy of `scripts/` holding the fake beside a copy of the script. That is the precedent in `test_run_pass.py` (`FakePluginCase.fake_plugin`). The script looks for its sibling scripts in its own directory, and gets no test-only override.
5. **Merged-PR source.** Kept, per your decision. The PR source is the union of the graph's PR numbers at the pin and the PRs `gh` reports merged since the since-date, each fetched once, and it has a criterion. I also settled the gate's note about gate reports: the reports of window tickets are now read at the pin and go into the bundle.
6. **Type.** Retyped to Bug, per your decision. Context gives the base cause: `pipelines/retro.md` step 4, and the `<sha>..HEAD` and working-tree reads in `agents/retro.md` Gather. It also says why no test caught the cause (it lives only in prose), and the Context ends with a `Docs:` line. The gate's note on SIGTERM is also folded in, as a criterion.

## Lint

`ticket-lint --spec origin/main` reports no errors. One warning stands: review-only on the prose-agreement criterion. That criterion covers `agents/retro.md`, `pipelines/retro.md`, and `docs/guide.md`, which are prompt and doc text no test can run, so the review-checked form is allowed. Every runnable part has its own tested criterion. The self-check was skipped because the ticket is high risk, so spec-gate runs it.

## Open questions

none

## Overlap

- **ENG-164** (scratch files get a per-agent subdirectory, in progress) changes the rule for where scratch files go. The bundle dir sits in "a subdirectory of the manager session's scratchpad directory, named for the retro and its date", which fits that rule whichever ticket lands first. They touch no shared file, so there is no dependency.

## Out of scope finding

- `scripts/discovery.sh record` stamps the base SHA it reads at record time, not the SHA the scanner saw. This may be the same kind of window gap; it depends on whether anything fetches between `due` and `record` (see `pipelines/discovery.md` step 3). Low confidence; I did not check it further.

## Proposed docs item

None. `Docs:` names `docs/guide.md` Files behind the boxes (the `RETRO` row), and Scope edits that row.

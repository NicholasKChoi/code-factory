# ENG-172 spec-gate report 6

Verdict: READY

ticket-lint (--spec, origin/main): no errors. One warning, review-only, on the criterion for `agents/retro.md`,
`pipelines/retro.md`, `commands/init.md`, `commands/upgrade.md`, and `docs/guide.md`. That criterion covers
prompt and doc text no test can run, so a reviewer-confirmed form is allowed.

The three gaps from report 4 are closed:
- Docs: Scope now lists `commands/init.md` (line 178), `commands/upgrade.md` (lines 38, 47, and the
  "What each missing rule costs" sentence), `docs/guide.md`, and the `allow.sh` header. A grep for
  `pass-context.sh` across `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, and `README.md` at
  origin/main finds no other statement of the always-allowed list.
- Effective window: `gather` puts the effective since-date and since-sha in the manifest and stdout, the agent
  reads them from there, and a criterion tests both the checkpoint-derived and the overridden window.
- Failed `record`: Scope states that the Apply edits are still committed, only `checkpoint.json` stays
  unchanged, and the owner is told. The `record` behavior itself is tested.

Other checks:
- No open ticket in TASK-GRAPH.md touches `agents/retro.md`, `pipelines/retro.md`, or the retro scripts, so
  there is no throwaway work.
- Item 13: `checkpoint.json` holds `retro.lastRun` and `retro.sha`, as the ticket says. The quoted Gather steps
  match `agents/retro.md` at origin/main. `scripts/pr-comments.sh` takes `<host/repo> <pr>...`, as used.
  `FakePluginCase.fake_plugin` exists in `test_run_pass.py`.
- Item 15: Unverified assumptions cover the concurrent `gh` runs, concurrent git reads, merged-PR pagination,
  and the scratchpad hand-off.
- Item 16 (high risk): the pin order, the pin versus a re-resolved `HEAD` in `record`, and each source's
  read at the pin all have tests that fail when the logic breaks. The remaining prose-only branches are the
  agent's manifest-first read and the pipeline's failed-`record` handling. Each is one stated rule in text no
  test can run, and each is reviewer-confirmed against the script header.
- Item 17: the ticket adds no exception clause against a rule stated elsewhere.
- Size: about 280 business-logic lines, under the cap.

## Notes

- The failed-`record` path in `pipelines/retro.md` step 4 (commit the Apply edits, skip `checkpoint.json`) has
  no test. Keep it a single sentence so review can confirm it.
- The merged-PR query in the PR-comments collector leaves the `gh` subcommand to the implementer. The fake
  `gh` in the tests must answer whichever one is chosen.

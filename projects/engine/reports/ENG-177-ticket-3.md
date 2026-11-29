# ENG-177 ticket (report 3, re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-177-cut-ci-time.md

## Summary

"Shard the CI acceptance suite and cancel superseded runs", Chore, component scripts, Milestone none, Risk standard, about 50 LOC (new `scripts/ci-shard.py`, `.github/workflows/ci.yml`), no dependencies. I folded in all four spec gaps from `reports/ENG-177-spec-gate-2.md`:

- Criterion 5 (YAML parse): I removed the duplicated count. The matrix's list of shard values is now the only place the shard count is written, and the script call takes its index and count from `strategy.job-index` and `strategy.job-total`. The criterion is now a stdlib text test over `ci.yml`. It fails when the script call passes a literal number or when no matrix job calls the script. Scope says the test uses stdlib line and regex matching and adds no YAML library. Unverified assumptions now cover the `strategy.job-index` and `job-total` semantics.
- Criterion 6 (concurrency): I added a stdlib text test criterion. It requires a workflow-level `concurrency` block with a per-PR term in the group and a `cancel-in-progress` conditioned on a pull_request event. It fails when cancel is an unconditional `true` or when the group has no per-PR term. The live-run check stays as confirmation of the unverified assumption.
- Criterion 7: the timing rule is now that the slowest shard is faster than the serial acceptance step on the latest base run. The implementer records both durations and links both runs.
- Docs [mechanical]: REPO.md `## CI behavior` becomes untrue. It lives on the state branch, so it goes under `On merge`. I also dropped the "(about 1 minute)" timing. Context drops the stale "45" and "532 s" figures (it now says "about 45" and gives no time).

Docs and tests searches over `origin/main` (docs, README, CLAUDE.md, agents, commands, pipelines, references, templates, tests, bot/tests) found no other site naming `ci.yml` or its steps, and no test reading it. The only hit was the generic CI detection in `commands/init.md`, which this ticket does not change.

Diagrams: none (single component). Open questions: none. Overlap: none found.

ticket-lint (`--spec`, origin/main): exits 0 with no errors or warnings. The first run flagged backticked directory names in the search note and the bare `ci-shard.py` and `discord.py` tokens. I reworded those lines.

Self-check items 1-15 and 17: skipped, because the ticket is standard risk and spec-gate runs them.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-177-cut-ci-time.md
risk: standard
questions: 0

# ENG-118 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-118-request-loop-test-teardown-race.md

Summary: Bug, component bot, Milestone none, Priority low, Risk low, about 30 test-only lines, no dependencies. The ticket makes `RequestLoopTest` in `bot/tests/test_discord.py` stop its background `request_loop` and reap spawned stub drives before `tearDown` removes the temp dir. It has a regression-test criterion that fails at the base, a no-`ignore_errors` criterion, an existing-assertions criterion, and a repeated-run criterion.

Cause, as the ticket states it (not reproduced): discord.py is not installed locally, and the flake was seen once. The loop is only cancelled in `asyncTearDown`, and the test body, `asyncTearDown`, and `tearDown` run as separate event-loop turns. A sweep between them can find the request the patched `os.remove` left on disk. It then spawns a detached `bash` stub that writes into `self.dir` while `rmtree` runs. Ruled out: `bot/run.py` itself, and the `os.remove` patch leaking past its `with` block.

Diagrams: none (single-component, not a control loop change).

Open questions: none.

Overlap: none.

Lint: `ticket-lint.py` exits 0 with no output. Lint flagged Invariants `none` because of the `bot/**` path match with "No owner answer is lost", so the field now lists it with a note that the match is path-only.

Spec check (low ticket, items 1-15): I did not walk items 1 to 15 of spec-gate's Check one by one. The mechanical ones are covered by the lint. The ticket is test-only with no search criteria and no docs affected.

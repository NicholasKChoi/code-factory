# ENG-172 ticket report 1

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-172-retro-gather-script.md

Type Chore (launch Chore, written Chore), component scripts, Milestone none, Risk high, ~220 LOC, Depends on none. Under the 400-line limit, no design decision needed, so it was written.

Summary: new `scripts/retro-gather.sh` pins the state-dir HEAD first, runs the collectors concurrently with every state-branch read taken at the pin, and writes one file per source plus a manifest. `agents/retro.md` Gather becomes one script call plus bundle reading, and the retro still analyzes and proposes as one agent. `pipelines/retro.md` step 4 records the pinned SHA. The ticket also covers an `allow.sh` rule, the `docs/guide.md` RETRO row, `CHANGELOG.md`, and a new `tests/acceptance/test_retro_gather.py`.

Criteria cover: pin taken before the collectors start; ranges ending at the pin; concurrency; failure isolation through the manifest; no leftover processes; cost scoped to this project; LESSONS `Retire when:` entries; allow-coverage; lint and acceptance.

Diagram: one Mermaid flowchart (crosses components, orders operations).

Open questions: none.

Overlap: none found with open tickets (ENG-171 and ENG-173 are disjoint).

Type judgement: I kept Chore. The only changed value is `retro.sha` in `checkpoint.json`, internal state. No retro finding changes for a state that does not move during the run. If the owner counts the shifted window boundary as owner-visible, it becomes a Bug.

ticket-lint with `--spec`: no errors. One warning, `review-only` on the criterion about prompt and doc agreement. It stands, because that criterion covers text no test can run.

Scratch checkouts: none made.

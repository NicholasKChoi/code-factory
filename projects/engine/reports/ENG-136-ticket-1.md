# ENG-136 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-136-remove-bot-discovery-loop.md

Summary: "Remove the bot's hourly discovery loop", Feature, component bot, M3 (M3.3), Risk standard, about 45 lines removed, Depends on ENG-135. Scope: delete `discovery_loop`, `discovery_projects`, `DISCOVERY`, and `DISCOVERY_CHECK` from `bot/run.py`, and `start_up` appends only the request loop (docstrings updated); `bot/tests/test_discord.py` drops `DiscoveryProjectsTest` and the startup-order test expects one task; `docs/guide.md` (CRON node, hourly sentence), `pipelines/discovery.md` (watermark sentence), and CHANGELOG. Criteria: only the request loop is appended with the other startup order unchanged; removed code deleted (a leftover reference fails the unit tests); other tests keep their assertions; no doc names the bot's hourly check; docs agree that the schedule is the loop start.

Diagrams: none (single component, outside the core control loop).

Open questions: none.

Overlap: ENG-135 (dependency) edits the same guide discovery paragraph, flow diagram, and `pipelines/discovery.md`; this ticket takes only the sentences it leaves. ENG-131, 132, 133, 134, 123, 128, 129, 130 touch `docs/guide.md` or `CHANGELOG.md` in other sections: rebase on whichever merges first.

Lint: `ticket-lint.py` with `--graph` and `--spec` exits 0. Two issues were fixed first: Invariants now lists "Merging stays gated", and a criterion that read as a code search was reworded.

Not done: no scratch checkout and no mutation checks were needed. Risk is standard, so spec-gate runs and the low-ticket self-check does not apply. discord.py is not installed for system `python3` (plan Human actions), so the implementer runs `bot/tests` with the bot venv.

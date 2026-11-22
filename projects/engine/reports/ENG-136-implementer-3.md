# ENG-136 implementer report 3

Ticket ENG-136, branch eng-136-remove-bot-discovery-loop, tip 4544bf912ed35c7beae5e411eff179f33f1924c3, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-136-remove-bot-discovery-loop (based on main, which already holds ENG-135).

## Files touched
- bot/run.py: removed discovery_projects, discovery_loop, DISCOVERY, DISCOVERY_CHECK, the start_up discovery task line; module and start_up docstrings drop the discovery wording. intake still used by the answer hook; no import became unused.
- bot/tests/test_discord.py: removed DiscoveryProjectsTest; startup-order test drops the discovery_loop patch and its "discovery" entry, expects len(tasks) == 1.
- docs/guide.md: CRON node now "bot: at boot"; discovery paragraph says the bot's boot drive is one loop start.
- pipelines/discovery.md: watermark sentence says the next drive-loop start picks up a new issue.
- CHANGELOG.md: one Unreleased entry.

## Tests
- `python3 -m unittest discover -s bot/tests`: 113 run, OK, 36 skipped. discord.py is not installed here and there is no pip or venv, so every Discord test, including the edited startup-order test, was SKIPPED and not run. CI installs discord.py and runs them.
- Pre-existing test edited: test_discord.py startup-order test (discovery patch and call entry removed, task count 2 to 1), as the ticket scope allows. DiscoveryProjectsTest deleted per ticket.
- No acceptance spec added or edited. Not a Bug ticket.

## Mutation checks
NOT run: the edited test cannot execute without discord.py, so no break could be observed failing. The edit only removes a patch and expectations; the one-task and order assertions will fail if a discovery task is re-appended (len(tasks) and calls order), but this is unverified locally. Reviewer or CI should confirm.

## Doc claims
- guide.md: "with `driveOnAnswer: true`, the question bot's boot drive is one such loop start, so discovery keeps running with no terminal open" - true via start_boot_drives in bot/run.py and loop-start discovery from the merged ENG-135.
- discovery.md: "so the next drive-loop start picks up a new issue" - same basis.

## Results
Codegen/build: none set. Lint (commands.lint): pass (bash -n, py_compile, shellcheck). Unused-import check was by reading only (no pyflakes available).

## Invariants
Answer hook and start_up order untouched; plugin paths unchanged; no merge behavior touched.

## Unverified assumptions added
None.

## Out-of-scope findings
None.

## Status
needs_review (caveat: Discord tests and mutation checks could not run locally; discord.py not installable without pip/sudo. Install: `sudo apt install python3-pip` then `pip install -r bot/requirements.txt`).

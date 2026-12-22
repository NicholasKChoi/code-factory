# ENG-304 ticket report (re-spec 2)

Folded the one [mechanical] gap into `tickets/ENG-304-port-pull-main.md`. Scope item 2 now says the docstring changes two names and nothing else: `pull-main.sh` becomes `pull-main.py`, and "anything code-repo.sh accepts" names `code-repo`. The docstring criterion now forbids both `pull-main.sh` and `code-repo.sh` (tagged respec 2). I added a Re-spec 2 section.

I confirmed the base header has `code-repo.sh` at its line 4. `ticket-lint` printed no errors. It printed `sibling-overlap` warnings for hub files (`commands/manage.md`, `commands/upgrade.md`, `allow.py`, `README.md`, `test_allow_coverage.py`). Each is a one-line edit to a different line, so the rebase agent can resolve them. These are the warnings spec-gate already accepted.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-304-port-pull-main.md
risk: standard
questions: 0

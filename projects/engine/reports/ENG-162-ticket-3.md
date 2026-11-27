# ENG-162 re-spec 1 report

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-162-mutation-items-script.md

Folded in the mechanical gap from spec-gate and its notes:
- Scope adds a `scripts/allow.sh` edit: rule `Bash(bash $scripts/mutation-items.sh *)` plus the header list. The CHANGELOG bullet now says owners re-run `allow.sh`.
- Existing tests now names `tests/acceptance/test_allow_coverage.py` as dependent. The false "no existing test depends" line is gone.
- The script reads untracked new test files, not just the tracked diff.
- The move rule pairs removed and added lines one to one. A new assertion equal to a removed one elsewhere still counts when no removed line is left to pair with it.
- The acceptance spec must cover every listed recognition pattern.
- New criteria are tagged (respec 1). The LOC estimate is now 150. A Re-spec 1 section is appended.

ticket-lint with --spec: clean. No branch work exists yet. I did not re-run my own search for other allow-coverage sites beyond `test_allow_coverage.py` and the allow.sh header.

# ENG-177 ticket report 7 (re-spec 2)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-177-cut-ci-time.md (Chore, standard, 0 open questions)

Changes:
- Concurrency group non-PR term is now `github.run_id`; criterion 6 fails when the non-PR term is a ref. Live criterion and the unverified assumption updated to match.
- New criterion: each subTest row and real-file assertion in test_ci_shard.py has a recorded failing break.
- Scope: ci-shard.py header first line text given; cover test loads the script in-process (importlib) as a suggestion.
- Re-spec 2 history appended. Existing branch work stands apart from these items.

Lint (ticket-lint with --spec): no errors or warnings. Standard risk, so no self-check run. No diagrams, no scratch checkout.

verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-177-cut-ci-time.md
risk: standard
questions: 0

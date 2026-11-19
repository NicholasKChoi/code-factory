# ENG-108 ticket report 1

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-108-checks-evidence-always-waits.md
Bug, scripts, standard risk, ~30 LOC, no dependencies, Milestone none, Source GitHub issue #151 (Q115).

Summary: checks-evidence.sh always runs ci-wait.sh under the bound when no GREEN is logged at the current head. The babysit argument and exit 3 are removed. The doc, test and CHANGELOG readers are listed in Scope: manage.md (open-PR pass step 3, `no-green` class, Mode babysit intro), templates/REPO.md, init.md, docs/guide.md, test_checks_evidence.py, merge.sh CLASSES.

Decisions I made (flag if you disagree):
- Dropped the `<true|false>` argument instead of keeping it ignored. The only caller is manage.md, and the allow rule `checks-evidence.sh *` is unaffected.
- Dropped the `no-green` decline class (merge.sh CLASSES and the manage.md list), since exit 3 is no longer reachable.

No diagrams. No open questions. No migration, since no REPO.md field or state format changes. On merge: none.
Lint: ticket-lint printed no errors or warnings. No overlap with open tickets. I ran no scratch checkout.

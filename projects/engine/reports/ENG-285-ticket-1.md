# ENG-285 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-285-port-babysit-start.md

Summary: "Port babysit-start.sh to babysit-start.py", component scripts, Feature, milestone M7, Risk standard (not a criticalPaths file, about 150 LOC, no concurrency; the check order is kept, not changed), LOC about 150. Depends on ENG-264, ENG-266, ENG-268, ENG-273 (ENG-265 and ENG-267 transitively). It covers the port recipe: model JSON and `test_babysit_start_model.py` on the live `.sh`, the `.py`, caller switches, and deleting the `.sh`. The only caller is `rebases.py`, which already goes through the resolver after ENG-265. There is no shell caller, no drive-loop check-list line, and no `graph.sh` call line to edit, because ENG-273 does that. Criteria cover: the model on both impls, the check order (usage before reads, skip before graph and checkpoint), a head check on every entry, no writes, the `graph` call through `script_cmd`, Q1 message renames (`graph.py` in the exit-1 text, `babysit-start.py exit` in the `rebases.py` `issue:` and `needs-you:` lines), and the doc, test and `upgrade.md` denied-call line updates.

Diagrams: none (single-component).

Open questions: none.

Q1 search: no reader of the `babysit-start.sh exit` text exists in `scripts/`, `bot/`, or `tests/`. The ticket tells the implementer to accept both forms in any reader found on re-search.

Lint: `ticket-lint.py` errors are cleared except "Depends on ENG-268 / ENG-273 has no graph row", which is expected until the manager adds rows. Standing warnings:
- `sibling-overlap` with ENG-267 on `commands/manage.md`, `commands/upgrade.md`, `docs/guide.md`, `scripts/allow.py`, `tests/acceptance/test_allow_coverage.py`. These are hubFiles and allow files the Scope does not edit; they appear because the Scope names them as "not edited" or conflict-resolved. ENG-267 is a transitive dependency anyway (ENG-268 depends on it).
- `sibling-overlap` with ENG-282 on `README.md` and `REPO.md`. These are search-scope mentions only.
- "path does not exist" for `babysit-start.py`, `graph.py`, `allow.py`. All are new files from this or ported tickets.

No overlap with a ticket that deletes code this one changes. No scratch checkout was made.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-285-port-babysit-start.md
risk: standard
questions: 0

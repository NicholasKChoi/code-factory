# ENG-276 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-276-port-checks-evidence.md

Summary: "Port checks-evidence.sh to checks-evidence.py", Feature, M7, component scripts, about 80 lines of logic, risk standard (no criticalPaths hit, no strongModelTriggers hit). Depends on ENG-264, 266, 268, 274, 275. Criteria cover: the model (totality, exits, origin.commit at the PR base, `.sh` deleted), usage errors, required-checks failure (exit 5), head errors (exit 1), the logged-GREEN rules, ci-wait outcomes (0, 124 with and without names, other codes, stderr routing, both `ci-wait.sh:` and `ci-wait.py:` prefixes parsed), the printed command shape in the babysit, gate and open-pr tests, the allow test, and no remaining `checks-evidence.sh` in docs or docstrings.

Findings:
- No shell script calls checks-evidence, so no shell call line changes. Its Python callers (babysit, gate, open-pr) already use `script_cmd`; their printed command becomes `python3 ... checks-evidence.py`, so tests asserting `bash ...checks-evidence.sh` change.
- Doc sites found: `commands/upgrade.md` (3 lines), `references/manage/{drive,merge,prs}.md`, docstrings in babysit.py, gate.py, open-pr.py, and the `merge.sh` header.
- Q1: the "ci-wait.sh exited N" line moves to `ci-wait.py` in the ci-wait port (ENG-275). The ticket keeps whatever text it finds at its base and parses both prefixes of ci-wait's bound line. I found no parser of that line (`automerge.py` matches only `no current head`, whose text does not change).
- I could not read the ENG-274 and ENG-275 tickets, so the ticket describes ci-wait's edits to `checks-evidence.sh` as "what the base holds".

Diagrams: none (single-component).

Open questions: none.

Lint: ticket-lint ran with no errors after I added two invariants. Warnings that stand:
- Path warnings are for new files.
- ENG-268 and ENG-275 have no graph row yet.
- sibling-overlap with ENG-267 (`commands/upgrade.md`, `allow.py`, `test_checks_evidence.py`): ENG-276 depends on ENG-268, which depends on ENG-267, so the order is already fixed. `commands/upgrade.md` is a hub file.

No scratch checkout was made.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-276-port-checks-evidence.md
risk: standard
questions: 0

# ENG-304 ticket report 3 (re-spec)

File: `tickets/ENG-304-port-pull-main.md`. Re-spec 1 folded in all four mechanical gaps from spec-gate-2, with the pattern searches done.

- `scripts/allow.sh` in Scope item 3 is now `scripts/allow.py`'s `("pull-main", " *")` entry, which needs no edit.
- `origin.commit` is now a rule: a commit reachable from the base at which `scripts/pull-main.sh` is a file with the recorded behavior. Criterion 1 is the end state: the model passes for the `sh` impl (replayed from that commit, with the `.sh` gone) and for the `py` impl.
- The six markers are listed by name. The skip rows of `test_pull_main.py` derive from the loaded model's transitions.
- ENG-283 overlap: Scope states that ENG-283 drops `scripts/pull-main.sh` from its comment list. **Manager action:** re-spec ENG-283 to remove it (line 35 of that ticket). I did not edit ENG-283.

Lint: no errors. The `sibling-overlap` warnings are one-line edits in hub files and stand, as in the spec-gate note. No diagrams. Open questions: 0.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-304-port-pull-main.md
risk: standard
questions: 0

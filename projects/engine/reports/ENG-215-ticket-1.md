# ENG-215 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-215-document-state-dir-gitignore.md

Summary: Docs ticket (Milestone none, component scripts, Priority low, Risk standard, 0 LOC, about 4 doc lines). It edits one doc, `docs/guide.md` `### Layers`, which describes `scripts/init-state.sh` (the new state dir's `.gitignore`) and `migrations/017-state-scratch-ignore.sh` (the same rules for existing state dirs). Three claims are missing there: the state branch tracks every file the `.gitignore` does not ignore; the `.gitignore` ignores `worktreeRoot` and `scratch` / `scratch-*` directories at any depth, and existing state dirs get the rules by state upgrade; agent scratch files never go under the state dir outside `worktreeRoot`. The doc's `worktrees/` sentence stays true. A search over docs, README, init command, templates, and references found no other statement the change makes untrue.

Risk: standard, not low. `docs/guide.md` is the doc CONTEXT.md names as authoritative for state files.

Depends on ENG-210. Migration 017 and the new `.gitignore` rules are not at `origin/main` (ENG-210 is `needs_review`), so the ticket describes ENG-210's end state.

Diagrams: none (one-line sentence).

Open questions: none.

Lint: `ticket-lint.py --graph --spec` has no errors. One `sibling-overlap` warning is left: ENG-211 also names `docs/guide.md`. ENG-211 is open and not integrated, so run `ticket-deps.py` before adding the row. It should add ENG-211 to `Depends on`. I did not add it myself, because I did not read ENG-211's Scope for a real conflict. ENG-211 is on the bot, and the two edit different guide sections. Earlier runs also warned about the README and the shared rules; I removed those path mentions from Scope because the ticket does not edit them.

Not done, by instruction: BACKLOG.md and the graph are untouched. No scratch checkout was made.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-215-document-state-dir-gitignore.md
risk: standard
questions: 0

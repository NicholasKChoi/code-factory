# ENG-222 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-222-link-py-urls.md

Summary: "Add link.py to build PR, preview, code, and state-file URLs". Feature, component scripts, M5 (M5.2), risk standard, about 180 LOC, no dependencies, On merge none. Scope: new stdlib `scripts/link.py` (code, state, pr, preview; exits 0/2/3 with the header stating stdout forms and caller actions), one `allow.sh` base rule, a `commands/upgrade.md` bullet, and `tests/acceptance/test_link.py` on `ScratchCase`. Plan defaults #1 (preview picks the newest deployment, by `created_at`, whose newest status is `success` with a non-empty `environment_url`, any environment) and #2 (absolute state paths under FACTORY_DIR made relative, paths outside exit 3, `#L` on state, `b < a` exits 3) are written into Scope and criteria. Criteria name one failing case per exit-3 row of the design table.

Diagrams: none (single component).

Open questions: none.

Overlap: lint warned `sibling-overlap` with ENG-228 over `docs/guide.md`. I removed the name from Scope (the guide edit belongs to the filers ticket), and the lint is now clean. `docs/guide.md` is a hubFile anyway.

Lint: `ticket-lint.py --graph --spec` exits 0 with no output. No scratch checkout was made, and the design's Docs line is not needed (a Feature).

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-222-link-py-urls.md
risk: standard
questions: 0

# ENG-296 ticket report 8 (re-spec 3)

Folded in the one [mechanical] gap from spec-gate-7. Scope item 3 now has a negative-row mount test (a longer path starting with `<dir>/.git`, `<dir>` itself, a path differing only by a space; each converts normally and exits 0). A stub `git` on `PATH` records its calls and none may run in the matching-mount case. The exit-3 criterion names both, tagged (respec 3). I added a `## Re-spec 3` section. Size, risk, dependencies and diagrams are unchanged.

Lint exit 0. Warnings that stand: `sibling-overlap` with ENG-295, which the spec-gate already accepted because both edit whichever init-state file exists. The two `code-search` warnings are on criteria 10 and 12, which are a test run plus a reader search and the pre-existing-tests rule plus lint, not code searches.

Open questions: 0.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-296-port-migrate-state.md
risk: high
questions: 0

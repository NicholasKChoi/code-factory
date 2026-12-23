# ENG-319 ticket 1

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-319-serve-port-validation.md`

Bug, standalone (Milestone none), component scripts, Priority low, Risk standard (a CLI behavior change: a bad port now exits 2; it touches no `criticalPaths` file and no strong-model trigger). LOC estimate 15. Depends on ENG-288.

Root cause (read at `origin/eng-288-port-serve`, `scripts/serve.py`): `start`, `stop`, and `status` join the raw `<port>` into `<state>/<port>.pid` and `<port>.log`. `../x` therefore escapes the state dir. `stop` would read, signal the group of, and remove a file outside it. The old `serve.sh` did the same. The gates missed it because every test passes a numeric free port. No other script builds a path from a port argument.

Fix: one canonical-port check (ASCII digits, no leading zero, 1 to 65535) called by all three subcommands before any path is built. A bad port exits 2 with a stderr message naming the value. The argument-count usage check still runs first. `references/common.md` Processes gets one sentence stating the rule. The regression test goes in `tests/acceptance/test_serve.py`, with a planted pid file outside the state dir that must survive `stop`; it fails at the base. The serve model is not edited, because its `sh` implementation (the old `serve.sh`) accepts any port.

Docs: `references/common.md` Processes is recorded on the `Docs:` line. No `docs/` or README section covers serve, so no `## Proposed docs item`.

Diagrams: none required. Open questions: none.

Lint: no errors. One `sibling-overlap` warning stands: ENG-283 also names `references/common.md`. This ticket edits one sentence in Processes, and the rebase agent can resolve a conflict mechanically. ENG-288 is the only dependency, and it edits the same `serve` lines in common.md. The other overlap warnings went away when Scope stopped naming the unchanged prompt files.

Out-of-scope findings: none.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-319-serve-port-validation.md
risk: standard
questions: 0

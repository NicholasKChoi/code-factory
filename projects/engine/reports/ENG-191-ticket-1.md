# ENG-191 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-191-take-request-crash-keeps-request.md

Bug, component bot, Risk high (guards the "No owner answer is lost" invariant; order of rename, read, remove, start), about 40 lines, Depends on ENG-178 (read `take_request` at its branch tip 96c1710). Two defects, both root-caused:

- A bot crash between the `.taken` rename and the remove leaves a file no sweep reads. The ticket requires recovery of a leftover whose pid is not running, acted on like a request at the path (interactive-hold and yield checks, `covered`, `lean=yes`, one start), with precedence rules when a newer request exists. It keeps the rename-before-read order.
- `RequestLoopTest.__init__` does `setattr(self, methodName, wrapped)` with a plain function, not a bound method. The loader then calls the class function with no `self`. I reproduced the `TypeError` at the ENG-178 tip. `discover -k` works, so the suite never failed. The criterion has a subprocess test of a dotted-name run.

Diagram: a state diagram of the take path with the leftover transition. Open questions: none. Overlap: none (ENG-178 is the dependency). The `Docs:` line names `docs/guide.md`. No docs item is proposed.

ticket-lint with `--spec` printed no errors or warnings. Risk is `high`, so no self-check was run. No scratch checkout was made.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-191-take-request-crash-keeps-request.md
risk: high
questions: 0

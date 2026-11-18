# ENG-097 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-097-merge-message-pr-json-over-stdin.md

Summary: Bug, component scripts, Milestone none, Priority medium, Risk standard (adjacent invariant "Merging stays gated"; no criticalPaths hit), about 15 LOC, no dependencies, On merge none. Lint passes.

Verified at origin/main: line 85 of `scripts/merge-message.sh` is `python3 - "$view" ...`. I reproduced the limit: a 200 KB argument to python3 fails with "Argument list too long". The script would end in `body build failed: python3 exited 126`, exit 1, which the manager treats as a merge-failed decline. I did not run the script itself.

Other large data in the script: none. The `project`, `pr`, and `trailer` arguments are short, and `printf '%s\n' "$body"` is a builtin with no limit. An environment variable is not an alternative to the argument, since it has the same 128 KiB per-string cap.

Catch for the implementer, written into Scope: the python program already arrives on stdin through the `python3 -` heredoc. Reading the JSON from stdin therefore needs the program passed another way (`-c`) or the JSON read from a file. The implementer chooses.

Criteria: regression test with a fake-gh body over 128 KiB (asserts the size first, fails at base with exit 126), content parity with an unpadded body, `\r\n` and non-ASCII preserved, no leftover files, bash -n and shellcheck, CHANGELOG bullet, existing tests unchanged.

Diagrams: none (single-component). Open questions: none. Overlap with ENG-096 and ENG-098: none (they touch only `commands/manage.md`; this ticket's Out of scope names it). No scratch checkout was made.

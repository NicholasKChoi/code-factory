# ENG-204 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-204-mutation-items-nested-repo-stderr.md

Bug, component scripts, Milestone none, Priority low, Risk standard (a `scripts/**` path is adjacent to the "Merging stays gated" invariant, so not low), about 10 LOC, no dependencies.

Cause, reproduced read-only in a scratch repo: the untracked-file loop in `scripts/mutation-items.sh` opens each entry as a file. A directory (an untracked nested repo, and also an untracked directory symlink) raises `IsADirectoryError`, and the `except OSError` branch prints `skipped <path>: unreadable`. The exit stays 0. The fix skips directories silently there and keeps the message for real unreadable files. The directory-symlink case has the same noise, which the backlog item did not name. Criteria cover the nested repo, the symlink, an unreadable regular file that keeps its message (so the skip cannot widen to every `OSError`), and the nested-repo and uninitialized-submodule hash cases.

Why the tests missed it: the ENG-192 stamp tests assert only the hash and the exit code, never stderr.

Docs: the `docs/guide.md` GATES row says nothing about this stderr line, so no doc edit is in Scope. The `Docs:` line names the row.

Diagrams: none required.

Open questions: none.

Overlap: `ticket-lint.py` first warned `sibling-overlap` against many open tickets over `docs/guide.md` and `tests/`. I removed both names from Scope, and lint now exits 0 with no warnings. No dependency was needed. The ticket does not overlap ENG-192, which is integrated.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-204-mutation-items-nested-repo-stderr.md
risk: standard
questions: 0

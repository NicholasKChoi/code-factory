# ENG-312 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-312-document-code-repo-resolution.md

Summary: Docs, component scripts, Milestone none, Priority low, Risk low, 0 business LOC, Depends on none. The ticket adds one row or short paragraph to `docs/guide.md` "Where state lives". It describes `scripts/code-repo.sh` and states three claims, each checked against `origin/main`:

1. It prints the main checkout for a path (default: the current directory).
2. It resolves from the `code-factory.repo` git config first, then the parent of `git rev-parse --git-common-dir`. The key is `code-factory.repo`; there is no `code-repo.repo`.
3. For a path outside a git repo, or a nonexistent path, it prints nothing on stdout and exits non-zero with git's message on stderr.

I ran the script on `/nonexistent` and on `/tmp`. Both exit 128 with git's fatal text on stderr.

The script's own header at `origin/main` already states the source and exit 128, so only the guide is missing. No other doc, README section, or prompt describes the script. The prompts only call it. The callers' comments already treat a failing call as a failure.

Diagrams: none. The ticket uses the one-line "no diagram required" sentence.

Open questions: none.

Lint: `ticket-lint.py` reports no errors. Two `review-only` warnings stand, because the criteria cover doc text that no test can run, which the lint allows.

Overlap and `sibling-overlap` warnings:
- **ENG-268.** I listed no dependency. Its Scope shares no file with this ticket that either one edits. The lint matched only on the path strings I had written into Scope, and I removed those.
- **ENG-269, ENG-283, ENG-295.** They name `scripts/code-repo.sh`, but this ticket only describes it and does not edit it.
- **ENG-269 port.** It renames the script to `code-repo.py`. The ticket tells the implementer to avoid the extension in the guide so the text survives the port.
- **ENG-268, ENG-284, ENG-285, ENG-305 and ENG-309 on `docs/guide.md`.** I left these parallel. They are draft M7 port tickets that edit other sections of the guide, mainly the drive-loop and question-bot blocks. This ticket edits only the "Where state lives" section. Setting a dependency would hold a low-priority docs fix behind the end of M7. If the manager wants strict serialization, add ENG-309 as a dependency.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-312-document-code-repo-resolution.md
risk: low
questions: 0

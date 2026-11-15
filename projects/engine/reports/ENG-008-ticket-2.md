# ENG-008 ticket (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-008-document-managers-and-footer-hook.md

All six gate gaps and notes folded in:
- manage.md prose fix allowed (Manager lock sentence naming the "status line"); the criterion is restated as only .md files change, no .sh/.py/.ts/.json, and commands/*.md changes are prose only.
- Invariants: "Rules agree across agents" and "Plugin paths stay portable", plus a criterion that lock/phase/takeover statements agree across guide.md, manage.md, managers.md.
- No-lease-length/poll rule limited to text this ticket adds to README.md and docs/guide.md.
- CHANGELOG Unreleased line added to Scope and criteria.
- "dim" dropped; the host-renders-SessionMode-in-footer assumption is listed under Unverified assumptions.
- Truth criterion is now checklist (a)-(h); lock.sh exclusion reworded (names six subcommands, no arguments).
- Depends on ENG-007; ENG-006 guide.md conflict risk noted in Scope. Notes (no "lapsed lock returns on renew", no kind or full phase promise) added to Scope.

Lint: only the expected Type Docs error (ENG-007). Diagrams: none required. Open questions: none. Overlap: ENG-006 (guide.md merge conflict only).

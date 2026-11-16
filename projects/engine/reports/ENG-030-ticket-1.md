# ENG-030 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-030-drive-triage-skipped.md (lint clean)

Summary: Bug, component `commands`, standard priority and risk, ~30 LOC of prose, no dependencies, On merge none. Root cause: backlog intake runs only in Mode `run` step 0 (plus discovery and milestone stage 0 for their own items). A drive pass whose pick is `milestone` (first match whenever `checkpoint.json` `milestone` is set), `debug`, `discover`, or `retro` never reaches it, and no mode logs intake, so skips are invisible. Fix: make intake a step of every drive pass before the pick, add run-log lines (count found plus action, and per-item `triage:` lines), update the pipeline docs, guide and README statements that say otherwise. Scoped to triage text only and must apply over the owner's uncommitted manage.md edits (not depended on).

Diagram: control-loop flowchart (read/act/record).
Open questions: none.
Overlap: ENG-031 (#64 init/allow) touches commands/manage.md but is held; different passages. No scratch checkout made (read-only, origin/main via git show).

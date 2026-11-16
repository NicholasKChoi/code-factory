# ENG-030 ticket report 2 (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-030-drive-triage-skipped.md (ticket-lint clean)

Summary: "Triage untagged backlog items in every drive pass, and log it". Bug, component `commands`, standard priority and risk, about 35 lines of prose, no dependencies, On merge none. All three spec-gate-1 gaps are folded in:
1. One rule in Backlog intake: intake runs exactly once per pass, after the lock and before the picked mode's own steps. It applies to every pass entered through `next` (drive or interactive, any pick) and to a named `run`. A named `discover` or `milestone <id>` runs the shared step where its pipeline does today. A named `debug` or `retro` does no intake. A non-`run` pick gets intake but not reconcile. `run` step 0, discovery.md step 4 and milestone stage 0 refer to the rule and do not restate it. pipelines/discovery.md and pipelines/milestone.md are now named Scope edits. One count line per pass, with no second count line on a `run` or `discover` pick.
2. Dropped the Scope bullet and the criterion clause about the owner's uncommitted edits. Kept "no hunk outside the triage-related passages" and named those passages.
3. Changed "manager.md" to `commands/manage.md`. The doc-search criterion now names discovery.md step 4 ("a drive pass leaves them for the next `run`") and milestone.md's `0 criteria` table row (line 14 at the base).

Also added: Invariants now include "Plugin paths stay portable" (spec-gate note) and "No owner answer is lost" (stage 0 must not double-file triage questions). There is a criterion that stage 0 files no duplicate triage question and keeps the criteria and triage questions in one owner wait.

Checked: at origin/main, a search for "a drive pass leaves them" matches manage.md Backlog intake and discovery.md step 4, which matches what Scope implies. No tests read the triage prose.

Diagrams: the control-loop flowchart (read/act/record) was updated to show lock, then intake once, then the mode's steps.

Open questions: none.

Overlap: none new. ENG-031 (init/allow) touches commands/manage.md in different passages. No scratch checkout was made; I read with `git show origin/main:`.

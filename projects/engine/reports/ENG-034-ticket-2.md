# ENG-034 ticket report 2 (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-034-update-pr-stale-risk.md (ticket-lint clean)

Summary: "Rewrite update PR bodies pushed before a non-fast-forward stop". Bug, component agents, Milestone none, Priority high, Risk high. About 30 lines of prose (tech-lead.md step 3's non-fast-forward rule and Report back; manage.md Batch gate step 4's non-fast-forward sentences). Depends on none, On merge none. Ten criteria; five tagged `(respec 1)`.

Spec-gate 1 gaps folded in:
1. Auto-merge mechanism: a failed rewrite is recorded as an open `needs-you:` line, which Auto-merge's existing "no human-stop or `needs-you:` line is open on it" condition already excludes. No new field, Auto-merge section not edited.
2. Unreachable retry: the manager retries the `gh api` PATCH itself, so no tech-lead relaunch and no Batch gate step 1 change. Tech-lead saves a failed body to a file under `$PROJECT_DIR/reports/` (the scratch is removed) and names it in the report. The manager retries once at tech-lead return, logs `needs-you:` if that fails, and retries on each later Batch gate. The line closes when a retry succeeds, or when a later tech-lead update run rewrites the body; the stale file is then not applied.
3. Vague criterion 5 replaced: step 3 keeps `NEEDS HUMAN REVIEW - no PRs opened` and states it means no PR was created; Blockers found's "Push nothing" paragraph is unchanged.
4. Description: decided unchanged ("with blockers it pushes and opens nothing" is the pre-push path and stays true).
5. Sibling hunk: the manage.md hunk is widened to step 4's non-fast-forward sentences only. Step 1 and Auto-merge are not touched.

Checks run: `git grep` at origin/main (95c4177) for "non-fast-forward" and "no PRs opened" over agents, commands, pipelines, references, docs, README.md. The non-fast-forward stop appears only in tech-lead.md step 3 and manage.md Batch gate step 4, as Scope states. No mutation criteria. No scratch checkout made.

Diagrams: control-loop flowchart (read, act, record), extended with the failed-rewrite path and the manager's retry and needs-you lifecycle.

Open questions: none.

Overlap: ENG-031 also edits tech-lead.md step 3 (push step) and the description, and manage.md Batch gate steps 1, 2, and 4. ENG-033 edits step 1 and the skip sentence. This ticket keeps its hunks to the non-fast-forward sentences in tech-lead step 3 and manage step 4, so expect a textual merge near ENG-031's step 3 and step 4 edits. No ticket deletes or replaces this code.

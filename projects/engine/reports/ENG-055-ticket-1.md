# ENG-055 ticket report 1

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-055-open-pr-pass-skip-checks-without-max-merge-risk.md

Summary: Bug, component commands, Milestone none, Priority low, Risk standard (adjacent invariants "Rules agree across agents" and "Merging stays gated"), about 15 lines of prose. Root cause: manage.md Open-PR pass copied "under the unchanged Auto-merge conditions" without the empty-`maxMergeRisk` gate that Batch gate step 5 has, so step 3 runs checks-evidence.sh (up to 5 min ci-wait) and step 5 files needs-you lines although nothing can merge. Fix: with `maxMergeRisk` empty the pass runs reconcile, intake, and end only. Prose-only criterion with a concrete scenario, a criterion that the set case is unchanged, agreement of the other statements (manage.md drive end text, stage table, Auto-merge callers, pipelines/retro.md), CHANGELOG. Also fixes the retro.md "auto-merges those that qualify" statement if it reads unconditional.

Design choice made without asking: with empty `maxMergeRisk` the pass still reconciles, and files no needs-you line (no per-pass noise). Owner may prefer otherwise; not raised as a question.

Diagrams: none. Open questions: none. Overlap: none with open tickets (ENG-049 introduced the pass and is integrated). Lint: clean. No scratch checkout made.

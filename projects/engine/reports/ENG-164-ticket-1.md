# ENG-164 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-164-scratch-file-per-agent-subdir.md

Summary: Chore, component agents, Milestone none, Risk low, about 0 business-logic lines (prompt prose). Source GitHub issue #220. `references/common.md` Shell commands scratch-file bullet gets a per-agent, per-ticket subdirectory rule (never the scratchpad root or a relative path). Other statements the search found: `agents/research.md` (high-effort row) and `agents/suite.md` step 4 must agree; `agents/review.md` "scratch dir" means the scratch checkout, left alone unless it reads otherwise. CHANGELOG entry. No test (prompt wording is never tested). No dependencies.

Diagrams: none (single-component, one-line sentence).
Open questions: none. Overlap with tickets: none.
Note: the discovery report named in the prompt does not exist at that path; the GitHub issue text could not be read (gh output was a GraphQL deprecation error), so the ticket rests on the prompt's description and a search of the prompts.

Low-ticket self-check (spec-gate items 1-15, 17): searches for items 2, 11 and 17 done and listed in Scope (scratchpad, TMPDIR, scratch file across agents, commands, pipelines, references, docs, README). Items 1-15, 17 ok or n/a (no code, no tests affected, no external behavior, no diagram trigger, no input boundary). Lint changed: Invariants field now names Merging stays gated and Plugin paths stay portable. ticket-lint with --spec exits 0.

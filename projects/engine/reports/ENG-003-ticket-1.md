# ENG-003 ticket author report 1

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-003-checkout-sh-task-fetch-remove.md` (lint clean).

Summary: "Add checkout.sh with task, fetch, and remove (clone-based task checkouts)". Feature, M1, scripts, Risk high (concurrency and ordering, new contract; the create race and reconcile order decide whether work is lost). About 250 lines of bash. Depends on ENG-001 (must be `integrated`; stated in Context). Covers M1.3 and the task create, reuse, and remove part of M1.2. Files: new `scripts/checkout.sh`, `scripts/allow.sh` (rule and header), `scripts/code-repo.sh` (header only), `CHANGELOG.md`. Criteria cover every row of the design's task/fetch/remove tables (source order, base forms, reconcile cases, exit 0-5, create race and tmp cleanup, legacy and non-clone paths, name rules, worktreeRoot, fetch rules, remove without guards), the clone config and contents contract, `.git/worktrees` absent, `locate.sh` and `run.sh` from inside a clone, no `gh` call, and the allow.sh rule.

Diagrams: a Mermaid data-flow flowchart (crosses components) and a read/act/record flowchart for `task` reconcile ordering.

Choices to note:
- The header and dispatch cover only `task`, `fetch`, `remove`; C and D extend them (unknown subcommand is exit 2). `remove` accepts task-branch or scratch-name syntax.
- Helpers C and D reuse are listed in Scope as functions to write here.
- One behavior the design leaves open: untracked-only dirt on a "move needed" reconcile. The criterion makes the implementer pin and report their choice rather than inventing a rule.
- Unverified assumptions list git local-clone hardlink and cross-mount fallback, forced local fetch into a clone, `mv -T`, `check-ref-format`, and `git cherry`.
- On merge is `none` (ENG-001 sets the harness fields).

Open questions: none.

Overlaps: none with ENG-001 or ENG-002 (ENG-002 only adds test files). `scripts/checkout.sh` dispatch and header are shared with future C and D tickets, which will rebase on this one. `commands/init.md` Permissions does not enumerate allow rules, so no doc outside `allow.sh`'s header goes stale here.

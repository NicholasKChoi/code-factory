# ENG-256 re-spec report (ticket-2)

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-256-manage-callers-call-merge-qualify-open.md`

Re-spec 1 folded in both designer decisions.

- **Checks input at step 5:** with `requireChecks` true and no checks call having judged the head this pass, Batch gate step 5 first makes the foreground `checks-evidence.sh` call that Open-PR pass step 3 makes. It passes that call's exit and line as `<checks>` and never a made-up value. The open question is deleted, and a new criterion (respec 1) covers it.
- **After-merge reconcile:** Scope gains an "After-merge reconcile" item.
  - It covers Auto-merge's exit 0 bullet (a one-sentence edit in the section ENG-252 rewrites), Open-PR pass step 4, and any Batch step 5 or babysit On GREEN wording that reconciles after a merge.
  - Each site becomes one `reconcile.py run` call, with the `rebase-above` line ignored there.
  - It also covers the one sentence in `run` step 0 saying Auto-merge's reconcile makes no reconcile call, which this makes untrue. Skip it if ENG-257 already rewrote it.
  - A new criterion (respec 1) covers it.
- **Header and out of scope:**
  - Depends on is now ENG-252, ENG-257.
  - The Unverified assumptions line and the Source line now cover the reconcile contract.
  - Out of scope now excludes `reconcile.py` itself and the passages ENG-257 owns (`run` step 0, Mode `merge` step 1, Open-PR pass steps 1 to 2). It still excludes the Auto-merge section except its exit 0 reconcile sentence.
- **Diagram:** it gains the reconcile edge from `merge.sh run` exit 0.
- **Existing work:** the first draft's passages, pointer rule, byte target and Chore criterion stand. A Re-spec 1 section is appended.

## Lint

`ticket-lint.py --graph --spec` prints no errors.

- **Warning (`depends`):** "Depends on ENG-257, which has no graph row". It is expected until the manager adds ENG-257's row.
- **Warnings (`sibling-overlap`):** these stand as in ticket-1. The M6 plan gives each outline separate `manage.md` passages. The overlap with ENG-257 is now covered by the dependency.
- **Stack base:** ENG-252 stays the stack base, and ENG-257 is the second dependency, as you asked. The prose can only be implemented once `reconcile.py` is integrated.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-256-manage-callers-call-merge-qualify-open.md
risk: standard
questions: 0

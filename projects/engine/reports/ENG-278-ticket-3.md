# ENG-278 ticket report (re-spec 1)

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-278-port-stale-body.md`

## Summary

"Port stale-body.sh to stale-body.py with a state-machine model" is a Feature in M7, component scripts. It is standard risk, with an estimate of about 200 lines of business logic. It now depends on ENG-264, ENG-266, ENG-268 and **ENG-270**.

**The manager must add ENG-270 to the TASK-GRAPH row's dependsOn.**

The criteria cover:
- the model is total and passes on both impls;
- the arguments that give a usage error exit 2 with no `gh` call;
- (new) the `unsaved` line names `next.py`, the model pattern rejects the `next.sh` form, and an old `next.sh` log line is still counted as open;
- `check` exits 3 or 0 as documented;
- decline detail names the `.py`, and the old `.sh` form still parses;
- `script_cmd` resolves the `.py`;
- existing tests keep their assertions;
- no prompt or doc names `stale-body.sh`;
- lint and the load-budget and allow-coverage tests pass.

No diagram: one component, outside the core loop.

## Findings folded in

- **Spec gap 1 [mechanical], lint `path:` errors.** Item 2's heading now reads "The new file `scripts/stale-body.py`". Every later bare mention in Scope items 2 to 5 says "the new". I checked the whole pattern: the lint now prints no `path:` error and exits 0.
- **Spec gap 2, ordering against ENG-270.** I picked "ENG-278 depends on ENG-270", the same order ENG-277 and ENG-279 use.
  - I read ENG-270's Scope. It changes `stale-body.sh`'s header and its `unsaved` line to `next.py`, and adds a `stale-body.sh unsaved` → `next.py` test.
  - So this ticket now reads `stale-body.sh` at ENG-270's end state. The docstring keeps `next.py`. The model pattern for the `unsaved` line pins `next.py` instead of accepting both names (new criterion 3).
  - Seeded run-log fixtures may still hold old `next.sh` lines, because `check` and `sweep` find the line by its `body rewrite unsaved` text.
  - The `test_automerge.py` and `test_stale_body.py` fixtures keep ENG-270's end-state text.
  - Out of scope no longer carries the `next` rename.
- **Note on the `check` argument cap.** I confirmed it at the base: `case ${1-}:$#` with `check:[4-9] | check:[1-9][0-9]` means 100 or more arguments fall through to `usage`. The model records this as an exit-2 usage error, the `.py` keeps the cap, and the usage criterion names the case.
- **Related site I found.** ENG-280 (port `merge.sh`) also touches the `merge.sh` header comments that name `stale-body.sh`. Item 5 now says that if ENG-280 lands first, the site is the new `merge.py` docstring, under the same every-site rule.

## Lint and overlap

`ticket-lint.py --spec` reports no errors. The only warnings left are `sibling-overlap`. They stand for these reasons:
- **`commands/manage.md`**: a REPO.md hub file.
- **`commands/upgrade.md`, `references/manage/*.md`, and the `automerge.py`, `gate.py` and `run-pass.py` docstrings or messages**: siblings (ENG-269, 272, 273, 275, 276, 279, 280, 281, 284, 299 and others) edit other lines of these files. This ticket only renames `stale-body.sh` mentions there. Spec-gate round 2 judged these a merge-order matter for the rebase agent, not throwaway work.
- **`agents/tech-lead.md`**: named in Scope only to say this ticket does not edit it.
- **`scripts/merge.sh`**: shared with ENG-273, 275, 276, 277 and 280. This ticket edits only header comments, and the ENG-280 case is covered in Scope item 5.
- **`tests/acceptance/test_automerge.py`**: shared with ENG-275, 276 and 280. This ticket edits only `STALE_STUB` and one detail row.

Open questions: none.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-278-port-stale-body.md
risk: standard
questions: 0

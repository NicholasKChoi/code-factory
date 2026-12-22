# ENG-278 ticket report

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-278-port-stale-body.md`

## Summary

"Port stale-body.sh to stale-body.py with a state-machine model." The ticket is a Feature in M7, component scripts. It is standard risk, with an estimate of about 200 lines of business logic. It depends on ENG-264, ENG-266 and ENG-268.

Risk is standard because `stale-body.sh` is not in REPO.md `criticalPaths`, and no strongModelTrigger applies. It is adjacent to the invariants "Merging stays gated" (it does a `gh api` PATCH of a PR body only), "Rules agree across agents", and "Plugin paths stay portable". Those three are in the Invariants field.

Criteria cover:
- The model is total and passes on both the `py` and `sh` impls.
- The usage-error matrix exits 2, with no `gh` call.
- `check` exits 3 or 0 as the header says.
- The decline detail names the `.py`, and parsers still read the old form.
- `script_cmd` resolves the `.py` once the `.sh` is gone.
- Existing tests keep their assertions.
- No prompt or doc names `stale-body.sh`.

Findings that shaped the Scope:
- `stale-body.sh` has no shell callers. `merge.sh` calls `automerge.py`, and `pr.sh` only writes a file with `stale-body` in its name. So no shell call line changes.
- The Python callers are `gate.py`, `automerge.py` and `run-pass.py`. They go through `script_cmd` after ENG-265.
- Q1 applies to `automerge.py`: its two messages, `stale-body.sh check exited <n>` and `check could not start`, become `.py`. They end up as decline-line detail. `declines.py` treats that detail as opaque text, but I did not read `next.py`'s use of it. The criterion makes the implementer confirm there is no parser, and the test feeds a decline line with the old `.sh` detail.
- The prompt and doc sites found are listed in Scope as examples under a rule:
  - `commands/manage.md` (2 lines)
  - `commands/upgrade.md` (the allow-rule check list entry)
  - `references/manage/drive.md`, `merge.md` and `prs.md`
  - docstrings in `automerge.py`, `gate.py` and `run-pass.py`
  - header comments in `merge.sh`
- Test sites:
  - `test_stale_body.py`: one path edit in `StaleBodyCase.sb`.
  - `test_automerge.py`: the `STALE_STUB` at the `stale-body.sh` path, and the `stale-body.sh check exited 7` detail text.

No diagram: a single component, not a core loop.

## Overlap and lint

- **The `next` name in the `unsaved` line.** The `unsaved` line names `next.sh exit <code>`, and `pr.sh` prints the same text. Under Q1 that rename belongs to the `next` port (G, ENG-270), whose ticket I could not read.
  - I put it out of scope here: `.py` keeps the base text, and the model pattern accepts `next.(sh|py)`.
  - The `NEEDS` regex does not depend on that name, so the two ports do not conflict beyond one text line. I added no edge. If G also edits that line, the rebase agent resolves it.
- **sibling-overlap warnings.** The lint warns for ENG-267 on `commands/manage.md` and `commands/upgrade.md`.
  - `commands/manage.md` is a REPO.md hub file, and plan M7 names both as hub conflicts for the rebase agent.
  - ENG-267 edits manage.md's Call shape and Denied-call text and the upgrade.md allow commands. This ticket edits other lines of the same files, so I added no dependency. The warnings stand for that reason.
- **Other lint output.**
  - The "does not exist at origin/main" warnings are for new files (`stale-body.py`, `test_modelcheck.py` and similar) and are expected.
  - "Depends on ENG-268, which has no graph row" is because the manager has not added the row yet. The dependency is as instructed.
- **Open questions:** none.
- **Prose-only or Bug items:** none, because this is a Feature.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-278-port-stale-body.md
risk: standard
questions: 0

# ENG-271 ticket report 3 (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-271-port-small-three.md

## Summary

This is a re-spec of "Port agent-foreground-guard, tree-record, and pr-comments to Python" (component scripts, M7, Feature, risk standard, about 70 business LOC). It depends on ENG-264, ENG-266 and ENG-268, all integrated. I read the code at `origin/main` c4a1099. All three spec-gate-2 gaps are folded in:

1. **`drive-loop.sh` header edit dropped** (mechanical gap). Line 29 of the header names the guard with no extension, so there is nothing to edit. Scope now says `drive-loop.sh` is not edited, and the lint criterion names only `scripts/retro-gather.sh`.
2. **`PluginUpdateTest` helper rule added** (untagged gap, re-explored). Spec-gate called the class `DeferredDriveTest`, but at the base it is `PluginUpdateTest`. I read its helpers. `script(name)` maps every name in `RESOLVED` to `<name>.sh`, and `RESOLVED` holds `lock` plus the three guards. That breaks these tests once the guard is `.py` only:
   - the missing-at-start test
   - the debounce-removal test
   - `test_lock_and_guards_serve_in_either_form`
   - `test_guard_hooks_are_built_per_session`, which swaps `agent-foreground-guard`

   The new Scope rule:
   - `script()` follows the form the copy holds.
   - The either-form test still serves every resolved name as `.sh` only, as `.py` only, and with neither file. A `.py` name gets a `.sh` stand-in for its `sh` row.
   - The per-session test swaps a guard that is still `.sh`, and the foreground guard's `.py` command is the same in both sessions.

   The rule holds whichever sibling port lands first. A new criterion `(respec 1)` states the result as a property. Criterion 8 now says "a guard that has only a `.sh`" instead of "the other two".
3. **Retro-gather test change named** (mechanical gap). `setUp` copies `pr-comments.py`. `test_a_pr_comments_py_alone_runs_and_its_output_is_the_source` drops its `os.remove` of the `.sh` and keeps the stub written over the real `.py`, along with its argv and output assertions.

I searched the whole pattern again at the base: `git grep` for `agent-foreground-guard.sh`, `tree-record.sh` and `pr-comments.sh`, plus the extensionless names in `tests/`, `bot/` and `scripts/`. Apart from the `PluginUpdateTest` helpers above, every site is already in Scope. `modelcheck.py` `BASE_NAMES` and the `allow.py` table list extensionless names and need no change.

Diagrams: none (single component, outside the core loop).

Open questions: none.

## Overlap

- **Sibling-overlap warnings left standing.** The lint prints only `sibling-overlap` warnings, the same set spec-gate-2 accepted. They name `commands/upgrade.md`, `references/common.md`, `agents/*.md`, `scripts/drive-loop.sh` and `test_drive_loop.py`, which ENG-269/270/272-305/307 also touch.
  - Each ticket edits different lines: one call line, one guard in `session_hooks`.
  - `drive-loop.sh` is now named only to say it is not edited.
  - These can run in parallel. The ticket that merges second needs a mechanical rebase.
- **Same latent gap in sibling tickets.** ENG-289 (lock port), ENG-290 (agent-phase port) and ENG-292 (cap-guard port) also remove a `RESOLVED` name's `.sh`. Their Scopes do not name `PluginUpdateTest`'s `script()`/`py_form` helpers or the per-session swap test. Whichever of them lands first after this ticket inherits the "follow the form the copy holds" rule. The last guard port must change the per-session test so it swaps a `.py`, because no `.sh` guard will remain by then. The manager may want to pass this to their re-specs.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-271-port-small-three.md
risk: standard
questions: 0

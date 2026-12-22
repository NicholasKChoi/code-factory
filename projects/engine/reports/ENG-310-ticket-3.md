# ENG-310 ticket report 3 (re-spec 1)

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-310-migration-021-prune.md`

## Summary

"Migration 021 prunes stale `.sh` allow rules; `allow --prune`". Component: migrations. Size about 110 business LOC (021 migration about 65, `allow.py --prune` about 45). Depends on ENG-309, ENG-267, ENG-268, ENG-297. Risk standard. The 11 criteria cover: `--prune` matching (removed, kept, symlinked root); output and idempotence; edge paths, now with the wrong-type exit; migration file selection, result, the no-write/exit-3 path, and failures; header lines read by `state-version`/`upgrade-plan`; the docstring; suite and lint; invariants.

## What was wrong, and the fix

I wrote the ticket against the expected end state of ENG-267 and ENG-268. I did not read the integrated `allow.py` and `020-python-allow-rules.py` at origin/main. That one cause sits under all three gaps, and under a fourth problem the gate did not flag:

- **Wrong-type handling (gap 1).** Base `merge` checks no types on `permissions`. Scope item 1 now states the rule for `--prune`, with or without `--print`:
  - **Trigger:** a top level that is not an object, a `permissions` that is not an object, or a `permissions.allow` that is not an array.
  - **Result:** exit 1 with no stdout, and one stderr line in the form of `read_settings`'s sandbox check. The line uses the key path `permissions` or `permissions.allow`, or names the top level. The file stays byte-identical, and the implementer's test pins the exact text.
  - **In the migration:** 021 selects such a file, as 020's `read_rules`/`ours` do. It then fails in the `--print` plan before any write and passes through `allow`'s stderr and exit code.
  - **Criteria:** 3 and 7 now include these cases.
- **Docstring (gap 2, mechanical).** The ticket now names the base sentence "Existing settings are kept; rules already present are not duplicated" as the one to amend. My own search of the docstring found two more sentences that `--prune` makes untrue: the `--print` paragraph and the "Prints `<settings>: added N rule(s)`" sentence. Both are listed in Scope. Criterion 9 is reworded to match.
- **Lint paths (gap 3, mechanical).**
  - The Scope preamble now separates what is at the base (`allow.py`, 020, the `.py` dispatch) from what is ahead of it.
  - `migration-check.py` is marked "new in ENG-297, not at the base".
  - The archived allow implementation is described as the commit that `allow.json` `origin` names, which `test_allow_model.py` runs through `Scratch.old_scripts`.
- **Same cause, not flagged by the gate.** 020 at the base prints `normal-shell:` lines through `plugin.printed("allow")`, with paths shell-quoted. The ticket had an unquoted literal form. Scope item 2 and criterion 6 now use 020's form, and the test runs the printed command.

## Lint

- Two lint warnings were fixed:
  - `scripts/allow.sh` was flagged as not at the base. It is now described without naming that path.
  - `sibling-overlap` with ENG-312 came from the token `origin/main`. It is now written unbackticked.
- One warning stands:
  - `review-only` on criterion 9, the docstring. Its wording is prose that no test can run, and spec-gate report 2 accepts a reviewer check.

The self-check of items 1 to 15 and 17 was skipped because the ticket is standard risk.

## Searches

I searched `test_allow.py`, `test_python_allow_rules_migration.py`, `scripts/`, `commands/`, `docs/` and `README.md` for:
- the flag set;
- the "not duplicated" sentence;
- a wrong-typed `permissions`.

No existing test pins any of these, so no test changes. The `stateVersion` equality tests stay green when the migration and the bump land together.

## Diagrams

Cross-component flowchart (upgrade → migration → code-repo, settings files, allow.py), updated for the selection of unreadable files.

## Open questions

none

## Overlap

none. The ENG-312 `sibling-overlap` was a false positive: ENG-312 edits only `docs/guide.md`.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-310-migration-021-prune.md
risk: standard
questions: 0

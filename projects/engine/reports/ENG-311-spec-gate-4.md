# ENG-311 spec-gate report 4

Read at origin/main. `code-repo.sh` was run. `ticket-lint.py` reported 0 errors and only `sibling-overlap` warnings, which are judged under Notes.

## Notes

- The five gaps in spec-gate report 2 are closed:
  - Criterion 2 now has a constructible setup: a config value that differs from the common-dir parent.
  - The header takes an `Exit <n>:` line that a test parses.
  - The callers are named, and the new tests cover four of them.
  - `allow.sh:49` is judged and left unedited. I checked the reason: `allow.sh` runs `locate.sh`, which runs `code-repo.sh` in the same cwd under `set -e`. After the fix that fails before `root` is read at line 128.
  - The fixtures that relied on `.` are covered by a rule.
- I ran the fix in a scratch checkout, splitting the nested `$(dirname "$(git ...)")` into two assignments, and ran the whole acceptance suite. Three modules failed: `test_drive_end`, `test_drive_end_sweep` and `test_take_request`. All three failures came through `lock.sh acquire` outside a git repo, which matches Scope item 5. No other test pins the `.` output. The rule in item 5 covers them and the ticket's examples are named correctly. Scratch checkout removed.
- `link.py` `code_repo` returns `.` at the base, because `os.path.isdir(".")` is true. After the fix it raises `no_url`. `reconcile.py` `fetch_tip` raises `ReadFailed` on a non-zero exit. Both caller cases in criterion 5 can fail at the base, and the claims about them are correct.
- Lint now lists sibling-overlap warnings with about 30 other tickets (ENG-267, 268, 270 to 311 and others). The ticket's dependency paragraph explains ENG-266, 269, 283 and 295 only. The other overlaps come from Scope naming callers, plus fixture edits to `test_drive_end*.py` and `test_take_request.py` that touch setup only. This ticket edits no caller file, so those tickets do not conflict with it, and a conflict is at most a mechanical rebase. It would help to add one sentence saying so, but it is not blocking.

No gaps found on items 1 to 17. Risk `standard` fits: no `criticalPaths` symbol changes, and the change is about 5 LOC of logic.

## Verdict
verdict: READY

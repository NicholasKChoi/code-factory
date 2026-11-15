# ENG-005 acceptance-test 1

Verdict: PASS. Commit f121f205b30f9832b5c3201d0e436ae51450f72e on eng-005-migration-005-task-clones (base tip b751917).
Harness ran: `python3 -m unittest test_task_clones_migration test_checkout` in tests/acceptance: 138 tests, OK (41 new, 97 in test_checkout.py, all pass, so the helper split did not regress it).

File: tests/acceptance/test_task_clones_migration.py (only file committed). py_compile passes; `bash -n` unaffected (no shell edits).

## Tests (class: behavior pinned)
- ConvertBranchWorktree: keeps committed, local-only commit, modified tracked, untracked work, same log, unstaged state, directory-.git clone, admin dir gone, one converted line; clone has only its branch, no origin ref for code-repo-only branches, no alternates, no upstream; config (repo, task tag, no project, origin URL not path, full refspec, user identity present/absent, locate.sh); origin refs reachable (incl. branch pushed later) and unreachable fallback without local-only branches; branch worktree with each of 5 markers skipped.
- ConvertWalk: nested debug/x1 and a/b/c converted, symlink and root-level .tmp-* untouched with no output, sorted order.
- ConvertClassification: detached removed with admin dir; other repo; broken link (missing gitdir, unparseable .git) with cleanup; branch differs (exact cleanup text); invalid-branch-name path; detached with each of 5 markers skipped; skip does not stop run, rerun repeats lines, rerun after fix converts/removes; exit 5 from `task` names upgrade and convert rerun.
- ConvertSafety: leftover .cf-convert.* removed; mount check (space path, nested path, earlier worktree untouched, no-mount table converts); tmp clone failure and uncreatable tmp dir (leave unchanged, rerun converts; second skipped as root); failed mv restores .git file; stop at first failure, earlier stays; failed admin dir rm prints cleanup and converts; no origin exits 1 naming code repo.
- ConvertQuiet: second run, no worktrees, missing root silent; no REPO.md exits 2; usage exit 2 with prefix; task after convert reused/updated and .git/worktrees empty; local branch survives.
- MigrationFiles: required within 5 lines; template stateVersion == highest migration; state-version.sh exit 0 and at 4 lists `005-task-clones.sh required`; worktreeRoot comment; CHANGELOG entry.
- Migration: passes through exit 0/3/1 and output; opt-in table (graph, lock, graph+run, no rule, no trailing star; unparsable and absent file untouched, nothing printed); allow output before converted, second run adds 0 rules and converts nothing; checkout rule present when convert exits 3; allow.sh failure prints cleanup (with and without --with-run) and still converts.
- gh: every ConvertCase fails in cleanup if the logging gh stub was called or origin refs changed.

## Mutation checks (all in production code, each undone with `git checkout -- <file>`; worktree clean afterwards)
Each caught by the named behavior test (assertion on the behavior):
- checkout.sh `drop_origin_refs "$tmp/clone"` removed: unreachable-origin test (extra origin/eng-1).
- reset -q after swap removed: keep-work test (`git diff --name-only` empty).
- remove_admin_dir in convert removed: keep-work, task-after-convert, admin-failure tests.
- operation marker list emptied: 11 tests (marker tables, skip-run).
- differs verdict -> branch: differs, invalid-name, skip-run, exit5 tests.
- mount `exit 3` -> continue: mount tests and migration exit 3.
- tag task -> scratch: config test, task-after-convert.
- restore of .git file removed: failed-mv test.
- fetch fallback disabled: unreachable test.
- .tmp-* skip removed; symlink skip removed: walk test.
- leftover loop pattern changed: leftover test.
- no-origin die replaced: no-origin test (exit 0 != 1).
- exit 5 message without convert: exit5 test.
- detached rm skipped: detached test, skip-run.
- user identity always set: no-identity test.
- admin cleanup text changed: admin-failure test.
- detached judged before operation: marker tests.
- clone die -> return 0: tmp-clone failure, stop-at-first-failure, migration exit 1.
- mktemp die -> return 0: uncreatable tmp test.
- migration: allow cleanup echo dropped; `lock` removed from regex; run detection removed; convert moved before allow.sh: all caught.
- template stateVersion 4 and comment reverted: caught.
Not mutation-checked individually: the no-mount-table proceed case and the usage/no-REPO.md cases (they assert exit codes of single branches; the no-mount one is covered indirectly by the mount no-exit mutation).

## Failures
None. No impl-defect or spec-gap found.

## Notes
- The criterion "A test fails if the check runs after the first conversion" is pinned by the earlier-sorted `a-early` worktree staying a `.git` file.
- Not expressible: a real read-only bind mount (faked by CODE_FACTORY_MOUNTINFO, per the ticket); the admin-dir rm failure is faked with an `rm` stub on PATH rather than a read-only dir, so it runs as root too.
- Mutation script lived in /tmp/cf-mut/mut.py (outside the repo, not committed).

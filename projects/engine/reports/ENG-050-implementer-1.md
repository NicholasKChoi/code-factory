# ENG-050 implementer report 1

Status: needs_review
Branch: eng-050-stale-worktree-admin-dirs-fetch-gc, tip c10002aff0e551e0e042bfe817bdb8ae1541670e (base origin/main c0553816)
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-050-stale-worktree-admin-dirs-fetch-gc

Q57 unanswered: implemented the default (the line prints on every pass).

## Files
- scripts/checkout.sh: new `report_stale_admin_dirs`, called in `cmd_clean` right after `read_rows` (so before both early returns, after the only die paths); header `clean` paragraph, Stdout sentence, exit-0 note updated.
- scripts/discovery.sh: `due` fetch passes `--no-auto-maintenance`.
- agents/ticket.md, agents/spec-gate.md, commands/manage.md: fetch instructions carry `--no-auto-maintenance`; manage.md `clean` paragraph covers the prune line (same `cleanup:` log line, repeats every pass).
- CHANGELOG.md: Unreleased entry for both changes.
- tests/acceptance/test_checkout.py: `ACTION_LINE` accepts the new cleanup line; new `StaleAdminDirTest` (2 tests).
- tests/acceptance/test_discovery.py: `test_due_fetches_without_starting_auto_gc`.
- tests/acceptance/test_fetch_wording.py (new): scans agents/commands/pipelines/references for backticked `git ... fetch` commands.

## Tests
- Full acceptance: 276 OK. bot unit: 71 OK (18 skipped, discord.py absent). Lint (bash -n, py_compile, shellcheck -S warning): clean. No codegen/build configured.
- Invariants encoded: line printed with no root, empty root, and after a judging pass; count excludes live, locked, relative-live; counts gone, missing gitdir, empty gitdir, relative-dead; admin dirs byte-identical after clean; exit 0; `due` moves origin/main without firing the pre-auto-gc hook while a plain fetch does (hook fires with gc.auto=1, gc.autoDetach=false, fetch.unpackLimit=100000, and two stand-in files in objects/17 so the loose-object estimate passes the threshold); every backticked git fetch has the option.

## Pre-existing tests edited
- test_checkout.py `ACTION_LINE` (helper regex, no assertion changed): added an alternative for the new `cleanup:` line so `co()` accepts it.

## Doc claims
- checkout.sh header: "it also prints one `cleanup:` line when the code repo's .git/worktrees holds stale admin dirs (no gitdir file, an empty one, or a target that is gone; a dir with a `locked` file is not counted) ... clean never prunes or writes the code repo." True: `report_stale_admin_dirs` only reads. "Before any removal": it runs right after `read_rows`.
- manage.md: "prints it on every pass until the owner runs that from a normal shell": no marker state exists.
- CHANGELOG entry: same facts.

## Mutation checks (all undone, verified by cp from backup, diff clean)
- checkout.sh: call removed -> `'' != "cleanup: 1 stale..."` in both tests.
- checkout.sh: locked check dropped -> locked dir counted, assertion on `''` fails.
- checkout.sh: relative-path resolution dropped -> relative-live counted, fails (first attempt did not fail; added the relative-live row).
- discovery.sh: option removed -> "due started auto gc".
- manage.md: option removed -> subTest names `git fetch -q origin <baseBranch>`.

## Invariant check
Rules agree across agents: all three instruction fetches and the script use the same form. Plugin paths unchanged. No state format change, so no migration. read_rows, judge_checkout, clear_scratch_path untouched.

## Notes
- Unverified assumptions in the ticket cover relative gitdir and prune equivalence; no new ones. The relative-path test uses a hand-written gitdir (git 2.43 writes absolute only).
- The line prints first in clean's stdout (before removed/kept lines).
- Stand-in files in objects/17 make the fake repo's gc fail after the hook; fetch still succeeds (test repo only).
- Out-of-scope: none.

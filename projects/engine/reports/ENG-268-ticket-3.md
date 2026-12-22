# ENG-268 ticket report 3 (re-spec 1)

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-268-migration-020.md`

## Summary

This is a re-spec of "Migration 020 installs the python allow rules; upgrade runs `.py` migrations" (component migrations, Feature, M7, risk high, about 140 business LOC, depends on ENG-267). I added the two spec-gate-2 gaps and both of its notes. The code reads are at `origin/main` 51ba727. The ENG-267 end state comes from its ticket: `.tmp` plus `os.replace`, and `--print` reads no settings file. That second point is confirmed in the base `allow.sh` header.

The migration now runs in fixed steps:
- **Resolve.** It finds the code repo, selects the files, and infers the flags.
- **Plan.** It runs `--print` for every selected file. A file is pending when it is unreadable as settings or lacks a rule.
- **Writability check.** It checks every pending file before any write. A pending file is not writable when a path component above it is not a directory, when the file fails `os.access` W_OK, or when the nearest existing directory fails it. If any is not writable, nothing is written and the run exits 3 with one `normal-shell:` line per such file.
- **Write.** Files the migration cannot read as settings go to `allow` first. Because `allow` fails before writing on them, a parse or type error in either file leaves both files unchanged, with `allow`'s message and exit code. This settles gap 2 for that kind of failure, as the design's line "allow exits non-zero" asks.
- **Write failure after a passing check.** This covers an `OSError`. `allow`'s stderr is passed through, `normal-shell:` lines are printed for that file and every later pending file, and the run exits 3. Files written earlier stay written, and a rerun converges. This is the partial-write rule from gap 2.

Decisions on the notes:
- **Quoting.** The line is `normal-shell: ` + `plugin.printed("allow")` + flags + `shlex.quote(code repo)`. A criterion checks it with `shlex.split` on paths that contain spaces.
- **Missing script.** A `FileNotFoundError` from `script_cmd("allow")` or `script_cmd("code-repo")` prints one stderr line naming the script and exits 1, with nothing written.
- **Drive passes.** Context now says the "before any port is called" claim holds only where the migration call is permitted. Adding an allow rule for migration runs is out of scope.

Tests that cannot be bypassed by root:
- A `<code repo>/.claude` that is a regular file. Its criterion also asserts that stderr is empty, so the mutation that drops the non-directory check (the file then reaches `allow`, which fails) is caught.
- An `allow` write that fails, built with a stub or a `.tmp` directory.

The permission-bit cases skip under root with the reason stated, as `test_task_clones_migration.py` does with `IS_ROOT`. Under the selection rule, a file that must be created is the only file selected, so a two-file not-writable case as root cannot be built.

Criteria 6 to 12 are new or rewritten and tagged `(respec 1)`:
- root-safe not writable
- permission-bit two-file write-nothing
- write failure past the check, with a converging rerun
- shell quoting
- the rerun with every rule present
- an unreadable second file leaves both byte-identical
- missing script or unresolved repo, plus usage

## Diagrams

- The flowchart, updated with the plan call, the write order, and the exit-3 edge.
- A new state diagram of the migration's steps and exits, because the step order is the core of the change.

## Spec self-check

Skipped: the ticket is `high`, so spec-gate runs it. I redid the searches behind items 2, 11 and 17:
- **Docs and prose (items 11 and 17).** `commands/`, `agents/`, `pipelines/`, `references/`, `docs/`, `README.md`: the only sites are `upgrade.md` step 2, `upgrade.md` "Writing a migration", and `manage.md` Fallback. `docs/guide.md` is already neutral. No rule exception is involved.
- **Tests (item 2).** No existing test depends on the change.

## Lint

`ticket-lint.py --graph ... --spec /home/choin/git/code-factory origin/main`: no errors. I fixed one path error (a bare `allow.py` was not marked as new). Two warnings stand:
- **`sibling-overlap` with ENG-307.** The token it shares is only `origin/main`. ENG-307 is the drive-loop model, and the two tickets share no file, so they can run in parallel.
- **`review-only` on the `upgrade.md`/`manage.md` wording criterion.** That criterion is about prompt prose that no test can run, and the repo rule forbids tests that assert prompt wording. It also names `test_load_budget.py` and `test_allow_coverage.py`.

## Open questions

none

## Overlap

None new. ENG-310 (migration 021) depends on this ticket. ENG-297 owns the rule that new migrations must not be `.sh`.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-268-migration-020.md
risk: high
questions: 0

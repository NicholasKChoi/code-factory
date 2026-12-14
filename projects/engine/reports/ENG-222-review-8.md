# ENG-222 review 8

Branch `eng-222-link-py-urls`, tip `0ca8f2675ed60bdf9d864aab37ef63a5ffa8092d`, base `origin/main` (2828c80). Scratch `worktrees/review-eng-222-link-py-urls`.

Mode: review 6 bounced tip `6d8fec1` with REQUEST_CHANGES (not text-only), and the ticket lists no passed tip. So there is no approved tip to diff from, and delta mode does not apply. I reviewed the whole branch. The production files (`scripts/link.py`, `scripts/allow.sh`, `commands/upgrade.md`) are byte-identical to `6d8fec1`: `git diff 6d8fec1..HEAD` touches only `tests/acceptance/test_link.py`. Review 6's contract, invariant, and correctness findings on them still apply unchanged, and I re-read `link.py` in full at this tip. The new work is the test file diff (fae26e6 and 0ca8f26) and the new mutation record (`reports/ENG-222-implementer-7.md`).

## Review 6 Required fixes

1. The state leg of the REPO.md table: landed (`test_link.py:110-121`). A state file is pushed, the three legs are `pr 7`, `code README.md`, and `state notes/a.md`, and each one is first asserted to print a URL with `self.ok` while REPO.md is valid (`:113-114`). The state leg can now fail when `link.py:190` skips `repo_identity` for state.
2. The preview table: landed (`:299-325`). It is one named-row table, `test_preview_picks_the_newest_qualifying_deployment`, with rows `(name, deployments, expected_url)` and `self.subTest(name)`. The `sha=` test (`:290-297`) stays on its own. The "chosen by time" row now lists its statuses out of time order (pending 01, then success 05), so a first-in-list status fails it.
3. The per-item mutation record: mostly landed (implementer-7 Mutation checks). The items review 6 named now have rows: `:56` (M01), `:105` (M02), `:123` missing REPO.md (M06), `:219` absolute path (M30), and `:331`/`:335` (M41, M42, M48). One item and two name claims still have no row. See finding 1.

## Blocking findings

1. `tests/acceptance/test_link.py:218` - test - `mutation-items.sh` prints the item `tests/acceptance/test_link.py:218 assertion self.assertEqual(self.ok("state", "notes/a.md"), want)`, and implementer-7's record has no row for it. The test name `test_relative_and_absolute_paths_link_the_pushed_tip` makes three claims: "relative", "absolute", and "the pushed tip". The record's only row for this test (`:215 relative and absolute | M30 absolute rejected | :219`) has a failing break for the absolute claim only. That break fails at `:219`. No break is recorded that fails `:218`, so the "relative" and "pushed tip" claims have no claim row either. The state URL has no other test that pins its SHA against a branch-name implementation, because M12 and M13 are recorded against `:143`, the code test. The hashes match (`at 0ca8f2675ed60bdf9d864aab37ef63a5ffa8092d b74c3d5b2c4bcd08` in both my run and implementer-7), so I checked the rows one by one. This is the only item without a row. - Why it matters: an item with no failing break of its own is not shown to be able to fail (common.md Tests). - Direction: in `mutate-ENG-222`, run breaks that fail `:218` and add one item row and two claim rows:
   - "pushed tip": in `link.py:209`, for `kind == "state"`, pass `branch` instead of `sha` to `blob_url`. This is a working branch-name implementation. The URL becomes `.../blob/code-factory-state/notes/a.md` instead of `.../blob/<tip>/notes/a.md`, so `:218` fails.
   - "relative": in `link.py:218`, join a relative `raw` onto `os.getcwd()` instead of `root`. The test runs from the plugin root, so the path resolves outside the state dir. The call exits 3, and `:218` fails through the `ok` helper at `:55`.

   Record the item `:218`, each break, and the failing line. No test or production code needs to change.

## Acceptance criteria

1. pr URL, no network, `0`/negative/non-integer exit 2: pass (`:97-105`; `link.py:276-293`).
2. code SHA is the full `origin/<baseBranch>` SHA, not HEAD or the branch name: pass (`:138-144`; `link.py:146-154`).
3. (respec 1) code exits 3 for absent, directory, past-end, `b < a`, and line 0, accepts in-range lines with the suffix, and each boundary has a case: pass (`:154-189`; `link.py:173-178`).
4. A space and a literal `#` are encoded and resolve: pass (`:197-203`).
5. After a failed fetch, code and state use the last fetched ref, or exit 3 without one: pass (`:205-211`, `:267-273`).
6. (respec 1) state URL for relative and absolute paths, plus the line check: pass on the code (`:215-233`). The record gap for `:218` is finding 1.
7. state exits 3 for pushState false, a file not at origin, an unpushed edit, `..`, and an absolute path outside: pass (`:235-265`).
8. A missing, empty, or unknown-form `host`/`repo` makes code, state, and pr exit 3: pass (`:109-128`). The state leg is now preconditioned and can fail.
9. preview picks the newest qualifying deployment (ordering, newest status, empty URL, any environment): pass (`:290-325`).
10. preview exits 3 with empty stdout on a gh failure or when nothing qualifies: pass (`:327-343`).
11. One stdout line on exit 0, none on exit 3, and the usage errors exit 2: pass (`:53-64`, `:84-93`).
12. The allow rule is printed, and upgrade.md names `link.py` and its cost: pass (`:347-349`, `scripts/allow.sh`, `commands/upgrade.md`).
13. (respec 1) The script is executable (`os.access`), and the header states the stdout forms, exits, and caller actions: pass (`:81-82`; `link.py:12-21`).
14. No INVARIANTS.md regressions: pass.

## Invariants touched

- Merging stays gated (`scripts/**`): holds. `link.py` only reads: `gh pr view` and `gh api` GETs, plus git fetch, rev-parse, cat-file, and diff. This is unchanged since review 6.
- Rules agree across agents: holds. The upgrade.md bullet is unchanged.
- Plugin paths stay portable: holds.
- State upgrades are never skipped: no REPO.md field or state format changes, so no migration is needed.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Lint

`commands.lint` passed. It ran bash -n, py_compile, shellcheck (present, no output), `test_allow_coverage.py` (19 OK), and migration-check.

## Non-blocking notes

- `test_link.py:308-313`: the "chosen by time, not list position" row now fails a first-in-list status (M39). That is the realistic wrong implementation, since GitHub lists statuses newest first. A last-in-list implementation (`newest_first` replaced with `statuses[-1:]`) still passes every row. In row (a) the last status is the failure, and in row (b) it is the success. To fail both list positions, give the row a third status, for example pending 01, success 05, failure 03. Then the first status is pending and the last is failure, and only the newest by time is success.
- Review 6's notes still apply unchanged, because the production code did not change:
  - A fetch that hangs to `GIT_TIMEOUT` ends at exit 3 instead of falling back.
  - preview accepts `http://` URLs, but the design's `links=` field takes only `https://`.
  - In `LINES`, `$` matches before a trailing newline.

## Coverage

I read `scripts/link.py` and `tests/acceptance/test_link.py` in full at the tip, and the `6d8fec1..HEAD` diff. I checked the ticket's Rework 1 boxes and implementer-7's mutation record against `mutation-items.sh` over `origin/main..HEAD`. I applied the LESSONS entry for `tests/acceptance/**` (git-version behavior); the new test lines use only push, rev-parse, and update-ref, which are stable. Review checklist: Every diff (no REPO.md field change) and Scripts (no production change since review 6). There was no UI inspection: no UI changed, and `commands.preview` is empty. I ran no acceptance tests and no mutations.

## Required fixes

- [ ] tests/acceptance/test_link.py:218 - Add mutation-record rows for item `:218` and for the "relative" and "pushed tip" claims of `test_relative_and_absolute_paths_link_the_pushed_tip`. For "pushed tip", pass `branch` instead of `sha` to `blob_url` for state at `link.py:209`; the URL then has `/blob/code-factory-state/` and fails `:218`. For "relative", resolve a relative `raw` against `os.getcwd()` instead of `root` at `link.py:218`; that exits 3 and fails `:218` through `:55`. Each row gives the item `file:line`, the break, and the failing line.

## Verdict

verdict: REQUEST_CHANGES
tip: 0ca8f2675ed60bdf9d864aab37ef63a5ffa8092d
text-only: no

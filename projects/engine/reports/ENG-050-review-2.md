# ENG-050 review 2 (delta)

Verdict: **APPROVE**
Branch: eng-050-stale-worktree-admin-dirs-fetch-gc @ 60427709245ddb1e98ceca9ec319137cd0a19779. Delta reviewed: c10002aff0e551e0e042bfe817bdb8ae1541670e..HEAD (one commit, 6042770), against the ticket's Rework 1 Required fixes.

## Blocking findings

None.

## Rework 1 Required fixes

1. checkout.sh Stdout sentence: **landed verbatim**. scripts/checkout.sh:57-60 match review-1 finding 1's replacement text line for line. The facts carry over: remove prints `removed`/`absent`; clean prints `removed <path>` or `kept <path> (<reason>)`; the same six reasons; at most one `cleanup: <text>` line, which is not a kept reason; the sentence runs on into convert's list. No line is over 100 columns. ScratchDocsTest's backticked tokens are all still there. The single `printf` in `report_stale_admin_dirs` is unchanged, so "at most one" still holds.
2. Fetch-wording scanner: **landed**. `INLINE_FETCH` matches `git` anywhere in a span before `fetch`, so `cd x && git fetch` is caught. `FENCED_FETCH` matches lines between ``` fences, with an optional `$ ` prompt. Each hit is cut to start at the first `git` before the `startswith("git fetch")` check, and `--no-auto-maintenance` is still asserted on every hit. `assertGreaterEqual(len(found), 3)` is kept. The tests can fail:
   - Removing the fenced branch makes `test_scan_finds_fenced_and_prefixed_commands` return one hit instead of two.
   - The implementer's mutation (`git fetch origin` added to the fenced block at agents/babysitter.md:44) failed the main test.
   - `checkout.sh fetch b` is excluded because the span has no `git`.
3. Discovery test order: **landed**. `due` now runs first with the gc trigger already armed: two stand-in objects in `objects/17`, `gc.auto=1`, and a high unpackLimit. The test asserts the hook did not run. Then a plain fetch must run the hook, which proves the gc condition held, since nothing between the two calls lowers it. With the option dropped from discovery.sh, `due` fires the hook and the `assertFalse` fails (implementer's mutation check, consistent with the code).

Nothing else changed in the delta (3 files). The other test files on the branch are untouched since review 1, which checked them.

## Spec gaps

None.

## Acceptance criteria

- 5 (every backticked git fetch carries the option, with a scanning test): **pass** now, by fix 2. A grep of agents/commands/pipelines/references for lines with both `git` and `fetch` and no `--no-auto-maintenance` finds only references/common.md:82. There `fetch` comes before `git` and they sit in separate spans, so it is correctly not a hit.
- 6 (manage.md and the checkout.sh header document the prune line): **pass** now, by fix 1.
- 1-4 and 7-9: passed in review 1. The delta does not touch them. Criterion 4's test is now stronger (fix 3).

## Invariants touched

The delta touches only a header comment and two test files. Every invariant from review 1 still holds.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this step was skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff has no UI.

## Lint

`commands.lint` via run.sh: rc=0, no output (bash -n, py_compile, shellcheck -S warning all clean).

## Non-blocking notes

1. tests/acceptance/test_fetch_wording.py:9: `INLINE_FETCH` begins at any backtick, so on a prose line it could match the text between two spans, as in "`a` git fetch ... `b`". That would make the test fail loudly, never pass silently. No current line triggers it.
2. test_fetch_wording.py:14,33,35,47 run 102-111 columns. Other acceptance tests already have 61 lines over 100, and no linter enforces a width.

## Coverage

Reviewed the delta diff in full: scripts/checkout.sh header, tests/acceptance/test_fetch_wording.py (whole file), tests/acceptance/test_discovery.py (`test_due_fetches_without_starting_auto_gc` and `advance_origin`). Not run (per role): `commands.acceptance`. REPO.md checklist sections Every diff and Scripts were applied to the delta. There are no REPO.md field changes, no new destructive steps, and the CHANGELOG entry from review 1 still covers the work.

# ENG-192 review 8

- Ticket: ENG-192 (Bug, standard). Branch `eng-192-tie-mutation-record-to-test-file-state`, tip `09637ec6e18db7b120c15a9f7e447db77173c4ff`, base `origin/main` (87de979). Full review (first review of the branch).
- Scratch: `worktrees/review-eng-192-tie-mutation-record-to-test-file-state`.

## Blocking findings

- scripts/mutation-items.sh:207-214 - correctness - `state_hash` opens every changed or untracked path that `language()` does not map to `None`, and that includes the `"skip"` kind: any path under a `tests/`, `test/`, or `__tests__/` dir. A submodule (gitlink) under such a dir is a directory, so `open()` raises `IsADirectoryError`, which is caught as `OSError` and makes the script exit 1 with `cannot read tests/fixture` and nothing on stdout. At the base, the same diff exits 0 and prints `skipped tests/fixture: unrecognized test file kind`. I reproduced this in a temp repo: base commit, then `git submodule add <repo> tests/fixture` and commit, then `mutation-items.sh . <base>`. The branch script exits 1; the base script exits 0. - why it matters: an implementer or review run on any repo whose diff adds or bumps a submodule (or a directory symlink) under a test dir now fails outright. Both gates depend on the script, so the task stalls. The header's Exits line also does not list this exit-1 cause, though the ticket says to keep the exit codes. - direction: do not open a path that is a directory. Hash it by a stable marker of its state, for example the path plus the submodule's checked-out commit (`git -C <path> rev-parse HEAD`), or the path plus a `directory` marker when it is not a repo. Keep exit 1 only for a regular file that cannot be read, and add that cause to the header's `Exits:` line. Add a case to `tests/acceptance/test_mutation_items.py`: a diff that adds a submodule under `tests/` exits 0 and prints an `at` line. It fails on the current `state_hash` (exit 1). Before the fix that run exits 1; after it, it exits 0.

## Acceptance criteria

1. `at <sha> <hash>` first line, also with no items; item lines unchanged: pass. `test_at_line_comes_first_with_head_and_also_without_items` (:199 regex on line 0, :200 one line with no items, :202 items after it), and the existing item tests pass through `items()`, which drops line 0.
2. (respec 2) Hash equal before and after committing for an unstaged edit, a staged edit, and an untracked file; a deleted file is included and changes the hash: pass. `test_hash_is_the_same_once_the_test_file_state_is_committed` has 3 subTest rows. Its untracked row fails under a hash over diff text plus untracked content, since the content moves into the diff on commit. `test_deleted_test_file_is_part_of_the_hash` covers a staged and a loose deletion. The code hashes the sorted path and the sha256 of the worktree content, or `deleted`.
3. (respec 1) Hash differs after an edit, an amend, and an added untracked file; equal on a re-run and for a non-test change: pass. `test_hash_follows_the_test_file_state_only` covers these at :239, :241, :244, :246, and :248. The hash after the amend equals `edited`, which is asserted different from `start`, so a HEAD-only hash fails at :244. A hash over item lines only fails the deletion test (:231).
4. (respec 1) `verdict.py` row rule: pass. `MutationChecksTest` covers the empty, `none`, `None`, `gap`, `GAP`, `none.`, and `gap.` cells (exit 3 naming the row); the `n/a`, file:line, `gap: reason`, and `none of them` cells (exit 0); a section with no table; a row outside the section, before and after it; the other words; the docs agent; and the header and separator rows. The code (`parse_mutation_rows`, `rule_implementer`) applies only to `agent == "implementer"` with `needs_review`.
5. (respec 1) Prose in implementer.md and review.md: pass. implementer.md:147-157 states the `## Mutation checks` heading, the `at` quote, the re-run at the final tip, the rebuild on a differing hash, the failing-line cell last, and the never empty/`none`/`gap` rule with "never handed off as a stated gap".
   - Scenario A: a report quoting hash A while the tip yields hash B. review.md:104-108 says "A difference is one blocking `test` finding, "stale record", and the rows are not checked line by line", so it yields one finding and no per-row findings.
   - Scenario B: a ticket with an earlier acceptance-test report. "skip the hash comparison, raise no "stale record" finding, and keep the row-by-row check" applies.
6. guide.md describes the `at` line, and no statement says the script prints only item lines: pass. The GATES row is updated. A grep of agents/, commands/, pipelines/, references/, and docs/ finds no stale statement; implementer.md:72 "lists every test, row, and assertion" does not claim exclusivity.
7. Existing tests keep their item-line assertions: pass. The `items()` helper drops line 0, and every item expectation is unchanged. `test_unrecognized_test_file_is_named_on_stderr` changes `stdout == ""` to one line, which the ticket's Existing-tests rule allows.
8. No INVARIANTS.md regressions: pass (below).

## Invariants touched

- Rules agree across agents: holds. The implementer, review, guide, and verdict.py headers agree. No other agent (acceptance-test, tech-lead, manage.md) reads the mutation record or the `mutation-items.sh` output.
- Merging stays gated: holds. No gh pr calls are added.
- Plugin paths stay portable: holds. The new prose names `mutation-items.sh` beside the existing `${CLAUDE_PLUGIN_ROOT}` call and adds no absolute path.
- State upgrades: not touched. No REPO.md field or state format changes.

## Bug regression record

The implementer's report 7 ran the new tests at base 87de979. The bug-naming tests fail on their own assertions: `stamp` gets `(6, 'a.test.ts:1') != (3, 'at')`, and the verdict row test gets `0 != 3`. Accepted.

## Mutation record

- Hash check: `mutation-items.sh` (branch version) over the full range `origin/main` in the task checkout prints `at 09637ec6e18db7b120c15a9f7e447db77173c4ff a8919cc2f42ce695`. That matches the hash quoted in implementer report 7. No acceptance-test report exists, so I checked row by row.
- Every printed item has a row whose failing line is the item's own: test_mutation_items.py :113, :194, :197, :199, :200, :202, :204, :215, :222, :224, :231, :233, :235, :239, :241, :244, :246, and :248, and test_verdict.py :297, :299, :302, :304, :307, :312, :315, :320, :322, and :326. The subTest rows cite the assertion in their body, the `self.bad`/`self.ok` call. The rejected-alternative breaks are recorded for the stated choices: a HEAD-only hash, the first cell instead of the last, a whole-report scan, and the docs agent and other words.
- `verdict.py implementer` on report 7 exits 0.

## Linter

`commands.lint` (bash -n, py_compile, shellcheck -S warning): exit 0, no issues.

## Review bot

REPO.md has no `reviewBot` block; skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff changes no UI.

## Non-blocking notes

- scripts/mutation-items.sh:201-203: three blank lines before `def state_hash`. Siblings use two (for example, :188-189).
- agents/review.md:111: the inserted sentence leaves one line well past the file's ~105-column wrap.
- tests/acceptance/test_mutation_items.py:194: `len(done.stdout.splitlines()) == 1` does not check that the line is the `at` line. :199 covers that elsewhere, so this is not a gap.
- implementer report 7 says its item list came from the pre-existing script on main, while the quoted `at` line is from the branch script at the tip. The items match the branch script's output, so the record holds.

## Coverage

- Reviewed: agents/implementer.md, agents/review.md, docs/guide.md, scripts/mutation-items.sh (all of it), scripts/verdict.py (the parse and rule paths), tests/acceptance/test_mutation_items.py, and tests/acceptance/test_verdict.py.
- Sibling comparison: verdict.py `parse_fixes` and `parse_gaps` for section parsing style, and the mutation-items.sh `git()` helper and its existing skip paths.
- REPO.md Review checklist: I applied Every diff, Engine prompts, and Scripts. Destructive steps: none added.
- I ran no acceptance tests (per role). The only extra run was the submodule reproduction script in my own scratch.

## Required fixes

- [ ] scripts/mutation-items.sh:207-214 - In `state_hash`, do not `open()` a path that is a directory (a submodule gitlink or a directory symlink under a test dir). Hash it by its state instead, for example the path plus `git -C <path> rev-parse HEAD`, or the path plus a `directory` marker. Keep exit 1 only for an unreadable regular file and list that cause in the header's `Exits:` line. Add a test_mutation_items.py case: a diff that adds a submodule under `tests/` exits 0 with an `at` first line. It fails today with exit 1 and `cannot read tests/<path>`.

## Verdict

verdict: REQUEST_CHANGES
tip: 09637ec6e18db7b120c15a9f7e447db77173c4ff
text-only: no

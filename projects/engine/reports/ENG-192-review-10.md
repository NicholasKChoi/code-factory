# ENG-192 review 10

- Ticket: ENG-192 (Bug, standard). Branch `eng-192-tie-mutation-record-to-test-file-state`, tip `b4df278794694a963f6e924c1cfe029d3f164f3e`, base `origin/main` (87de979).
- Full review, since the bounced gate runs in full. My previous review (report 8) was at tip `09637ec6`. The only new commit is `b4df278`, which is the Rework 1 fix. I re-read the whole branch diff and gave the delta (`09637ec6..b4df278`) a line-by-line read.
- Scratch: `worktrees/review-eng-192-tie-mutation-record-to-test-file-state`.

## Blocking findings

None.

## Rework 1 Required fix

- scripts/mutation-items.sh:207-214, `state_hash` opened directory paths: fixed.
  - `state_hash` (:218-234) now checks `os.path.isdir(full)` before `open()` and hashes a directory by `directory_state` (:206-215):
    - `symlink <target>` for a directory symlink;
    - `repo <HEAD>` when the dir is its own git top level;
    - `directory` otherwise (an uninitialized submodule dir). In that case the top-level check correctly avoids reporting the outer repo's HEAD.
  - Paths are stripped of their trailing `/`, so the untracked nested repo (`tests/sub/` from `ls-files --others`) and the committed gitlink (`tests/sub` from `diff --name-only`) hash the same.
  - The header `Exits:` line (:26-28) now lists "a changed regular test file cannot be read" as an exit-1 cause, and the hash description (:11-12) names the directory case. Both match the code.
  - A dangling symlink is not a directory and raises `FileNotFoundError`, so it is hashed as `deleted` and does not exit 1. No new exit-1 path remains for a non-regular file.
- New test `test_submodule_under_a_test_dir_is_hashed_by_its_head` (test_mutation_items.py:250-261):
  - exits 0 with an `at` line through `stamp` (whose `output` asserts returncode 0, and :113 asserts the `at` shape);
  - checks equality across the commit of the gitlink (:259);
  - checks that the hash changes when the submodule's HEAD moves (:261).
  - Each assertion can fail: removing the `isdir` branch fails at :256 (exit 1), dropping `rstrip("/")` fails at :259, and a marker-only hash fails at :261.

## Acceptance criteria

1. `at <sha> <hash>` first line, also with no items, and item lines unchanged: pass. Covered by `test_at_line_comes_first_with_head_and_also_without_items` (:199, :200, :202) and by `items()` dropping line 0. Unchanged since report 8.
2. (respec 2) The hash is equal before and after committing, and a deletion is included: pass. Covered by `test_hash_is_the_same_once_the_test_file_state_is_committed` (3 subTest rows, :222) and `test_deleted_test_file_is_part_of_the_hash` (:231, :233). The new test extends equality-across-commit to a gitlink (:259).
3. (respec 1) The hash differs on an edit, an amend, and an untracked add, and is equal on a re-run and for a non-test change: pass. Covered at :239, :241, :244, :246, :248. Unchanged.
4. (respec 1) `verdict.py` row rule: pass. `MutationChecksTest` (test_verdict.py:297-327) covers every listed cell, section, word, and agent case. `rule_implementer` applies only to `agent == "implementer"` with `needs_review`. Unchanged.
5. (respec 1) Prose in implementer.md and review.md: pass.
   - implementer.md:147-157 states the heading, the `at` quote, the re-run at the final tip, the rebuild on a differing hash, that the failing-line cell comes last, and that it is never empty, `none`, or `gap`.
   - review.md:104-111, scenario A (hash A quoted, hash B at the tip): the text yields one "stale record" `test` finding and no per-row findings.
   - Scenario B (an earlier acceptance-test report exists): the text skips the comparison, raises no "stale record", and keeps the row-by-row check.
6. guide.md describes the `at` line, and no statement says the script prints only item lines: pass. The GATES row is updated, and no stale statement is left in agents/ or docs/.
7. Existing tests keep their item-line assertions: pass. The one no-item change, at test_mutation_items.py:194, is allowed by the ticket's Existing-tests rule.
8. No INVARIANTS.md regressions: pass (below).

## Invariants touched

- Rules agree across agents: holds. The delta changes no prose. The implementer, review, guide, and verdict.py statements agree, and no other agent reads the mutation record or the script output.
- Merging stays gated: holds. No gh pr calls are added in scripts/ or agents/.
- Plugin paths stay portable: holds. No absolute paths are added.
- State upgrades: not touched.

## Bug regression record

- Report 7 recorded the original bug's tests failing at base 87de979 on their own assertions, and review 8 accepted it.
- For the rework, report 9 restores the reviewed tip's behavior (`if os.path.isdir(full):` -> `if False:`). Under it, the new test fails at :256 with `cannot read tests/sub`, which is the bug review 8 named. Accepted.

## Mutation record

- Hash check: the branch `mutation-items.sh` over the full range (`origin/main`) at the tip prints `at b4df278794694a963f6e924c1cfe029d3f164f3e b8fef418eebe87c2`. This equals the hash quoted in implementer report 9 (the newest). No acceptance-test report exists, so I checked the rows one by one.
- The script prints the 28 items listed in review 8 at unchanged lines, plus three new ones: :250 (test), :259, and :261 (assertions). Report 9 has a row for each new item, and each row's failing line is the item's own (:256 inside the test for :250; :259; :261). The rejected alternative (a marker-only hash rather than HEAD) is recorded for the "hashed by its head" claim.
- Report 7's rows stand. The delta changed `state_hash` only by adding a directory branch, which no regular-file path reaches, and by deduplicating paths with `rstrip("/")`. Neither changes the lines report 7's breaks targeted, nor how those breaks fail.
- `verdict.py implementer` on report 9 exits 0.

## Linter

`commands.lint` (bash -n, py_compile, shellcheck -S warning; shellcheck present): exit 0, no output.

## Review bot

REPO.md has no `reviewBot` block, so this step was skipped.

## UI inspection

Not run. `commands.preview` is empty and the diff changes no UI.

## Non-blocking notes

- scripts/mutation-items.sh:220: `language(p)` runs before `rstrip("/")`. Take a nested repo whose path is a top-level test dir name, such as `test`:
  - untracked, it is listed as `test/`, and `language` returns `skip`, so the path is hashed;
  - committed as a gitlink, it is `test`, and `language` returns `None`, so it is not hashed.
  
  The loose and committed hashes then differ for that one layout. The impact is low, since both gates run the script at the committed tip. Calling `language(p.rstrip("/"))` would make the two agree.
- scripts/mutation-items.sh:206-215: no test reaches the directory-symlink or uninitialized-submodule branches of `directory_state`. No item claims them, and the code matches the header sentence. This is a coverage gap, not a test that cannot fail.
- scripts/mutation-items.sh:203-205: the three blank lines before the first `def` are still there (noted in review 8). Siblings use two.
- scripts/mutation-items.sh:197-202: an untracked nested repo still produces `skipped tests/sub/: unreadable` on stderr (the implementer also reported this). It is harmless and the exit stays 0.

## Coverage

- Reviewed:
  - the full branch diff: agents/implementer.md, agents/review.md, docs/guide.md, scripts/verdict.py, tests/acceptance/test_verdict.py;
  - all of scripts/mutation-items.sh and tests/acceptance/test_mutation_items.py, including the `output`/`stamp` helpers;
  - tests/acceptance/fixture.py `git`/`commit`.
- Sibling comparison: `directory_state` calls `subprocess.run` directly, not the `git()` helper (:76-81). That is needed because the helper pins `-C top` and exits on failure, while this probe must tolerate failure.
- REPO.md Review checklist:
  - applied Every diff, Engine prompts, and Scripts;
  - the delta adds no destructive step;
  - the new git call runs in the nested dir, and its failure falls back to the `directory` marker.
- I ran no acceptance tests, per my role. The only runs were the lint, `mutation-items.sh`, and `verdict.py`.

## Verdict

verdict: APPROVE
tip: b4df278794694a963f6e924c1cfe029d3f164f3e

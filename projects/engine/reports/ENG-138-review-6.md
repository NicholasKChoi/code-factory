# ENG-138 review 6

Verdict: APPROVE

Branch `eng-138-mutation-record-untracked-fails-closed`, tip 2c1d0677d4ccac19077085d853a58cca98eb56e3, diffed against origin/main 3af2768 (not stacked). Full review: this gate bounced Rework 1 (review-4), so the whole branch was reviewed again, not only the delta 8cd2248..2c1d067.

## Blocking findings

None.

## Rework 1 Required fixes (review-4)

1. Empty `<dir>`: landed. `scripts/tree-record.sh:15` is `[[ $# -eq 1 && -n $1 ]] || { ...; exit 2; }`, and the header (line 12) says "2 usage, including an empty <dir>." I probed it from inside a repo: `tree-record.sh ""` now prints the usage line and exits 2 with no hash line. The new test `test_empty_dir_is_a_usage_error_not_the_cwd` (`:84`) calls `self.s.run(SCRIPT, "")` directly. Its cwd is `self.s.code`, a work tree, so the unfixed script would exit 0 there. implementer-5 breaks 1 (revert to `[[ $# -eq 1 ]]`, 0 != 2) and 2 (usage branch prints `hash x`) each fail one of its two assertions on that assertion's own check.
2. "No hash line" assertions: landed. implementer-5 break 3 (`|| rc=1` with `exit "${rc:-0}"`) fails `:71` (both rows) and `:78` at the `assertNotIn`, while the returncode assertions pass.
3. Ignored-file split: landed. There are two subTests at `:46-55`. Break 4 (ignored paths without content) fails only "appears". Break 5 (drop `--exclude-standard`) fails "content changes" on its own assertEqual. Row (b) depends on row (a) having created `ignored.txt`, but a subTest failure does not stop the next row, so (b) still runs.
4. common.md text: landed verbatim at `references/common.md:213` and `:231-232`. Every fact listed in review-4 survives.
5. chmod 755: landed (`new file mode 100755`).

The delta 8cd2248..2c1d067 touches only these sites.

## Spec gaps

None.

## Acceptance criteria

1. **Pass.** A test fails at the base (tracked-diff-only hash): `test_editing_an_untracked_file_changes_the_hash` (`:26`). implementer-3 break 1 reproduces the base hash and fails it. The script does not exist at the base, so a break that reproduces the base is the right form of the Bug record. The test is unchanged since that break was recorded.
2. **Pass.**
   - New untracked file and untracked edit: `:26`.
   - Two tracked edits: `:34` (implementer-3 break 3).
   - Ignored file, appears and content changes: `:46`, with breaks 4 and 5 of implementer-5.
3. **Pass.**
   - Plain and missing directories exit 1 with no hash line (`:65`). Break 10 of implementer-3 fails the returncode; break 3 of implementer-5 fails the hash-line assertion.
   - A failed `git diff` (in an empty repo, `git status` succeeds and `diff HEAD` fails) is not hashed as empty input (`:74`). Break 4 of implementer-3 (no `pipefail`, the unguarded pipe) fails it.
   - An empty argument is now a usage error (`:84`).
4. **Pass.** `test_unchanged_tree_prints_identical_output` (`:60`), implementer-3 break 8.
5. **Pass on reading.** `references/common.md:209-213` and `:231-232`, `agents/implementer.md:152`, and `agents/acceptance-test.md:97` all describe the `tree-record.sh` output (status listing plus content hash). None calls it a tracked-diff-only hash. A grep of agents/, commands/, pipelines/, references/, docs/, README.md, and scripts/ finds no remaining `hash-object`, `tracked-diff`, or inline `--untracked-files=all` record. Correctly, no wording test was written (CLAUDE.md).
6. **Pass.** The rule `Bash(bash $scripts/tree-record.sh *)` is at `scripts/allow.sh:59`, and `tree-record` is in the header list at `:8`. `common.md:210` uses the `bash ${CLAUDE_PLUGIN_ROOT}/scripts/tree-record.sh <task checkout>` form. implementer-5 reports `test_allow_coverage` with 19 tests OK. I did not re-run it, per this gate's rules.
7. **Pass.** No INVARIANTS.md regressions; see below.

## Invariants touched

- **Rules agree across agents:** holds. Step 1 now names the role's own blocked verdict (`blocked` for the implementer, BLOCKER for acceptance-test), which matches step 3 (`common.md:224`) and `agents/acceptance-test.md`. Step 5 defers to step 1. The two agent Mutation-checks bullets agree with each other and with common.md.
- **Merging stays gated:** holds. The script only reads: status, diff, ls-files, and `hash-object` without `-w`. There is no gh call.
- **Plugin paths stay portable:** holds. common.md uses `${CLAUDE_PLUGIN_ROOT}/scripts/tree-record.sh`, and the agent files name the script without any path.
- **State upgrades are never skipped:** not touched. No REPO.md field or state format changed.

The spec-checklist items have the same outcomes as the invariants above. Names match CONTEXT.md Key surfaces (none affected), no open question was answered, and nothing in the diff falls in the ticket's or project's Out of scope.

## Mutation record (implementer's tests)

On a later review with no acceptance-test report, every test in the diff is the implementer's. The record is implementer-3 plus implementer-5. Every item has a failing break on its own check:

| Test | Breaks |
|------|--------|
| editing untracked | impl-3 1, 2 |
| two tracked edits | impl-3 3 |
| renaming | impl-3 1 |
| ignored, appears / content changes | impl-5 4 / 5 |
| status listing | impl-3 9 |
| unchanged output | impl-3 8 |
| failures rows, rc / no-hash | impl-3 10 / impl-5 3 |
| failed diff, rc / no-hash | impl-3 4, 5 / impl-5 3 |
| usage_error | impl-3 7 |
| empty dir, rc / no-hash | impl-5 1 / 2 |

Implementer-3 break 7 removes the usage check entirely. Line 15 changed after that break was recorded, but removing the line yields the same mutant program at either tip, apart from a header comment, so the break still matches. The `hash_of` guard assertions are preconditions (common.md Tests), as noted in review-4.

Bug record: break 1 of implementer-3 reproduces the base behavior and fails the named regression test on its single assertion.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this step was skipped.

## Lint

`commands.lint` via run.sh in the review scratch exited 0. shellcheck ran: no skip line was printed.

## Non-blocking notes

- Line wrapping:
  - `references/common.md:213`: the verbatim replacement text was not re-wrapped, so the line runs to about 200 characters. The surrounding lines wrap at about 100.
  - `agents/implementer.md:152` and `agents/acceptance-test.md:97` run to about 115.
  - The content is right; this is cosmetic.
- Carried from review-4, unchanged:
  - `ls-files --others` is scoped to `<dir>` while status and diff cover the whole repo, so a subdirectory `<dir>` misses untracked contents outside it. A probe also showed that a `<dir>` with no repo of its own resolves to an enclosing repo, as git discovery does. Callers pass a checkout root.
  - A dangling untracked symlink or a nested untracked repo fails closed, so that checkout's mutation check is always blocked.
  - `test_unchanged_tree_prints_identical_output` does not assert success, so an always-failing script passes it. Using `hash_of()` for one of the two calls would add that precondition.
  - `test_failed_diff_is_not_hashed_as_empty_input` could be a third row of the failures table. With only two blocks it is below the threshold.
- Probes of the fixed script, all correct:
  - no args, two args, and `""` exit 2;
  - names with a space and a newline are hashed;
  - a staged new file followed by a worktree edit changes the hash;
  - a deleted tracked file changes the hash.
- CHANGELOG entry: re-read against the whole branch diff. It is accurate; exit 2 is a usage error and needs no mention there.

## Coverage

- Reviewed every changed file: `scripts/tree-record.sh`, `tests/acceptance/test_tree_record.py`, `references/common.md`, `agents/implementer.md`, `agents/acceptance-test.md`, `scripts/allow.sh`, and `CHANGELOG.md`.
- Compared against the exemplars `scripts/discovery.sh` (header, `set -euo pipefail`), `tests/acceptance/test_lock.py`, and `fixture.py` (where `run`'s cwd is `self.code` and `root` is a mkdtemp).
- Applied the REPO.md Review checklist sections Every diff, Engine prompts, and Scripts:
  - Every git call runs via `-C "$dir"`, apart from stdin-only `hash-object`.
  - The script has no destructive step.
  - Exit codes match the header.
- Applied the LESSONS entries for scripts/**, CHANGELOG.md, and tests/acceptance/**. The tests rest on no version-dependent git behavior; the empty-repo `diff HEAD` failure is stable.
- No UI, so no browser inspection. No LSP was available. I ran no acceptance tests and no mutations. The probe script lived in the review scratch and was deleted.

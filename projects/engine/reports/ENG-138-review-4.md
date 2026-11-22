# ENG-138 review 4

Verdict: REQUEST CHANGES

Branch `eng-138-mutation-record-untracked-fails-closed`, tip 8cd2248e7c67f00f5925bad47521613a104a7ab3, diffed against origin/main 3af2768. This was a full first review, not delta mode. ENG-129 is already on origin/main, so the branch is not stacked.

## Blocking findings

1. `scripts/tree-record.sh:15` - correctness - The script accepts an empty `<dir>` argument and then records the current directory. `git -C ""` leaves the cwd unchanged, so `tree-record.sh ""` run inside any repo exits 0 and prints `hash <sha>` for that repo. A review probe showed this: from inside a repo, `bash scripts/tree-record.sh ""` printed `hash 6d9b3f2...` and `exit 0`. The header (line 11) says exit 1 is for "<dir> is missing", and the code contradicts that. Agents' shell state does not carry over between Bash calls, so a `"$T"` set in one call is empty in the next. Before and after records would then both cover the agent's cwd, compare equal, and the check would pass falsely. That is the wrong-directory fail-open this ticket exists to close.
   - Direction: change line 15 to `[[ $# -eq 1 && -n $1 ]] || { echo "usage: tree-record.sh <dir>" >&2; exit 2; }`.
   - Test: add a case that calls `self.s.run(SCRIPT, "")` directly. Do not use `self.record("")`, because `record` maps `""` to `self.s.code`. Assert `returncode == 2` and `"hash "` not in stdout.
   - Precondition: `s.run`'s cwd is `self.s.code`, a git work tree. Before the fix the call exits 0 with a hash line; after it, exit 2 with no hash line.
   - Record a break that reverts line 15 to `[[ $# -eq 1 ]]`.
2. `tests/acceptance/test_tree_record.py:71` (both subTest rows) and `:78` - test - The `assertNotIn("hash ", done.stdout)` assertions have no break in the implementer's record that failed them on their own check. Breaks 4, 5, and 10 all make the script exit 0 with a hash line, so each fails first at the returncode assertion (`:70`, `:77`). Criterion 3's "prints no hash line" claim is therefore unchecked by any recorded break.
   - Direction: run and record a break that prints the hash and still exits 1. In `scripts/tree-record.sh:18-19` (and the untracked and combined-hash `|| exit 1` sites), replace `|| exit 1` with `|| rc=1`, and end the script with `exit "${rc:-0}"`.
   - Each failure row (plain dir, missing dir, empty repo) should then pass `:70` and `:77` and fail at `:71` and `:78`. Record which assertion failed.
3. `tests/acceptance/test_tree_record.py:53` - test - The second assertion of `test_ignored_file_does_not_change_the_hash` (an ignored file's content edit leaves the hash unchanged) has no break that fails it on its own check. Break 6 ("ignored files included") changes the hash as soon as the ignored file appears, so it fails at `:52`, and `:53` is never reached.
   - Direction: split the test into two independent subTest rows:
     - (a) "ignored file appears": record, create `ignored.txt`, record, assert equal.
     - (b) "ignored file content changes": create `ignored.txt` before the first record, record, rewrite its content, record, assert equal.
   - Break for (a): include ignored paths only, e.g. `git ls-files -z --others --ignored --exclude-standard` appended by path without content. This fails (a) and passes (b).
   - Break for (b): drop `--exclude-standard` at `scripts/tree-record.sh:20`, so ignored files are hashed by content. This fails (b) on its own row, because the path is present both times and the content hash changes.
4. `references/common.md:213` and `references/common.md:232` - invariant (Rules agree across agents) - (text) The steps say a failed call "is `blocked`". acceptance-test also runs these steps, but its blocked verdict is BLOCKER (`agents/acceptance-test.md:31`, `:70`), and step 3 of the same list (`references/common.md:224`) already words this as "the role's own blocked verdict". Facts to keep: a non-zero exit stops the check as the role's blocked verdict (`blocked` for the implementer), and it is never recorded as a match.
   - Line 213: replace "A non-zero exit is `blocked`, never a recorded match." with "A non-zero exit is reported in the role's own blocked verdict (`blocked` for the implementer, BLOCKER for acceptance-test), never recorded as a match."
   - Line 232: replace "hash) is identical to step 1; a failed call is `blocked`." with "hash) is identical to step 1; a failed call is reported as in step 1."

## Spec gaps

None.

## Acceptance criteria

1. **Pass.** A test fails at the base (tracked-diff-only) behavior: `test_editing_an_untracked_file_changes_the_hash` (`:32`). Break 1 in the implementer's record reproduces the base hash and fails it on its single assertion. The script does not exist at the base, so a break that reproduces the base is the right form of the Bug record.
2. **Pass for the behavior.** The clean/new-untracked case is covered at `:32`, and the two tracked edits at `:38`. The ignored-file case passes, but its content-change assertion is unbroken (finding 3).
3. **Pass for the behavior.** The plain-dir and missing-dir rows exit 1, and the empty-repo case makes `git diff HEAD` fail while `git status` succeeds; break 4 (no `pipefail`) fails that case. The "no hash line" assertions lack a break (finding 2), and an empty argument fails open (finding 1).
4. **Pass.** `test_unchanged_tree_prints_identical_output`, with break 8.
5. **Pass on reading.** `references/common.md` steps 1 and 5 describe the record as a status listing plus one hash over the tracked diff and untracked contents. `agents/implementer.md:152` and `agents/acceptance-test.md:97` describe it as "`tree-record.sh` output (status listing and content hash)". None of the three calls it a tracked-diff-only hash, and a grep of agents/, commands/, pipelines/, references/, docs/, and README.md finds no remaining `tracked-diff` or inline `hash-object` record. Correctly, this is not a test (CLAUDE.md).
6. **Pass.** `allow.sh:59` has the `Bash(bash $scripts/tree-record.sh *)` rule, and `tree-record` is in the header list. `common.md:210` calls `bash ${CLAUDE_PLUGIN_ROOT}/scripts/tree-record.sh <task checkout>`, the form `test_allow_coverage` collects. The implementer reported 28 passing (allow_coverage + tree_record). Per the gate's rules, I did not re-run acceptance tests.
7. **Fail.** "No INVARIANTS.md regressions" fails on "Rules agree across agents" (finding 4).

## Invariants touched

- **Rules agree across agents:** violated (finding 4). Otherwise the three files describe the same record.
- **Merging stays gated:** holds. The script is read-only (status, diff, ls-files, and `hash-object` without `-w`; no index writes), and there is no gh call.
- **Plugin paths stay portable:** holds. `common.md` uses `${CLAUDE_PLUGIN_ROOT}/scripts/tree-record.sh`, and the agent files name the script without any path.
- **State upgrades are never skipped:** not touched. No REPO.md field or state format changed.

The spec-checklist items for engine invariants and plugin paths have the same outcomes as above. Names match CONTEXT.md, no open question was answered with an invented constant, and nothing in the diff is out of scope.

## Bot reconciliation

REPO.md has no `reviewBot` block, so the bot step was skipped.

## Lint

`commands.lint` (run via run.sh in the review scratch) exited 0. `bash -n`, `py_compile`, and `shellcheck -S warning` were all clean; shellcheck was present, since no skip line was printed.

## Non-blocking notes

- `scripts/tree-record.sh:20`: `ls-files --others` is scoped to `<dir>` while `git status` and `git diff HEAD` cover the whole repo. When `<dir>` is a subdirectory of the work tree, the content of an untracked file outside it does not change the hash. The probe showed this: `outside.txt` was listed by status, and editing it left the hash unchanged. Callers always pass the checkout root, so this does not bite today. Running ls-files from `git -C "$dir" rev-parse --show-toplevel` would make the header's claim hold for any `<dir>`.
- `scripts/tree-record.sh:22`: a dangling untracked symlink or a nested untracked repo makes `hash-object` fail, so the script exits 1 (probed: "could not open 'dangling'", "Unable to hash nested/"). This fails closed, which is correct, but a checkout holding either one can never be recorded, so its mutation check is always blocked. Worth a follow-up if one ever shows up.
- `scripts/tree-record.sh` is mode 100644. Every other `scripts/*.sh` is 100755. It works because callers use `bash`, but it differs from its siblings.
- `test_unchanged_tree_prints_identical_output` (`:62`) compares two `record()` outputs without checking that they succeeded, so a script that always fails would pass it. Using `hash_of()` for one of the two calls would add the precondition.
- `test_failed_diff_is_not_hashed_as_empty_input` has the same shape as the rows of `test_failures_exit_non_zero_with_no_hash_line`. It could become a third subTest row, following the exemplar `test_lock.py` table style. There are only two blocks, so this is below the blocking threshold.
- The precondition assertions in the `hash_of` helper (`:17`, `:19`) have no recorded break. They are guard assertions that common.md Tests requires, so I did not flag them.
- CHANGELOG entry: checked against the whole diff, and accurate.

## Coverage

Reviewed every changed file: `scripts/tree-record.sh`, `tests/acceptance/test_tree_record.py`, `references/common.md`, `agents/implementer.md`, `agents/acceptance-test.md`, `scripts/allow.sh`, and `CHANGELOG.md`.

Compared against `scripts/simplify-proof.sh` and `scripts/discovery.sh` (header and `set -euo pipefail`), and `tests/acceptance/test_lock.py` and `fixture.py`.

Ran the REPO.md Review checklist sections Every diff, Engine prompts, and Scripts. Scripts: the git commands run in `<dir>` via `-C`, and the only bare `git hash-object --stdin` reads stdin, so the cwd does not matter. There is no destructive step.

There is no UI, so no browser inspection was needed. No LSP was available. I ran a review-only edge-case probe script in the review scratch and deleted it afterwards.

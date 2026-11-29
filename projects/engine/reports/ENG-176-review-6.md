# ENG-176 review 6

Branch eng-176-discovery-record-scanned-sha, tip 93649db59c3aa1b36c79df48eea848290e655d42, base origin/main (7992c24). Full review in scratch review-eng-176-discovery-record-scanned-sha.

## Blocking findings

None.

## Acceptance criteria

1. (respec 1) Regression test, `--sha <S>` after the base advanced: pass. `test_docs_recorded_at_a_scanned_sha_is_due_once_the_base_moved_past_it` (test_discovery.py:212) asserts the precondition that the ref moved (217), that `<S>` is stored (219), and that `due` prints `docs` after a backdate (221). The implementer's record shows it fails at base 7992c24 (218: the base rejects `--sha` as "not key=value"), and the base-behaviour mutation (`--sha` accepted but ignored) fails 219.
2. `record` without `--sha` stamps the current ref: pass. The no-`--sha` path still stamps `sha` from the bash `rev-parse` (discovery.sh:29-30, 100). `test_docs_waits_for_the_base_to_advance` is unchanged: the diff adds tests only. 255/256 also cover it.
3. A `--sha` that is not a commit exits non-zero and changes no state: pass. Validation runs before the write (discovery.sh:88-98). `test_record_sha_that_is_no_commit_changes_nothing` has two rows, an unknown name and a tree object (the second catches a dropped `^{commit}` peel), and compares the whole parsed state, including the prior entry's `at`, against the state before the call (247).
4. (respec 1) An abbreviation or ref name stores the full SHA: pass. The script stores `rev-parse` stdout, not `rest[1]` (discovery.sh:94). Test rows at 226-228. The mutation record holds the rejected alternative (store `rest[1]` verbatim), and it fails both rows at 228.
5. `--sha` with watermarks stores both: pass. Lines 234/236/237. If `--sha` were parsed as a mark, the call would exit "not key=value" and fail 234. Dropping the marks fails 237.
6. (respec 1) `base` prints the unfetched local ref, equal to the no-`--sha` stamp: pass. Both use the same `sha` variable. Only `due` fetches (discovery.sh:28). Lines 253-256: the test pushes a new commit to the bare origin, checks that `base` prints the old local ref and that the ref did not move, and checks that `record` stamps the same value.
7. (respec 1) Docs: pass. I read these against the script:
   - pipelines/discovery.md:24-25 (call block).
   - Step 1 (lines 35-39), which captures the SHA, says to skip `--sha` when `base` exits 1, and explains why a scanner reading past the SHA is safe. That holds: `due` skips `docs` only on exact equality (discovery.sh:79), and the scanner window starts at the stamped SHA (agents/discovery.md:48, 89).
   - Step 3 (line 62).
   - docs/guide.md:143.
   - A grep of `pipelines/`, `docs/`, `agents/discovery.md` and README.md finds no remaining claim that `record` stamps the record-time base. The call block's "(default: the current base)" describes the no-`--sha` path, which is true.
8. No INVARIANTS.md regressions: pass (below).

## Invariants touched

- Rules agree across agents (pipelines/**): holds. agents/discovery.md:13 still describes the entry it receives as "(time, base SHA, watermarks)", which matches. The `discovery.sh` callers in scripts/drive-loop.sh, scripts/next.sh and commands/manage.md use only `due`, which did not change. scripts/allow.sh:65 (`Bash(bash $scripts/discovery.sh *)`) already covers `base`, so a headless pass can make the new call.
- Merging stays gated (pipelines/**, scripts/**): holds. No gh pr calls were added.
- Plugin paths stay portable (pipelines/**): holds. The new calls use the `discovery.sh <subcommand>` shorthand under the block's `${CLAUDE_PLUGIN_ROOT}` call form (pipelines/discovery.md:20).
- State upgrades are never skipped: not touched. The `discovery.json` format is unchanged (`sha` stays a full SHA), so no migration is needed.

## Contract and tests

- spec-checklist: the Key surfaces entry for `discovery.json` (`at`, `sha`, `marks`) is unchanged. No out-of-scope work: no fixed scanner window, no migration, no change to `due`'s fetch. No invented constants. The names (`base`, `--sha`) match the ticket.
- Pre-existing tests edited: none, so no existing-test rule applies.
- Mutation record: I ran `scripts/mutation-items.sh` on origin/main..HEAD. It prints 23 items: 5 tests, 2 rows (226, 245), and 16 assertions. Every assertion item has a row in implementer-5's table with a failing break on its own line. The two rows are covered by the 228 entry (both rows fail under the verbatim-store break) and the 246 entry (the tree row fails under the dropped peel, both rows under the removed reject). Each test is covered through its assertions. No row is empty or cites another line. The record was taken at tip 93649db, and neither the tests nor the code changed after it.
- Bug regression record: present and discriminating, as described under criterion 1.

## Linter

`commands.lint` through run.sh exits 0. `shellcheck` is installed (/usr/bin/shellcheck), so the shellcheck step ran; `shellcheck -S warning scripts/discovery.sh` alone is clean too.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff has no UI.

## Conventions

- The test layout follows its siblings:
  - subTest tables match `test_record_rejects_bad_input_without_writing_state` (test_discovery.py:258-263).
  - The `fetch_origin` helper sits between test methods, as `advance_origin` (line 121) does.
  - The `record` and `read_state` helpers are reused.
- The script follows the exemplar's shape (usage header, `set -euo pipefail`, python heredoc). Usage errors keep the `sys.exit("usage: ...")` form of discovery.sh:86.
- Commit messages hold no ticket ids or process history.

## Correctness

- `rev-parse -q --verify <rev>^{commit}` rejects option-shaped input. I checked `--foo^{commit}`, `-n^{commit}`, an empty rev and `HEAD:^{commit}`, and each exits 1. So a value starting with `-` cannot be stored.
- Marks are now validated before any write. A bad mark used to be rejected only after `entry.update`, and since that came before the dump, nothing was written in either version. The behavior is the same, and the order is now explicit.
- `base` with no ref: `sys.exit(1)`, nothing printed, which matches the header and step 1.
- REPO.md Review checklist, Scripts: the usage header matches the parsing and exit codes. Every git command runs in `repo` from code-repo.sh, and a failure there stops the script under `set -e`. The diff adds no destructive step; the write is the existing tmp-plus-`os.replace`.

## Non-blocking notes

- tests/acceptance/test_discovery.py:231-233: `test_record_sha_with_marks_stores_both` advances and fetches but does not assert that `origin/main` moved before relying on `head` differing from the current ref (line 236 only discriminates `--sha` from the default when they differ). The regression test asserts this precondition (217), and this test should too (common.md Tests: assert the data condition first). Today `self.s.git` raises on a failed fetch, and a successful fetch always moves the ref, so the test can fail as written.
- pipelines/discovery.md:62: the step 3 line runs past the file's usual wrap width. Cosmetic only.
- discovery.sh `base` exits with code-repo.sh's code when the state dir has no code repo, and step 1 only names exit 1. `record` fails the same way in that state, so the pipeline has nothing different to do.

## Coverage

- Files reviewed: scripts/discovery.sh (whole file), pipelines/discovery.md, docs/guide.md, tests/acceptance/test_discovery.py (whole file).
- Readers checked by grep: agents/discovery.md, scripts/drive-loop.sh, scripts/next.sh, scripts/allow.sh, commands/manage.md, commands/init.md, commands/upgrade.md.
- REPO.md Review checklist: I applied the Every diff, Engine prompts and Scripts sections.
- Not run, by role: acceptance tests (I judged them by reading and from the implementer's record) and mutations.

## Verdict
verdict: APPROVE
tip: 93649db59c3aa1b36c79df48eea848290e655d42

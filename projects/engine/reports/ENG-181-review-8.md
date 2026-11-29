# ENG-181 review 8

- Branch: `eng-181-requirechecks-unrun-workflow`, tip `44e01f423f4719fdd790a38d8528a913a6e258b2`, base `origin/main` (merge-base 8c7cd80).
- Mode: full review of the concern review 6 bounced on (`scripts/required-checks.sh` `block()`), and delta mode for everything else: `git diff 8553e39..44e01f4`.
- Scratch: `worktrees/review-eng-181-requirechecks-unrun-workflow`, created with `checkout.sh scratch`.

## Delta

`git diff --stat 8553e39..HEAD` shows 2 files, 7 insertions and 1 deletion:
- `scripts/required-checks.sh`: the guard in `block()` (lines 85-86) and the header note (lines 11-13).
- `tests/acceptance/test_required_checks.py`: two new rows in `test_malformed_values_exit_the_config_code` (lines 73-74).

The Required fix landed verbatim:
- In `block()`, a non-blank line with space-indent of 2 or less that starts with `-` after `lstrip()` now calls `fail(line.strip())`. Any other such line still hits `break`.
- The two rows match the Required fix text character for character.
- The header states the new config error.
- Nothing else changed.

## Blocking findings

None.

## Bounce concern, reviewed in full

I ran the script on scratch REPO.md inputs. These are not acceptance tests.

| Input | Result |
|---|---|
| bare key, `    - ci`, then the front matter's closing `---` | rc 0, `ci` |
| bare key, `    - ci`, then `  method: squash` | rc 0, `ci` |
| bare key, then sibling `  method: squash` | rc 0, empty |
| bare key as the last key before `---` | rc 0, empty |
| `  - ci` at the key's indent | rc 5, `unreadable value: - ci` |
| `\t- ci` | rc 5 |
| `- ci` at indent 0 | rc 5 |
| `    - a` then `  - b` | rc 5, `- b` |
| flow `[ci]` | rc 0, `ci` |
| CRLF block list | rc 0, `ci` |
| no front matter, block list, then a top-level key | rc 0, `ci` |

The front matter's closing `---` cannot trip the new guard: `read()` slices the lines to `lines[1:end]`, which excludes it (`required-checks.sh:105-107`). So valid block lists still parse. A block list with an item at the key's indent or less now fails closed, and so does a tab-indented one.

Doc claim, header lines 11-13: "a `- ` item indented two spaces or less, by spaces or a tab, is a config error". The code makes this true:
- `indent` counts only leading spaces (`:83`), so any tab-led line has indent 0;
- the guard is at `:84-86`.

The guard also catches `-ci` with no space. That is wider than the sentence, but the sentence is not contradicted, and the wider catch fails closed.

## Acceptance criteria

Delta mode: no criterion is tagged `(rework N)`. Criteria 1-13 keep the verdicts review 6 gave them at 8553e39. The delta changes no file those verdicts rest on, except the two named above.

1-4, 6-13. Pass, unchanged from review 6.
5. Pass, and strengthened: the "fails if a malformed value is read as the empty list" clause now also covers a shallow and a tab-indented block item.
14. Pass. Review 6 failed it only on its finding 1, and that finding is fixed. The invariants are below.

## Invariants touched

- **Merging stays gated**: holds, and is stronger. A shallow block item no longer drops the requirement silently.
- **State upgrades are never skipped**: unchanged by the delta. Migration 013 and `stateVersion: 13` stand.
- **Rules agree across agents**: unchanged. The delta has no prose outside the script header.
- **Plugin paths stay portable**: unchanged.

## Mutation record check

- `mutation-items.sh <scratch> 8553e39` prints nothing for the delta range. The two new lines are tuple entries of an existing table, so the script does not list them as items.
- Against `origin/main`, the script lists the table at `test_required_checks.py:79 row` and assertions `:81-84`.
- The implementer-7 table holds rows for both new table entries. Each fails at `:81`, the row's own exit-code assertion, under the required break (the guard reverted to a plain `break`). That break reproduces the bugged behavior.
- A second break (`lstrip(" ")` in the guard) fails the tab row alone.
- The rows for every other `test_required_checks.py` item were re-run at 44e01f4.
- The rows from implementer-5 for the other test files still apply, since those files are unchanged since 8553e39.

## Tests across the branch

Between 8553e39 and the tip, the only test change is the two added rows. Review 6 checked every test on the branch against the Bar at 8553e39, and nothing was deleted or weakened since.

## Lint

`commands.lint` exits 0: bash -n, py_compile, and shellcheck -S warning.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- The notes from review 6 still stand: the duplicate `requiredChecks` key is read from its first line only, the file-name wording in `init.md`, the `ci-wait.sh` 124 stderr text with no names, the babysitter GREEN after exit 1, and the file modes.
- The implementer reports that `origin/main` moved to a15e37b, which touches `commands/init.md` and `docs/guide.md`. A rebase may conflict there. a15e37b adds no migration, so 013 is still the next number.

## Coverage

- **Read in full:** `scripts/required-checks.sh` at the tip, and the delta of `tests/acceptance/test_required_checks.py`.
- **Checked:**
  - the REPO.md Review checklist (Every diff and Scripts): the header matches the parsing, there is no git command, and there is no destructive step;
  - the LESSONS entries for `scripts/**` and `tests/acceptance/**`.
- **Not run:**
  - acceptance tests, per the gate rule;
  - UI inspection: there is no browser UI and `commands.preview` is empty.

## Verdict
verdict: APPROVE
tip: 44e01f423f4719fdd790a38d8528a913a6e258b2

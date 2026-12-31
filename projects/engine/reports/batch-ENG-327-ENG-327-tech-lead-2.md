# Tech-lead gate: ENG-327

## Decision

OPENED. No blockers and no untested hotspots. One draft PR opened.

## PR

- #443 https://github.com/NicholasKChoi/code-factory/pull/443 - base `main`, new, head `02f5d4116404a484c346383338cf8d336e22674b`

### Merge risk
**high** - narrows what an existing REPO.md may contain: some lines that were ignored, such as a `- ` bullet inside a `why:` block or a block-form `symbols:` list, now stop the script. A revert fully undoes it.

### Review focus
- [`scripts/ticket-lint.py`:295-330](https://github.com/NicholasKChoi/code-factory/pull/443/files#diff-21ebf664ad111b76403340d99759039b94a45e768200653553ae60064f95fa5aR295-R330) - a REPO.md that worked before is rejected, stopping spec checks and dependency detection, or a listed path is dropped without an error - compare the accepted and rejected entry shapes with the REPO.md files in use - pinned by [`test_ticket_deps.py`: test_accepted_hub_forms_skip_the_listed_files](https://github.com/NicholasKChoi/code-factory/pull/443/files#diff-aa822bd1072ea1937a481b463a9dabe4c731de3b36e773b6bd56a601d4f93924R122-R145) and [test_a_rejected_hub_list_exits_1_and_leaves_the_ticket](https://github.com/NicholasKChoi/code-factory/pull/443/files#diff-aa822bd1072ea1937a481b463a9dabe4c731de3b36e773b6bd56a601d4f93924R153-R201)

## Reviewed

- Range `origin/main...eng-327-inline-hubfiles-list`: merge base `0199545`, commits `c878257` and `02f5d41`.
- 4 files: `scripts/ticket-lint.py`, `scripts/ticket-deps.py`, and their two acceptance test files. +86/-28 LoC outside tests.
- `origin/main` has moved past the merge base, in none of these files; `git merge-tree` produced a tree with no conflict.
- Ran `test_ticket_[dl]*.py` under `tests/acceptance`: 79 tests, OK.
- The new reader parses this repo's state `REPO.md` (four `criticalPaths`, two `hubFiles`) and `templates/REPO.md` (both empty).

## Non-blocking notes

- The push reported `c878257..02f5d41`, so `origin/eng-327-inline-hubfiles-list` already held `c878257` before this run, although the task was marked new. It was a fast-forward, and no PR in any state existed for the branch. The manager may want to find out what pushed it.
- The newly rejected REPO.md forms are what the ticket asks for and follow the PROJECT.md decision that hand readers reject unknown forms. An entry that puts `why:` before `path:`, or has `- ` entries at column 0, is valid YAML and is rejected. Neither was read correctly before.
- A `symbols:` value holding a bracket inside a name (such as `Foo[T]`) is now rejected; before, it was read.
- `agents/spec-gate.md` and `agents/ticket.md` call the lint with `--spec` and do not mention its new exit 2 cause. The stderr line names the file, field, and text.

## Verdict
verdict: OPENED
pr: ENG-327 443 02f5d4116404a484c346383338cf8d336e22674b new

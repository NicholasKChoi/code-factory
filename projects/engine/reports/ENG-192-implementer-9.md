# ENG-192 implementer report 9 (Rework 1)

- Ticket: ENG-192, Rework 1 Required fixes (one item, done and ticked).
- Branch: eng-192-tie-mutation-record-to-test-file-state
- Tip: b4df278794694a963f6e924c1cfe029d3f164f3e (one new commit on top of 09637ec6)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-192-tie-mutation-record-to-test-file-state
- Own-commit check: skipped. The checkout had no `origin/<branch>` ref before the call, and `checkout.sh task` reused it at the same tip (09637ec6).

## Files touched

- `scripts/mutation-items.sh`: `state_hash` no longer opens a directory path. A directory counts as `symlink <target>` for a directory symlink, `repo <HEAD>` for a dir that is its own git top level (a submodule), and `directory` otherwise. Paths have their trailing `/` stripped, so an untracked nested repo (`tests/sub/`) and the committed gitlink (`tests/sub`) hash the same. The header's `Exits:` line now lists an unreadable changed regular test file as an exit-1 cause, and the hash description names the directory case.
- `tests/acceptance/test_mutation_items.py`: new `test_submodule_under_a_test_dir_is_hashed_by_its_head`.

## Tests run

- `python3 -m unittest test_mutation_items test_verdict` in `tests/acceptance`: 39 tests, OK.
- `commands.unit` (`bot/tests`): 113 tests OK, 36 skipped (discord.py is not installed locally).
- What the tests encode:
  - A submodule under `tests/` exits 0 with an `at` line, both as an untracked nested repo and once it is committed as a gitlink.
  - The hash is the same before and after the commit.
  - The hash changes when the submodule's HEAD moves.

## Pre-existing tests edited

None.

## Doc claims

- Header: "A directory (a submodule, a directory symlink) counts as its HEAD, link target, or a marker." Made true by `directory_state` in `scripts/mutation-items.sh`.
- Header `Exits:`: "a changed regular test file cannot be read". Made true by the `except OSError` exit 1 in `state_hash`, which a directory no longer reaches because of the `os.path.isdir` branch.
- Code comment in `directory_state`: an uninitialized submodule dir is not its own top level, and running rev-parse there would report the outer repo's HEAD. This is why `directory_state` checks that `--show-toplevel` equals the dir.

## Pinned outputs

None.

## Bug regression at base

- Base for the rework is the reviewed tip 09637ec6. Break 1 below restores that tip's `state_hash` behaviour (no directory branch).
- Under it, `test_submodule_under_a_test_dir_is_hashed_by_its_head` fails at `test_mutation_items.py:256` (`loose = self.stamp(base)`) through `output`'s returncode assert. The message is `1 != 0 : ... cannot read tests/sub`, which is the bug the review named.
- I did not run the test in a separate `regress-` checkout. The break in the mutate scratch stands in for it.

## Mutation checks

- Ran in scratch `mutate-ENG-192`, created with `checkout.sh scratch` from the committed task tip. No file copy was needed because the task checkout had no uncommitted state.
- No provisioning: the repo needs only python3 stdlib, and it has no codegen or acceptanceSetup.
- `tree-record.sh` on the task checkout before: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`. After: identical.
- Quoted `at` line of the final run (`mutation-items.sh <checkout> origin/main` at the tip): `at b4df278794694a963f6e924c1cfe029d3f164f3e b8fef418eebe87c2`.
- Item list: `mutation-items.sh` prints the same items as in report 7. Their lines are unchanged because the new test was inserted after line 248, the last item report 7 listed in this file. The only new items are the ones below. The rows for report 7's items stand as recorded there. Their breaks covered production code this rework did not change, except that `state_hash` gained the directory branch, which no earlier item reaches.
- I wrote an assertion at the new test's line 259 that the path was a gitlink (mode 160000). No production break can fail it, so I deleted it before the final commit, per the mutation rule.

| item | break | alternative substituted | failing line |
|---|---|---|---|
| tests/acceptance/test_mutation_items.py:250 test_submodule_under_a_test_dir_is_hashed_by_its_head | scripts/mutation-items.sh `if os.path.isdir(full):` -> `if False:` (the reviewed tip's behaviour) | n/a | tests/acceptance/test_mutation_items.py:256 (stamp returncode 1, `cannot read tests/sub`) |
| tests/acceptance/test_mutation_items.py:259 assertEqual(stamp, loose) | scripts/mutation-items.sh `{p.rstrip("/") for p ...}` -> `{p for p ...}` | n/a | tests/acceptance/test_mutation_items.py:259 |
| tests/acceptance/test_mutation_items.py:261 assertNotEqual(stamp, loose) | scripts/mutation-items.sh `return "repo " + lines[1]` -> `return "directory"` | the rejected alternative: a directory hashed by a marker only, not by its HEAD | tests/acceptance/test_mutation_items.py:261 |
| claimed case "hashed by its head" (name of :250) | same as row :261 | same marker-only alternative | tests/acceptance/test_mutation_items.py:261 |

No test reaches the uninitialized-submodule and directory-symlink branches of `directory_state`. No item claims them.

## Codegen, build, lint

- codegen and build: not set in REPO.md.
- lint (`commands.lint`, shellcheck present): passed.
- I ran no acceptance suite beyond the two files above.

## Invariant check

- Rules agree across agents: no prose changed in this pass.
- Merging stays gated: unchanged.
- Plugin paths stay portable: no paths were added to agents or commands.

## Unverified assumptions added

None. The test uses a real nested git repo and a real gitlink, with no fakes.

## Out-of-scope findings

- The untracked-file loop in `mutation-items.sh` reports a nested repo dir on stderr as `skipped tests/sub/: unreadable`. That is harmless and the exit stays 0, but the wording reads like an error.

## Verdict

verdict: needs_review
tip: b4df278794694a963f6e924c1cfe029d3f164f3e

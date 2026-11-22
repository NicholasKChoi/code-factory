# ENG-138 implementer report 3

Status: needs_review
Branch: eng-138-mutation-record-untracked-fails-closed, tip 8cd2248e7c67f00f5925bad47521613a104a7ab3
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-138-mutation-record-untracked-fails-closed

## Files
- scripts/tree-record.sh: new; status listing plus one `hash <sha>` over tracked diff and untracked file contents; pipefail, exit 1 on any git failure with no hash line, 2 on usage.
- tests/acceptance/test_tree_record.py: new, ScratchCase.
- references/common.md: mutation steps 1 and 5 call the script; failed call is `blocked`.
- agents/implementer.md, agents/acceptance-test.md: Mutation checks bullet describes the script's output.
- scripts/allow.sh: rule and header entry for tree-record.
- CHANGELOG.md: Unreleased entry.

## Tests
- test_tree_record: 9 tests (subTests for 2 failure targets) pass. Invariants: untracked create/edit/rename change hash; tracked edits differ; ignored file does not; identical output on unchanged tree; non-git, missing, and empty-repo (failed diff) exit 1 with no hash; usage exit 2.
- test_allow_coverage + test_tree_record: 28 pass. bot unit suite: 114 OK (37 skipped, no discord.py). I did not run the full acceptance suite (acceptance-test's). A first accidental full run was killed.
- Single-file command: `cd tests/acceptance && python3 -m unittest test_tree_record`.
- No pre-existing tests edited.

## Doc-wording check (acceptance criterion 5)
Not written. CLAUDE.md forbids tests asserting wording in agent or command files, which overrides that criterion. I grepped agents/ and references/ for "tracked-diff": no match remains.

## Doc claims
- common.md step 1: "one hash over the tracked diff and the contents of every untracked, non-ignored file" is true per tree-record.sh (diff --binary HEAD, ls-files --others --exclude-standard).
- tree-record.sh header claims match the code (exit 1 on git failure, 2 on usage).

## Bug regression at base
The base record (`git diff --binary HEAD | hash-object`) is reproduced by break 1 below: the untracked edit and rename tests fail. Not run against a literal base checkout because the script does not exist at base.

## Mutation checks
Ran in scratch `mutate-ENG-138` (created from the committed branch tip, so the task checkout was clean: status empty both times, tree-record hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f before and after, match). Provisioning: none needed (bash and python only). Each break reset with `git checkout -- <file>` and `git diff --exit-code`; scratch removed.
Breaks in scripts/tree-record.sh:
1. Combined hash drops untracked part (base behavior, the rejected alternative): fails test_editing_an_untracked_file_changes_the_hash and test_renaming_an_untracked_file_changes_the_hash.
2. Untracked hashed by path only (not content): fails test_editing_an_untracked_file_changes_the_hash.
3. Tracked diff dropped: fails test_two_edits_of_a_tracked_file_differ.
4. `pipefail` removed (the unguarded pipe): fails test_failed_diff_is_not_hashed_as_empty_input.
5. Diff failure swallowed (`|| true`): fails test_failed_diff_is_not_hashed_as_empty_input.
6. Ignored files included: fails test_ignored_file_does_not_change_the_hash.
7. Usage check removed: fails test_usage_error.
8. Random suffix on output: fails test_unchanged_tree_prints_identical_output.
9. Status listing dropped: fails test_status_listing_names_untracked_files.
10. `git -C "$dir"` replaced by `git -C .`: fails both subTests (plain dir, missing dir) of test_failures_exit_non_zero_with_no_hash_line.
Survivor: removing only the status `|| exit 1` guard passes, because the diff guard downstream still exits 1; the guard is redundant, no test item claims it alone.

## Lint, build
No build or codegen set. `bash -n` on scripts/*.sh clean; shellcheck -S warning on tree-record.sh and allow.sh clean (full `commands.lint` py_compile not run separately).

## Invariants
Rules agree across agents: common.md and both agent files describe the same record. Merging stays gated: read-only script, no PR step. Plugin paths: `${CLAUDE_PLUGIN_ROOT}/scripts/tree-record.sh` in common.md.

## Unverified assumptions added
None.

## Out-of-scope findings
Existing allow-rule owners must re-run allow.sh to get the new rule (noted in CHANGELOG).

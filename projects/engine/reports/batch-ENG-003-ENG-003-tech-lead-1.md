# Tech-lead: batch ENG-003 (tech-lead-1)

Decision: **OPENED** - no blockers and no untested hotspots. One draft PR is open.

## PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/33 - base `main`, head `eng-003-checkout-sh-task-fetch-remove` at 61c803abe74363c97f50753f7aa44ddc525c82fe (pushed by this gate; the branch was not on origin before). Draft: true.

### Merge risk
**high** - security-relevant: `allow.sh` makes a script that runs `rm -rf` under the state dir runnable by every agent without a permission prompt, so a confinement defect in `remove` deletes data unasked. The script is otherwise new and unused, and a revert undoes it.

### Review focus
- [`scripts/checkout.sh:460-484`](https://github.com/NicholasKChoi/code-factory/pull/33/files#diff-9a1f27ce003993721c6eeb3f2cdbe635c853ad9a92edba83ffc896f949f164fbR460-R484) - with the new always-allowed rule ([`scripts/allow.sh:28`](https://github.com/NicholasKChoi/code-factory/pull/33/files#diff-3bb3a9542c600ed48ac06743f8d667e07a8589f1eac11f8390a0c97cc4933615R28-R28)), any agent can call `remove` with no prompt. A name that escapes `<root>`, or a path inside a checkout's work tree, would be `rm -rf`ed silently - check that the name checks (`valid_branch`/`valid_scratch_name`, `:84-89`) and `refuse_inside_checkout` (`:126-134`) run before any `kind_of` branch reaches the `rm` - pinned by [`tests/acceptance/test_checkout.py`: test_bad_names_are_exit_2_and_change_nothing](https://github.com/NicholasKChoi/code-factory/pull/33/files#diff-6173be227183c758ee387210a8651b2b8d9cd819b81c9d257fa048a88316099aR1018-R1026) and [test_path_inside_a_checkout_is_exit_2_keeping_the_work_tree](https://github.com/NicholasKChoi/code-factory/pull/33/files#diff-6173be227183c758ee387210a8651b2b8d9cd819b81c9d257fa048a88316099aR1010-R1017)
- [`scripts/checkout.sh:288-335`](https://github.com/NicholasKChoi/code-factory/pull/33/files#diff-9a1f27ce003993721c6eeb3f2cdbe635c853ad9a92edba83ffc896f949f164fbR288-R335) - a repeat `task` on a diverged branch runs `reset --hard origin/<branch>`. If the `git cherry` count or the untracked-file guard is wrong, an agent's unpushed commits or untracked files are discarded with exit 0 `updated` - check that every refusal happens before the first `checkout`/`merge`/`reset` and that a failing git read exits 1 - pinned by [`tests/acceptance/test_checkout.py`: test_cherry_is_consulted_so_a_rewritten_remote_with_new_patches_exits_4](https://github.com/NicholasKChoi/code-factory/pull/33/files#diff-6173be227183c758ee387210a8651b2b8d9cd819b81c9d257fa048a88316099aR584-R592) and [test_reset_over_an_untracked_file_exits_4_keeping_it](https://github.com/NicholasKChoi/code-factory/pull/33/files#diff-6173be227183c758ee387210a8651b2b8d9cd819b81c9d257fa048a88316099aR641-R658)
- [`scripts/checkout.sh:182-190`](https://github.com/NicholasKChoi/code-factory/pull/33/files#diff-9a1f27ce003993721c6eeb3f2cdbe635c853ad9a92edba83ffc896f949f164fbR182-R190) - two concurrent creates of the same path: if `mv -nT` replaced an empty directory, or moved into an existing one, the loser would overwrite or nest inside the winner's checkout - check that the post-move `-e $tmp` test catches every no-op `mv` - pinned by [`tests/acceptance/test_checkout.py`: test_target_appearing_during_create_is_never_replaced](https://github.com/NicholasKChoi/code-factory/pull/33/files#diff-6173be227183c758ee387210a8651b2b8d9cd819b81c9d257fa048a88316099aR387-R408)

## What I reviewed

- Commit range: `118c181..61c803a` (merge-base with origin/main is 118c181, the current origin/main tip), 5 commits, all ENG-003.
- Files: `scripts/checkout.sh` (+494, read in full), `scripts/allow.sh` (+3/-2), `scripts/code-repo.sh` (+4/-3, header only), `CHANGELOG.md` (+5), `tests/acceptance/test_checkout.py` (+1071; read the class and test list plus the bodies of the pinning tests).
- Reviewable LoC: +506/-5, excluding the tests.
- Loaded: REPO.md, INVARIANTS.md, LESSONS.md (empty), PROJECT.md (Open questions: none), the ticket, and the gate reports (review-4 APPROVE, acceptance-test-1 PASS with 98 tests and about 85 mutations, suite-1 PASS, simplify-1 no change).
- Stack check: a single branch on `main` whose diff holds only this task. No existing PR, so I created one (`gh pr create --draft`). `gh pr edit` failed on the Projects-classic GraphQL deprecation error, so I set the body with `gh api -X PATCH repos/.../pulls/33 -F body=@file`.

## Invariants

- Merging stays gated: the script makes no `gh` call and no push (the tests assert this on every case with a logging `gh` stub and a check that origin's refs are unchanged).
- State upgrades are never skipped: no template field, state file, or layout changes. The clone layout migration belongs to the later migration ticket, and nothing calls `checkout.sh` yet (checked with `git grep` on agents/commands/pipelines/references/scripts/hooks/bot).
- Rules agree across agents: no prompt changes. The `allow.sh` header now lists `lock` and `checkout`, matching its rules.
- No open question was answered unilaterally.

## Blast radius

Small. `checkout.sh` is new and has no callers. The only change to existing behavior is the extra rule `allow.sh` writes into `settings.local.json`. No criticalPaths file is touched.

## Non-blocking notes

- `die_legacy` (`scripts/checkout.sh:136`) tells users to rerun `checkout.sh convert`, a subcommand that does not exist yet (simplify noted this too). The ticket requires this wording and a later ticket adds `convert`. Exit 5 is unreachable in practice until callers exist, but `convert` should land before any prompt switches to `checkout.sh`.
- `fetch_origin` (`:195`) runs `git fetch` against the real origin URL with no `GIT_TERMINAL_PROMPT=0` or ssh `BatchMode`. On a host where credentials or a host key need a prompt, a headless agent would hang instead of taking the offline fallback. Worth setting in the prompt-switch ticket.
- `reset` is chosen whenever `git cherry` shows no `+` lines (`:301-306`). If a branch was reordered or reworded locally but not pushed, keeping the same patches, a repeat `task` resets that local rewrite to origin. The reflog still holds it. This matches the design's rebase rule, and a local rebase onto a newer base shows `+` lines for the new base commits, so it exits 4.
- The always-allowed rule lets any agent `remove` any tagged checkout of any project without a prompt (by design: no dirty or unpushed guard). This is the reason for the `high` rating, not a defect.
- Process: the branch existed only locally (not on origin) when this gate ran. I pushed it.

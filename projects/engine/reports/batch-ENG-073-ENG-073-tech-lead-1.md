# Tech-lead gate: batch ENG-073-ENG-073

## Decision

PASS, one draft PR opened. No blockers and no untested hotspots.

## Opened PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/119 - base `main` - **new** - head `f592c4215ce17b74ac0b228fcae0f44835c4a76c` (branch `eng-073-allow-rules-prompt-called-scripts`)

### Merge risk
**high** - security-relevant: it widens the always-on permission allowlist (`question-bot.sh start` installs a package and starts a background network process without a prompt), and a revert does not remove rules an owner has already installed.

### Review focus
- [`scripts/allow.sh:54`](https://github.com/NicholasKChoi/code-factory/pull/119/files#diff-3bb3a9542c600ed48ac06743f8d667e07a8589f1eac11f8390a0c97cc4933615R54-R54) - if the rule loses its `start` scope, a headless pass can run `install-service` or `uninstall-service` and change the owner's systemd units with no approval - check the rule keeps the `start` subcommand - pinned by [`tests/acceptance/test_allow_coverage.py`: test_question_bot_is_allowed_for_start_only](https://github.com/NicholasKChoi/code-factory/pull/119/files#diff-b15b8d13bf139dbba04fbc06aa2116af884ba183e70649155d45ef5fce399301R140-R147)
- [`scripts/allow.sh:63`](https://github.com/NicholasKChoi/code-factory/pull/119/files#diff-3bb3a9542c600ed48ac06743f8d667e07a8589f1eac11f8390a0c97cc4933615R63-R63) - if the `push.sh` rule reaches the base array, every owner who reruns `allow.sh` with no flags allows force-pushes and remote branch deletes unasked - check it is added only under `$with_prs` - pinned by [`tests/acceptance/test_allow_coverage.py`: test_base_rules_cover_the_prompt_scripts_and_push_needs_with_prs](https://github.com/NicholasKChoi/code-factory/pull/119/files#diff-b15b8d13bf139dbba04fbc06aa2116af884ba183e70649155d45ef5fce399301R125-R138)

## What I reviewed

- Range: `43376d6..f592c42` (merge-base with origin/main to tip): b12e80b, 1655bfd, f592c42.
- Files: scripts/allow.sh, commands/init.md, commands/manage.md, tests/acceptance/test_allow_coverage.py, CHANGELOG.md. +49/-17 in total; +15/-7 reviewable (tests and CHANGELOG excluded).
- origin/main gained one commit since the fork (7172417: agents/spec-gate.md, agents/ticket.md, CHANGELOG.md). `git merge-tree` against origin/main merges cleanly, and that commit touches no allow-rule surface.
- Stack check: one member on `main`, and its diff holds only its own commits. No PR existed before this run, so this is a new PR.
- Hotspot pinning: test_question_bot_is_allowed_for_start_only computes the rules once for all flags and asserts that `start` has no problems and each other subcommand has exactly one. test_base_rules_cover_... asserts that `push.sh` is unallowed by the no-flag rules and allowed by the `--with-prs` rules. Either test fails if its rule regresses.
- Invariants: Merging stays gated holds (`push.sh` opens, un-drafts, and merges nothing). Rules agree across agents holds: init.md, manage.md, and the allow.sh header agree, and upgrade.md:33 already passes `--with-prs`. No REPO.md or state format change, so no migration is needed.
- The widened permissions are the purpose of the ticket, and the owner approved them (Q74 option B). This is not an open question answered unilaterally.

## Non-blocking notes

- Quoted call forms like `bash "${CLAUDE_PLUGIN_ROOT}/scripts/next.sh" "$PROJECT_DIR"` (manage.md:721) may not prefix-match `Bash(bash <path>/next.sh *)` if an agent keeps the quotes. This is an existing pattern (upgrade.md and init.md use the same form for already-allowed scripts) and is covered by the ticket's Unverified assumption and the PR's Preview check.
- `discovery.sh *` covers any subcommand. Today there are only `due` and `record`, which write only `discovery.json` and fetch the base branch, as the ticket intended.
- manage.md:1261 expects rebase, babysitter, and debugger to "report `push.sh` denied". Their prompts report push failures in general, not denials by name, so the manager has to tell a denial apart from the failure text.
- The PR body input file was left at /home/choin/git/code-factory/.claude/code-factory/projects/engine/reports/pr-119-body.md.

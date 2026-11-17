## Summary
A headless drive pass is denied outright on a Bash call no allow rule covers, and five scripts that the prompts call had no rule. `scripts/allow.sh` now adds base rules for `next.sh`, `fold-knowledge.sh`, `discovery.sh`, and `question-bot.sh start` (only the `start` subcommand; `stop`, `status`, `forget`, `install-service`, `uninstall-service`, and `run` stay owner-approved). `push.sh` passes any argument to `git push`, so it can force-push or delete a remote branch; it goes in the opt-in `--with-prs` group next to `gh pr create`, never in the base rules. Owners pick up the rules by rerunning `allow.sh`, which is idempotent. `commands/init.md` and the manage denial paragraph now say `--with-prs` also covers `push.sh`. The coverage test drops the five exemptions and pins the group each rule lands in.

Non-goals: no change to `run.sh`, `serve.sh start`, or `gh` rules, no new flag or rule group, and no state migration.

## Merge risk
**high** - security-relevant: it widens the always-on permission allowlist (`question-bot.sh start` installs a package and starts a background network process without a prompt), and a revert does not remove rules an owner has already installed.

## Review focus
- [`scripts/allow.sh:54`](https://github.com/NicholasKChoi/code-factory/pull/119/files#diff-3bb3a9542c600ed48ac06743f8d667e07a8589f1eac11f8390a0c97cc4933615R54-R54) - if the rule loses its `start` scope, a headless pass can run `install-service` or `uninstall-service` and change the owner's systemd units with no approval - check the rule keeps the `start` subcommand - pinned by [`tests/acceptance/test_allow_coverage.py`: test_question_bot_is_allowed_for_start_only](https://github.com/NicholasKChoi/code-factory/pull/119/files#diff-b15b8d13bf139dbba04fbc06aa2116af884ba183e70649155d45ef5fce399301R140-R147)
- [`scripts/allow.sh:63`](https://github.com/NicholasKChoi/code-factory/pull/119/files#diff-3bb3a9542c600ed48ac06743f8d667e07a8589f1eac11f8390a0c97cc4933615R63-R63) - if the `push.sh` rule reaches the base array, every owner who reruns `allow.sh` with no flags allows force-pushes and remote branch deletes unasked - check it is added only under `$with_prs` - pinned by [`tests/acceptance/test_allow_coverage.py`: test_base_rules_cover_the_prompt_scripts_and_push_needs_with_prs](https://github.com/NicholasKChoi/code-factory/pull/119/files#diff-b15b8d13bf139dbba04fbc06aa2116af884ba183e70649155d45ef5fce399301R125-R138)

## Preview checks
- [ ] Run `allow.sh` with no flags on a scratch repo, then in a Claude Code session there run `bash <plugin>/scripts/question-bot.sh start <board>`: it runs without a permission prompt, and `bash <plugin>/scripts/question-bot.sh stop` still prompts. This confirms Claude Code matches a subcommand-scoped rule against the command as written.

## Reviewer guide
Reviewable change: +15/-7 LoC (excluded: acceptance test, CHANGELOG)
- [`scripts/allow.sh`](https://github.com/NicholasKChoi/code-factory/pull/119/files#diff-3bb3a9542c600ed48ac06743f8d667e07a8589f1eac11f8390a0c97cc4933615) - four new base rules and `push.sh` under `--with-prs`; verify the subcommand scope on `question-bot.sh` and the group `push.sh` lands in.
- [`commands/manage.md`](https://github.com/NicholasKChoi/code-factory/pull/119/files#diff-4840ad7e18ecc310c0c737fea8fad3df576a8d9cc5c95c460fcd74afc64d3264) - the denial paragraph now sends the owner to `--with-prs` when `push.sh` is denied as well as `gh pr create`.
- [`commands/init.md`](https://github.com/NicholasKChoi/code-factory/pull/119/files#diff-7528de41e7db58db3e60d449ef4ddea402a6de7c8f31facf87e47e46cfba33e3) - the rule-group descriptions list the new base scripts and the `push.sh` part of `--with-prs`.

## Invariants and scope
Invariants touched: none. No PR is opened, un-drafted, or merged by a new path; `push.sh` only pushes branches. `init-state.sh` and `allow.sh` stay unallowed by design. Rules already installed are not removed or changed.

<!-- cf-stack -->
### Stack

Merge bottom-up (this PR marked `->`):

- -> #119

# code-factory engine: Task graph

Structured rows only. Narrative lives in the ticket file.

Statuses: `draft` → `spec_ready` → `ready` → `in_progress` → `needs_review` → `reviewed` → `tested`
→ `in_review` → `awaiting_merge` → `integrated`. Side states: `needs_spec`, `rework`, `bounced`,
`blocked`, `superseded`, `discarded`.

| id | title | milestone | criteria | component | risk | dependsOn | relatesTo | branch | branchTip | status | reworkCount | pr | ticket |
|----|-------|-----------|----------|-----------|------|-----------|-----------|--------|-----------|--------|-------------|----|--------|
| ENG-258 | Lower MANAGE_LIMIT to 120000 | M6 | M6.1,M6.5 | | standard | ENG-246,ENG-247,ENG-248,ENG-249,ENG-250,ENG-251,ENG-252,ENG-253,ENG-254,ENG-255,ENG-256,ENG-257 | | | | discarded | | | tickets/ENG-258-lower-manage-limit-to-120000.md |
| ENG-264 | Model checker: modelcheck.py, fixture impl and old_scripts, CI full history | M7 | M7.6 | scripts | standard | | | eng-264-model-checker | 9c451cb4618902d72862d859212feb205b526182 | integrated | 1 | 351 | tickets/ENG-264-model-checker.md |
| ENG-265 | scripts/plugin.py script_cmd and every Python, bot, and hook caller through it | M7 | M7.1,M7.2 | scripts | high | | | eng-265-script-resolver | fe67cc9ef71f1e663c45219f8eefc5f2d76f3bd5 | integrated | | 352 | tickets/ENG-265-script-resolver.md |
| ENG-282 | checkout state machine model and model test on the live checkout.sh | M7 | M7.6 | scripts | standard | ENG-264 | | eng-282-checkout-model | 66c32bc2385dd732bd5d0702b6eada835f9f5174 | integrated | 1 | 353 | tickets/ENG-282-checkout-model.md |
| ENG-266 | drive-loop plugin-updated end, per-pass guard hooks, per-call lock resolution | M7 | M7.2 | scripts | high | ENG-265 | | eng-266-drive-loop-plugin-updated | 0ecadf3d7803ff43f15796495c556ef0ef0091bf | integrated | 1 | 354 | tickets/ENG-266-drive-loop-plugin-updated.md |
| ENG-267 | Port allow.sh to allow.py with both rule forms; resolvers in migrations 001 and 005 | M7 | M7.1,M7.2,M7.3 | scripts | high | ENG-264,ENG-265,ENG-266 | | eng-267-allow-py | e2a4dc832a7f967c395330cfce457f6bb55033f1 | integrated | 1 | 356 | tickets/ENG-267-allow-py.md |
| ENG-268 | Migration 020 installs the python allow rules; upgrade runs `.py` migrations | M7 | M7.3 | migrations | high | ENG-267 | | eng-268-migration-020 | 73e0a6907ee5c6d3c51246a4614a52dff41321ec | integrated | | 357 | tickets/ENG-268-migration-020.md |
| ENG-269 | Port code-repo.sh to code-repo.py | M7 | M7.1,M7.2,M7.6 | scripts | high | ENG-264,ENG-266,ENG-268 | | | | needs_spec | | | tickets/ENG-269-port-code-repo.md |
| ENG-270 | Retire the next.sh and design-ahead.sh wrappers | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268 | | | | spec_ready | | | tickets/ENG-270-retire-wrappers.md |
| ENG-271 | Port agent-foreground-guard, tree-record, and pr-comments to Python | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268 | | | | spec_ready | | | tickets/ENG-271-port-small-three.md |
| ENG-272 | Port state-version.sh to state-version.py | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268 | | | | spec_ready | | | tickets/ENG-272-port-state-version.md |
| ENG-273 | Port graph.sh to graph.py with a state machine model | M7 | M7.1,M7.2,M7.6 | scripts | high | ENG-264,ENG-266,ENG-268 | | | d1fdd6a01779080aa85279718567dac09a44c5d2 | spec_ready | | | tickets/ENG-273-port-graph.md |
| ENG-274 | Port required-checks.sh to required-checks.py | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268 | | | | spec_ready | | | tickets/ENG-274-port-required-checks.md |
| ENG-275 | Port ci-wait.sh to ci-wait.py | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268,ENG-274 | | | | spec_ready | | | tickets/ENG-275-port-ci-wait.md |
| ENG-276 | Port checks-evidence.sh to checks-evidence.py | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268,ENG-274,ENG-275 | | | | spec_ready | | | tickets/ENG-276-port-checks-evidence.md |
| ENG-277 | Port merge-message.sh to merge-message.py | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268,ENG-270 | | | | spec_ready | | | tickets/ENG-277-port-merge-message.md |
| ENG-278 | Port stale-body.sh to stale-body.py with a state-machine model | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268,ENG-270 | | | | spec_ready | | | tickets/ENG-278-port-stale-body.md |
| ENG-279 | Port pr.sh to pr.py behind a total state-machine model | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268,ENG-270,ENG-273,ENG-278 | | | | spec_ready | | | tickets/ENG-279-port-pr.md |
| ENG-280 | Port merge.sh to merge.py | M7 | M7.1,M7.2,M7.6 | scripts | high | ENG-264,ENG-266,ENG-268,ENG-277 | | | | spec_ready | | | tickets/ENG-280-port-merge.md |
| ENG-281 | Port push.sh to push.py | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268 | | | | spec_ready | | | tickets/ENG-281-port-push.md |
| ENG-283 | Port checkout.sh to checkout.py | M7 | M7.1,M7.2,M7.6 | scripts | high | ENG-264,ENG-266,ENG-268,ENG-269,ENG-273,ENG-281,ENG-282 | | | | spec_ready | | | tickets/ENG-283-port-checkout.md |
| ENG-284 | Port rebase.sh to rebase.py | M7 | M7.1,M7.2,M7.6 | scripts | high | ENG-264,ENG-266,ENG-268,ENG-273,ENG-281,ENG-283 | | | | spec_ready | | | tickets/ENG-284-port-rebase.md |
| ENG-285 | Port babysit-start.sh to babysit-start.py | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268,ENG-273 | | | | spec_ready | | | tickets/ENG-285-port-babysit-start.md |
| ENG-286 | Port scripts/locate.sh to locate.py with a state-machine model | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268,ENG-269 | | | | spec_ready | | | tickets/ENG-286-port-locate.md |
| ENG-287 | Port run.sh to run-command.py | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268,ENG-286 | | | | spec_ready | | | tickets/ENG-287-port-run-command.md |
| ENG-288 | Port serve.sh to serve.py with its state-machine model | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268,ENG-287 | | | | needs_spec | | | tickets/ENG-288-port-serve.md |
| ENG-289 | Port lock.sh to lock.py | M7 | M7.1,M7.2,M7.6 | scripts | high | ENG-264,ENG-266,ENG-268,ENG-269 | | | | needs_spec | | | tickets/ENG-289-port-lock.md |
| ENG-307 | Add the total state-machine model and model test for drive-loop.sh | M7 | M7.6 | scripts | standard | ENG-264,ENG-266,ENG-267 | | | | spec_ready | | | tickets/ENG-307-drive-loop-model.md |
| ENG-290 | Port agent-phase.sh to agent-phase.py | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268,ENG-289 | | | | needs_spec | | | tickets/ENG-290-port-agent-phase.md |
| ENG-291 | Port pass-context to Python | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268 | | eng-291-port-pass-context | b623b680fdb73981e3641f8f310e2ea4364d218c | tested | | | tickets/ENG-291-port-pass-context.md |
| ENG-292 | Port agent-cap-guard to Python | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268,ENG-271,ENG-291 | | | | spec_ready | | | tickets/ENG-292-port-agent-cap-guard.md |
| ENG-293 | Port discovery.sh to discovery.py | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268,ENG-269 | | | | spec_ready | | | tickets/ENG-293-port-discovery.md |
| ENG-294 | Port upgrade-plan.sh to upgrade-plan.py | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268,ENG-269,ENG-272,ENG-289 | | | | spec_ready | | | tickets/ENG-294-port-upgrade-plan.md |
| ENG-295 | Port init-state.sh to init-state.py | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268,ENG-269 | | | | spec_ready | | | tickets/ENG-295-port-init-state.md |
| ENG-296 | Port migrate-state.sh to migrate-state.py behind a total state-machine model | M7 | M7.1,M7.2,M7.6 | scripts | high | ENG-264,ENG-266,ENG-268,ENG-269 | | | | needs_spec | | | tickets/ENG-296-port-migrate-state.md |
| ENG-297 | Port migration-check.sh to migration-check.py and fail new `.sh` migrations | M7 | M7.1,M7.2,M7.5,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268,ENG-272 | | | | spec_ready | | | tickets/ENG-297-port-migration-check.md |
| ENG-298 | Port test-parallel.sh to test-parallel.py | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268 | | eng-298-port-test-parallel | ba692edb83ae5fd9e29bbc960575a9daeed7c435 | needs_review | 1 | | tickets/ENG-298-port-test-parallel.md |
| ENG-299 | Port batch-risk.sh to batch-risk.py | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268 | | | | spec_ready | | | tickets/ENG-299-port-batch-risk.md |
| ENG-300 | Port simplify-proof.sh to simplify-proof.py | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268,ENG-299 | | | | spec_ready | | | tickets/ENG-300-port-simplify-proof.md |
| ENG-301 | Port decided.sh to decided.py with a state-machine model | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268 | | eng-301-port-decided | dd35144d07fddd3964b0f1d324eddbe3eafe39fb | tested | | | tickets/ENG-301-port-decided.md |
| ENG-302 | Port fold-knowledge.sh to fold-knowledge.py | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268 | | | | spec_ready | | | tickets/ENG-302-port-fold-knowledge.md |
| ENG-303 | Port mutation-items to Python | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268,ENG-271,ENG-288 | | | | spec_ready | | | tickets/ENG-303-port-mutation-items.md |
| ENG-304 | Port pull-main.sh to pull-main.py | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268,ENG-269 | | | | needs_spec | | | tickets/ENG-304-port-pull-main.md |
| ENG-305 | Port question-bot.sh to question-bot.py, with its model and the systemd unit rewrite | M7 | M7.1,M7.2,M7.6 | scripts | high | ENG-264,ENG-266,ENG-268 | | | | spec_ready | | | tickets/ENG-305-port-question-bot.md |
| ENG-306 | Port retro-gather to Python | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268,ENG-271 | | | | spec_ready | | | tickets/ENG-306-port-retro-gather.md |
| ENG-308 | CI lint covers ported Python scripts and only the frozen shell migrations | M7 | M7.4 | scripts | standard | ENG-264,ENG-266,ENG-268,ENG-269,ENG-270,ENG-271,ENG-272,ENG-273,ENG-274,ENG-275,ENG-276,ENG-277,ENG-278,ENG-279,ENG-280,ENG-281,ENG-283,ENG-284,ENG-285,ENG-286,ENG-287,ENG-288,ENG-289,ENG-290,ENG-291,ENG-292,ENG-293,ENG-294,ENG-295,ENG-296,ENG-297,ENG-298,ENG-299,ENG-300,ENG-301,ENG-302,ENG-303,ENG-304,ENG-305,ENG-306 | | | | spec_ready | | | tickets/ENG-308-ci-lint-python.md |
| ENG-309 | Port drive-loop.sh to drive-loop.py (the last port) | M7 | M7.1,M7.2,M7.6 | scripts | high | ENG-264,ENG-265,ENG-266,ENG-267,ENG-268,ENG-269,ENG-270,ENG-271,ENG-289,ENG-290,ENG-291,ENG-292,ENG-293,ENG-307,ENG-308 | | | | spec_ready | | | tickets/ENG-309-port-drive-loop.md |
| ENG-310 | Migration 021 prunes stale `.sh` allow rules; `allow --prune` | M7 | M7.3 | migrations | standard | ENG-309,ENG-267,ENG-268,ENG-297 | | | | spec_ready | | | tickets/ENG-310-migration-021-prune.md |
| ENG-312 | Document code-repo resolution rules and failure exit | none | none | | low | | | eng-312-document-code-repo-resolution | 7bb3533a4ecbf4cb9b2dea4503c067a639ae53f7 | tested | | | tickets/ENG-312-document-code-repo-resolution.md |

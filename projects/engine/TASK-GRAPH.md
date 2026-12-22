# code-factory engine: Task graph

Structured rows only. Narrative lives in the ticket file.

Statuses: `draft` → `spec_ready` → `ready` → `in_progress` → `needs_review` → `reviewed` → `tested`
→ `in_review` → `awaiting_merge` → `integrated`. Side states: `needs_spec`, `rework`, `bounced`,
`blocked`, `superseded`, `discarded`.

| id | title | milestone | criteria | component | risk | dependsOn | relatesTo | branch | branchTip | status | reworkCount | pr | ticket |
|----|-------|-----------|----------|-----------|------|-----------|-----------|--------|-----------|--------|-------------|----|--------|
| ENG-258 | Lower MANAGE_LIMIT to 120000 | M6 | M6.1,M6.5 | | standard | ENG-246,ENG-247,ENG-248,ENG-249,ENG-250,ENG-251,ENG-252,ENG-253,ENG-254,ENG-255,ENG-256,ENG-257 | | | | discarded | | | tickets/ENG-258-lower-manage-limit-to-120000.md |
| ENG-264 | Model checker: modelcheck.py, fixture impl and old_scripts, CI full history | M7 | M7.6 | scripts | standard | | | | | draft | | | tickets/ENG-264-model-checker.md |
| ENG-265 | scripts/plugin.py script_cmd and every Python, bot, and hook caller through it | M7 | M7.1,M7.2 | scripts | high | | | | | draft | | | tickets/ENG-265-script-resolver.md |
| ENG-282 | checkout state machine model and model test on the live checkout.sh | M7 | M7.6 | scripts | standard | ENG-264 | | | | draft | | | tickets/ENG-282-checkout-model.md |
| ENG-266 | drive-loop plugin-updated end, per-pass guard hooks, per-call lock resolution | M7 | M7.2 | scripts | high | ENG-265 | | | | draft | | | tickets/ENG-266-drive-loop-plugin-updated.md |
| ENG-267 | Port allow.sh to allow.py with both rule forms; resolvers in migrations 001 and 005 | M7 | M7.1,M7.2,M7.3 | scripts | high | ENG-264,ENG-265,ENG-266 | | | | draft | | | tickets/ENG-267-allow-py.md |
| ENG-268 | Migration 020 installs the python allow rules; upgrade runs `.py` migrations | M7 | M7.3 | migrations | high | ENG-267 | | | | draft | | | tickets/ENG-268-migration-020.md |
| ENG-269 | Port code-repo.sh to code-repo.py | M7 | M7.1,M7.2,M7.6 | scripts | high | ENG-264,ENG-266,ENG-268 | | | | draft | | | tickets/ENG-269-port-code-repo.md |
| ENG-270 | Retire the next.sh and design-ahead.sh wrappers | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268 | | | | draft | | | tickets/ENG-270-retire-wrappers.md |
| ENG-271 | Port agent-foreground-guard, tree-record, and pr-comments to Python | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268 | | | | draft | | | tickets/ENG-271-port-small-three.md |
| ENG-272 | Port state-version.sh to state-version.py | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268 | | | | draft | | | tickets/ENG-272-port-state-version.md |
| ENG-273 | Port graph.sh to graph.py with a state machine model | M7 | M7.1,M7.2,M7.6 | scripts | high | ENG-264,ENG-266,ENG-268 | | | | draft | | | tickets/ENG-273-port-graph.md |
| ENG-274 | Port required-checks.sh to required-checks.py | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268 | | | | draft | | | tickets/ENG-274-port-required-checks.md |
| ENG-275 | Port ci-wait.sh to ci-wait.py | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268,ENG-274 | | | | draft | | | tickets/ENG-275-port-ci-wait.md |
| ENG-276 | Port checks-evidence.sh to checks-evidence.py | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268,ENG-274,ENG-275 | | | | draft | | | tickets/ENG-276-port-checks-evidence.md |
| ENG-277 | Port merge-message.sh to merge-message.py | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268,ENG-270 | | | | draft | | | tickets/ENG-277-port-merge-message.md |
| ENG-278 | Port stale-body.sh to stale-body.py with a state-machine model | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268 | | | | draft | | | tickets/ENG-278-port-stale-body.md |
| ENG-279 | Port pr.sh to pr.py behind a total state-machine model | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268,ENG-270 | | | | draft | | | tickets/ENG-279-port-pr.md |
| ENG-280 | Port merge.sh to merge.py | M7 | M7.1,M7.2,M7.6 | scripts | high | ENG-264,ENG-266,ENG-268,ENG-277 | | | | draft | | | tickets/ENG-280-port-merge.md |
| ENG-281 | Port push.sh to push.py | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268 | | | | draft | | | tickets/ENG-281-port-push.md |
| ENG-283 | Port checkout.sh to checkout.py | M7 | M7.1,M7.2,M7.6 | scripts | high | ENG-264,ENG-266,ENG-268,ENG-269,ENG-273,ENG-282 | | | | draft | | | tickets/ENG-283-port-checkout.md |
| ENG-284 | Port rebase.sh to rebase.py | M7 | M7.1,M7.2,M7.6 | scripts | high | ENG-264,ENG-266,ENG-268,ENG-273,ENG-281,ENG-283 | | | | draft | | | tickets/ENG-284-port-rebase.md |
| ENG-285 | Port babysit-start.sh to babysit-start.py | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268,ENG-273 | | | | draft | | | tickets/ENG-285-port-babysit-start.md |
| ENG-286 | Port scripts/locate.sh to locate.py with a state-machine model | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268,ENG-269 | | | | draft | | | tickets/ENG-286-port-locate.md |
| ENG-287 | Port run.sh to run-command.py | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268,ENG-286 | | | | draft | | | tickets/ENG-287-port-run-command.md |
| ENG-288 | Port serve.sh to serve.py with its state-machine model | M7 | M7.1,M7.2,M7.6 | scripts | standard | ENG-264,ENG-266,ENG-268,ENG-287 | | | | draft | | | tickets/ENG-288-port-serve.md |
| ENG-289 | Port lock.sh to lock.py | M7 | M7.1,M7.2,M7.6 | scripts | high | ENG-264,ENG-266,ENG-268,ENG-269 | | | | draft | | | tickets/ENG-289-port-lock.md |
| ENG-307 | Add the total state-machine model and model test for drive-loop.sh | M7 | M7.6 | scripts | standard | ENG-264,ENG-266,ENG-267 | | | | draft | | | tickets/ENG-307-drive-loop-model.md |

# code-factory engine: Task graph

Structured rows only. Narrative lives in the ticket file.

Statuses: `draft` → `spec_ready` → `ready` → `in_progress` → `needs_review` → `reviewed` → `tested`
→ `in_review` → `awaiting_merge` → `integrated`. Side states: `needs_spec`, `rework`, `bounced`,
`blocked`, `superseded`, `discarded`.

| id | title | milestone | criteria | component | risk | dependsOn | relatesTo | branch | branchTip | status | reworkCount | pr | ticket |
|----|-------|-----------|----------|-----------|------|-----------|-----------|--------|-----------|--------|-------------|----|--------|
| ENG-150 | Gate agents write a verdict block, Required fixes, and Spec gaps | M4 | M4.2 | agents | high | ENG-151 | | eng-150-gate-verdict-block | 5035c4b61b771a5fe647f2f71792e85c4f9f8eb0 | integrated | | 230 | tickets/ENG-150-gate-agents-write-verdict-block.md |
| ENG-152 | run-pass.py fast path: prescan, launch layer, spec, implementer, review, acceptance | M4 | M4.1,M4.2,M4.3 | scripts | high | ENG-151 | | eng-152-run-pass-fast-path | ceac6525e19ba1cfeba447c20d5078fe6b03e7a8 | integrated | 2 | 212 | tickets/ENG-152-run-pass-py-fast-path-core.md |
| ENG-153 | run-pass.py Batch gate for new non-stacked batches | M4 | M4.1 | scripts | high | ENG-152 | | eng-153-run-pass-batch-gate | 7e896c57d5c9807def6255d9a6d951b0aa8eb49e | integrated | 1 | 223 | tickets/ENG-153-run-pass-py-batch-gate-new-batches.md |
| ENG-154 | drive-loop.sh runs the pass driver under passDriver script | M4 | M4.4,M4.1,M4.3 | scripts | high | ENG-150,ENG-152,ENG-153 | | eng-154-drive-loop-runs-pass-driver | cc39ba8fb63c7010838ab2dfeabc81bb63c16588 | integrated | | 242 | tickets/ENG-154-drive-loop-runs-pass-driver.md |
| ENG-155 | Manager routes the driver handoff; guide documents the driver | M4 | M4.3,M4.4 | commands | high | ENG-154 | | eng-155-manage-driver-handoff-and-guide | 17703c52538a430965007a7eda031d4872ecf82b | integrated | 1 | 252 | tickets/ENG-155-manage-driver-handoff-and-guide.md |
| ENG-160 | run-pass.py test_parallel_cap counts concurrency, not wall-clock spans | none | none | | low | ENG-153 | | eng-160-run-pass-parallel-cap-test-deterministic | 64e6712e6967264fab781d6429daabe66479899e | integrated | | 243 | tickets/ENG-160-run-pass-parallel-cap-test-deterministic.md |
| ENG-166 | rebase footer repair keeps the PR body | none | none | scripts | standard | | | eng-166-rebase-footer-keeps-pr-body | ab86c279e7ea99d1da01dd77db6b5389a2ad6bb8 | integrated | 2 | 229 | tickets/ENG-166-rebase-footer-keeps-pr-body.md |
| ENG-167 | Rebased PR restarts babysitting | none | none | commands | high | ENG-166 | | eng-167-rebased-pr-restarts-babysitting | d5d9078dbecb1a56f77c7f930ebc6fe7404a5a5f | integrated | 0 | 244 | tickets/ENG-167-rebased-pr-restarts-babysitting.md |
| ENG-170 | Acceptance tests leak question-bot wrappers | none | none | | low | | | eng-170-acceptance-leaks-bot-wrappers | adfd4e84256f4b1f5c7c8d674d1d3e76024fe19f | integrated | | 233 | tickets/ENG-170-acceptance-leaks-bot-wrappers.md |
| ENG-173 | Document acceptance harness teardown rule | none | none | | low | ENG-170 | | eng-173-document-acceptance-teardown-rule | 818db06b9b8ac09d4759d7e898d8a919c6e0ff75 | integrated | | 245 | tickets/ENG-173-document-acceptance-teardown-rule.md |
| ENG-172 | Parallelize the retro gather in a script | none | none | | high | | | eng-172-retro-gather-script | 44b8169848bee5b68a578f001e7d033deab4c632 | integrated | 1 | 239 | tickets/ENG-172-retro-gather-script.md |
| ENG-171 | Merge pass retries open PRs that qualify | none | none | | high | | | eng-171-merge-pass-retries-open-prs | cf935dcb6a5d1e9382383cb364e7ba41cd656711 | in_review | | 238 | tickets/ENG-171-merge-pass-retries-open-prs.md |
| ENG-179 | Ticket agent: doc-comment search and failing-case rule | none | none | | standard | | | eng-179-ticket-agent-doc-search-and-test-case | cca24308822e4b21af0390059358f0d695867b81 | in_review | | 249 | tickets/ENG-179-ticket-agent-doc-search-and-test-case.md |
| ENG-176 | Discovery record stamps the scanned base SHA | none | none | | standard | | | eng-176-discovery-record-scanned-sha | 93649db59c3aa1b36c79df48eea848290e655d42 | in_review | | 250 | tickets/ENG-176-discovery-record-scanned-sha.md |
| ENG-177 | Shard acceptance suite in CI and cancel superseded runs | none | none | | standard | | | eng-177-cut-ci-time | 70d08151970fc6a0000848254f138bec40279ce1 | in_review | | 257 | tickets/ENG-177-cut-ci-time.md |
| ENG-175 | Board items carry Decided so far lines | none | none | | standard | | | eng-175-board-decided-so-far | 42ce9bbccff047a0c9b8b0ba27ce3e1c94264fdf | in_review | 1 | 251 | tickets/ENG-175-board-decided-so-far.md |
| ENG-178 | Drive resumes after an interactive manager releases | none | none | | high | | | eng-178-drive-resume-after-interactive | 96c171088ac30ecc60a1a0fa6e1d9971a0e52c23 | in_review | 1 | 265 | tickets/ENG-178-drive-resume-after-interactive.md |
| ENG-181 | requireChecks must not pass a workflow that never ran | none | none | scripts | high | | | eng-181-requirechecks-unrun-workflow | 534ed38228cdea411540c3a8d1f103e9a8e00a0c | in_review | 1 | 253 | tickets/ENG-181-requirechecks-unrun-workflow.md |
| ENG-180 | Board follow-up posts in the same Discord thread | none | none | bot | high | | | eng-180-board-followup-same-thread | 2d5781f185c7b13c24779a302a592b7adafd5ba4 | in_review | 3 | 258 | tickets/ENG-180-board-followup-same-thread.md |
| ENG-183 | Allow rules single source | none | none | | standard | | | eng-183-allow-rules-single-source | d3296c27a8814ce5f51ebaacf15796142add25e1 | in_review | | 256 | tickets/ENG-183-allow-rules-single-source.md |
| ENG-184 | Rebase above a hand-merged PR | none | none | | standard | | | eng-184-rebase-above-hand-merged-pr | 7d5c8ed72377e882510f305a288e2695293957a1 | in_review | 1 | 255 | tickets/ENG-184-rebase-above-hand-merged-pr.md |
| ENG-185 | Standalone PR base check | none | none | | standard | | | eng-185-standalone-pr-base-check | 163485c005b3b6916cfbd19e638ef4447df119ca | in_review | | 254 | tickets/ENG-185-standalone-pr-base-check.md |
| ENG-186 | Enforce the context cap with an Agent PreToolUse hook | none | none | | standard | | | eng-186-enforce-context-cap-with-agent-hook | e5ac205e615f2d29036261ec6d518a7cd0c2b5a1 | needs_spec | | | tickets/ENG-186-enforce-context-cap-with-agent-hook.md |
| ENG-187 | Deny background agent launches in a drive pass | none | none | | standard | ENG-186 | | | | spec_ready | | | tickets/ENG-187-deny-background-agent-launches-in-drive-pass.md |
| ENG-188 | Document the script pass driver in the guide | none | none | | low | | | eng-188-guide-document-pass-driver-script | b00bdeac81f82485321c44afb5b3567bee917d2c | in_review | | 266 | tickets/ENG-188-guide-document-pass-driver-script.md |
| ENG-190 | Babysit GREEN re-judged under requiredChecks; init names workflow by path | none | none | | high | ENG-181 | | | | spec_ready | | | tickets/ENG-190-babysit-green-skipped-required-check.md |
| ENG-191 | take_request crash keeps the request; dotted test selection | none | none | | high | ENG-178 | | | | spec_ready | | | tickets/ENG-191-take-request-crash-keeps-request.md |
| ENG-192 | Tie mutation record to test-file state | none | none | | standard | | | eng-192-tie-mutation-record-to-test-file-state | acc927eed8579a7ca6254b53719e85f29c0bba6a | integrated | 1 | 269 | tickets/ENG-192-tie-mutation-record-to-test-file-state.md |
| ENG-193 | No env-var skips in acceptance specs | none | none | | standard | | | eng-193-no-env-skip-in-acceptance-specs | 448a7a0a2684ddcd0367e04a84b3758a8bfe49dd | needs_spec | | | tickets/ENG-193-no-env-skip-in-acceptance-specs.md |
| ENG-194 | Lint sibling-overlap warning | none | none | | standard | | | eng-194-lint-sibling-overlap-warning | 3e68ca47f7a8fb7b9a3977082bf047751efffc74 | integrated | | 270 | tickets/ENG-194-lint-sibling-overlap-warning.md |
| ENG-195 | Retro due check by sha, not date | none | none | | high | | | | | needs_spec | | | tickets/ENG-195-retro-due-check.md |
| ENG-196 | Chore tag follows the Chore test | none | none | | standard | | | eng-196-chore-tag-follows-chore-test | 4c0a606a3888c5c40458cbfce97679f0eddb8e20 | in_review | | 267 | tickets/ENG-196-chore-tag-follows-chore-test.md |
| ENG-197 | Migration number check in CI | none | none | | standard | | | eng-197-migration-number-check | 9115f80356dff3c2bf73029762062fc6adebc9b9 | in_review | 1 | 268 | tickets/ENG-197-migration-number-check.md |
| ENG-198 | Resolve conflicting base-behind standalone PRs | none | none | | standard | ENG-184 | | | | needs_spec | | | tickets/ENG-198-standalone-behind-conflict-resolve.md |
| ENG-199 | Make a new standalone or docs ticket depend on every open task or PR that touches the same file | none | none | | standard | ENG-194 | | | | spec_ready | | | tickets/ENG-199-ticket-stage-file-overlap-depends-on.md |
| ENG-200 | Make ticket-lint report an unreadable argument instead of crashing with a traceback | none | none | | standard | ENG-194 | | | | spec_ready | | | tickets/ENG-200-lint-bad-path-argument.md |
| ENG-201 | Pass --graph to the post-ticket and post-rework lint calls in run-pass.py | none | none | | standard | ENG-194 | | | | spec_ready | | | tickets/ENG-201-run-pass-lint-graph.md |
| ENG-202 | Make the migration number check reject a 000 migration | none | none | | standard | ENG-197 | | | | spec_ready | | | tickets/ENG-202-migration-check-rejects-000.md |

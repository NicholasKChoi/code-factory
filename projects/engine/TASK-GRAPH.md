# code-factory engine: Task graph

Structured rows only. Narrative lives in the ticket file.

Statuses: `draft` → `spec_ready` → `ready` → `in_progress` → `needs_review` → `reviewed` → `tested`
→ `in_review` → `awaiting_merge` → `integrated`. Side states: `needs_spec`, `rework`, `bounced`,
`blocked`, `superseded`, `discarded`.

| id | title | milestone | criteria | component | risk | dependsOn | relatesTo | branch | branchTip | status | reworkCount | pr | ticket |
|----|-------|-----------|----------|-----------|------|-----------|-----------|--------|-----------|--------|-------------|----|--------|
| ENG-150 | Gate agents write a verdict block, Required fixes, and Spec gaps | M4 | M4.2 | agents | high | ENG-151 | | eng-150-gate-verdict-block | 5035c4b61b771a5fe647f2f71792e85c4f9f8eb0 | in_review | | 230 | tickets/ENG-150-gate-agents-write-verdict-block.md |
| ENG-151 | verdict.py parses a report's verdict block and sections | M4 | M4.2 | scripts | standard | | | eng-151-verdict-py | 30fef3ef21bb7e6a67750e956ce19b9515f4a9cc | integrated | 2 | 211 | tickets/ENG-151-verdict-py-parses-report-verdicts.md |
| ENG-152 | run-pass.py fast path: prescan, launch layer, spec, implementer, review, acceptance | M4 | M4.1,M4.2,M4.3 | scripts | high | ENG-151 | | eng-152-run-pass-fast-path | ceac6525e19ba1cfeba447c20d5078fe6b03e7a8 | integrated | 2 | 212 | tickets/ENG-152-run-pass-py-fast-path-core.md |
| ENG-153 | run-pass.py Batch gate for new non-stacked batches | M4 | M4.1 | scripts | high | ENG-152 | | eng-153-run-pass-batch-gate | 7e896c57d5c9807def6255d9a6d951b0aa8eb49e | in_review | 1 | 223 | tickets/ENG-153-run-pass-py-batch-gate-new-batches.md |
| ENG-154 | drive-loop.sh runs the pass driver under passDriver script | M4 | M4.4,M4.1,M4.3 | scripts | high | ENG-150,ENG-152,ENG-153 | | | | spec_ready | | | tickets/ENG-154-drive-loop-runs-pass-driver.md |
| ENG-155 | Manager routes the driver handoff; guide documents the driver | M4 | M4.3,M4.4 | commands | high | ENG-154 | | | | spec_ready | | | tickets/ENG-155-manage-driver-handoff-and-guide.md |
| ENG-159 | run-pass.py take_lock owner never a session id | none | none | | low | ENG-152 | | eng-159-run-pass-lock-owner | e7f6a780a26a46f8476569a9c5d7479fa7aa9e6b | awaiting_merge | 1 | 226 | tickets/ENG-159-run-pass-take-lock-owner.md |
| ENG-160 | run-pass.py test_parallel_cap counts concurrency, not wall-clock spans | none | none | | low | ENG-153 | | | | spec_ready | | | tickets/ENG-160-run-pass-parallel-cap-test-deterministic.md |
| ENG-164 | Scratch files get a per-agent subdirectory | none | none | | low | | | eng-164-scratch-subdir-per-agent | 34fcdb8cf0c34b60d5e1f247caca9a749c588f82 | in_review | | 224 | tickets/ENG-164-scratch-file-per-agent-subdir.md |
| ENG-162 | mutation-items.sh: one mutation row per test item | none | none | | standard | | | eng-162-mutation-items-script | 5ac258559de69060eab909b9aaa4700c294c1694 | integrated | 2 | 227 | tickets/ENG-162-mutation-items-script.md |
| ENG-163 | ticket-lint: review-only criteria warning | none | none | | standard | | | eng-163-lint-review-only-criteria | a0f3cbcccebaaa1d92217f55211fe3c10e34cec4 | integrated | | 225 | tickets/ENG-163-ticket-lint-review-only-criteria.md |
| ENG-165 | Chore type mismatch rule in ticket and spec-gate | none | none | | standard | | | eng-165-chore-type-mismatch | 7ccb92aac4cf6b9996c75d4e5c40271d64086ce8 | integrated | | 228 | tickets/ENG-165-chore-type-mismatch.md |
| ENG-166 | rebase footer repair keeps the PR body | none | none | scripts | standard | | | eng-166-rebase-footer-keeps-pr-body | ab86c279e7ea99d1da01dd77db6b5389a2ad6bb8 | in_review | 2 | 229 | tickets/ENG-166-rebase-footer-keeps-pr-body.md |
| ENG-167 | Rebased PR restarts babysitting | none | none | commands | high | ENG-166 | | | | spec_ready | | | tickets/ENG-167-rebased-pr-restarts-babysitting.md |
| ENG-168 | Quote the ticket-lint.py calls in manage.md | none | none | | low | | | eng-168-respec-ticket-lint-call-shape | eae9103dea489198cd0d73cf090e6cca7191d492 | integrated | | 231 | tickets/ENG-168-respec-ticket-lint-call-shape.md |
| ENG-169 | run-pass.py run log name: seconds, no-clobber, _NN suffix | none | none | | low | | | eng-169-run-pass-log-name | b1724b729698840324b4eedffc43711c5736708c | integrated | | 232 | tickets/ENG-169-run-pass-log-name.md |
| ENG-170 | Acceptance tests leak question-bot wrappers | none | none | | low | | | eng-170-acceptance-leaks-bot-wrappers | adfd4e84256f4b1f5c7c8d674d1d3e76024fe19f | in_review | | 233 | tickets/ENG-170-acceptance-leaks-bot-wrappers.md |
| ENG-173 | Document acceptance harness teardown rule | none | none | | low | ENG-170 | | | | spec_ready | | | tickets/ENG-173-document-acceptance-teardown-rule.md |
| ENG-172 | Parallelize the retro gather in a script | none | none | | high | | | eng-172-retro-gather-script | 44b8169848bee5b68a578f001e7d033deab4c632 | in_review | 1 | 239 | tickets/ENG-172-retro-gather-script.md |
| ENG-171 | Merge pass retries open PRs that qualify | none | none | | high | | | eng-171-merge-pass-retries-open-prs | cf935dcb6a5d1e9382383cb364e7ba41cd656711 | in_review | | 238 | tickets/ENG-171-merge-pass-retries-open-prs.md |

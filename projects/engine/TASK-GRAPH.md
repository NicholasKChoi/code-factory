# code-factory engine: Task graph

Structured rows only. Narrative lives in the ticket file.

Statuses: `draft` → `spec_ready` → `ready` → `in_progress` → `needs_review` → `reviewed` → `tested`
→ `in_review` → `awaiting_merge` → `integrated`. Side states: `needs_spec`, `rework`, `bounced`,
`blocked`, `superseded`, `discarded`.

| id | title | milestone | criteria | component | risk | dependsOn | relatesTo | branch | branchTip | status | reworkCount | pr | ticket |
|----|-------|-----------|----------|-----------|------|-----------|-----------|--------|-----------|--------|-------------|----|--------|
| ENG-150 | Gate agents write a verdict block, Required fixes, and Spec gaps | M4 | M4.2 | agents | high | ENG-151 | | eng-150-gate-verdict-block | ca85b97a920f7ff63f3e5133529fbb2a55bf9293 | needs_review | | | tickets/ENG-150-gate-agents-write-verdict-block.md |
| ENG-151 | verdict.py parses a report's verdict block and sections | M4 | M4.2 | scripts | standard | | | eng-151-verdict-py | 30fef3ef21bb7e6a67750e956ce19b9515f4a9cc | integrated | 2 | 211 | tickets/ENG-151-verdict-py-parses-report-verdicts.md |
| ENG-152 | run-pass.py fast path: prescan, launch layer, spec, implementer, review, acceptance | M4 | M4.1,M4.2,M4.3 | scripts | high | ENG-151 | | eng-152-run-pass-fast-path | ceac6525e19ba1cfeba447c20d5078fe6b03e7a8 | integrated | 2 | 212 | tickets/ENG-152-run-pass-py-fast-path-core.md |
| ENG-153 | run-pass.py Batch gate for new non-stacked batches | M4 | M4.1 | scripts | high | ENG-152 | | eng-153-run-pass-batch-gate | 7e896c57d5c9807def6255d9a6d951b0aa8eb49e | in_review | 1 | 223 | tickets/ENG-153-run-pass-py-batch-gate-new-batches.md |
| ENG-154 | drive-loop.sh runs the pass driver under passDriver script | M4 | M4.4,M4.1,M4.3 | scripts | high | ENG-150,ENG-152,ENG-153 | | | | spec_ready | | | tickets/ENG-154-drive-loop-runs-pass-driver.md |
| ENG-155 | Manager routes the driver handoff; guide documents the driver | M4 | M4.3,M4.4 | commands | high | ENG-154 | | | | spec_ready | | | tickets/ENG-155-manage-driver-handoff-and-guide.md |
| ENG-159 | run-pass.py take_lock owner never a session id | none | none | | low | ENG-152 | | eng-159-run-pass-lock-owner | 9938409c066e63149378f48ced737186de7702a5 | needs_review | | | tickets/ENG-159-run-pass-take-lock-owner.md |
| ENG-160 | run-pass.py test_parallel_cap counts concurrency, not wall-clock spans | none | none | | low | ENG-153 | | | | spec_ready | | | tickets/ENG-160-run-pass-parallel-cap-test-deterministic.md |
| ENG-164 | Scratch files get a per-agent subdirectory | none | none | | low | | | eng-164-scratch-subdir-per-agent | 34fcdb8cf0c34b60d5e1f247caca9a749c588f82 | tested | | | tickets/ENG-164-scratch-file-per-agent-subdir.md |
| ENG-162 | mutation-items.sh: one mutation row per test item | none | none | | standard | | | eng-162-mutation-items-script | 1a2c7099907024ab58db825ab018a1a929ddecc1 | needs_review | | | tickets/ENG-162-mutation-items-script.md |
| ENG-163 | ticket-lint: review-only criteria warning | none | none | | standard | | | eng-163-lint-review-only-criteria | 88c4da72ca9cd9ba7f80795559ced72ea8027bd4 | needs_review | | | tickets/ENG-163-ticket-lint-review-only-criteria.md |
| ENG-165 | Chore type mismatch rule in ticket and spec-gate | none | none | | standard | | | eng-165-chore-type-mismatch | 86430194ded99c11c2dbc1f8e26c4a3ea2afe407 | needs_review | | | tickets/ENG-165-chore-type-mismatch.md |

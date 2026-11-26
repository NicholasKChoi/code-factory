# Simplify pass ENG-151..ENG-152

- eng-151-verdict-py: trim SKIPPED per instruction. Tip 30fef3ef21bb7e6a67750e956ce19b9515f4a9cc.
- eng-152-run-pass-fast-path: fork point 980135cb77f3d1092f6657a9fe1b6e0db80d04c3; checkout.sh fetch ok; `rebase --onto` succeeded (3 commits replayed, tip 9a764cd6). Then /simplify (4 agents), trim committed.

Fixed: removed duplicated CHANGELOG entries left by the rebase (kept one run-pass and one verdict entry); removed the `fenced_flags` wrapper (calls `verdict.fence_map`); dropped the `open_fixes` copy; `lru_cache` on `frontmatter_model`.
Skipped (behavior change or larger than the diff warrants): shared limit-reset/lock-renew/frontmatter helpers, plan()/launch-dict refactor, parallel lint/prescan, graph read caching.
Unit tests: tests/acceptance/test_run_pass.py 66 OK.

simplify-proof: eng-152-run-pass-fast-path skill "/simplify → 4 cleanup agents in parallel → apply the fixes"

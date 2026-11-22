# Simplify report: batch-ENG-135-ENG-135

Ran /simplify (3 review agents: reuse, simplification, efficiency+altitude) on eng-135-loop-start-discovery-drained.

Applied (commit 6422fb34f7d87e578709ce5bab6465a097362f50, scripts/next.sh): `movers()` computed once; backlog loop tests `startswith("- ")` once. bash -n, shellcheck, and tests/acceptance/test_next.py (42 tests) pass.

Skipped (larger refactors or judgment calls, behavior-neutral): shared log helper for discover_at_start and pass body in drive-loop.sh; flattening discover_at_start; dedicated --no-discover flag instead of CODE_FACTORY_DRIVE_PASS; test helper dedup (pick/lean, scanner_on/discovery_off, flock-free asserts); header comment trims in drive-loop.sh.

simplify-proof: eng-135-loop-start-discovery-drained commit 6422fb34f7d87e578709ce5bab6465a097362f50

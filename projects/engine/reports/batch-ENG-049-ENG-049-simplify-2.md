# Simplify ENG-049 pass 2

Loaded common.md, styleSources and LESSONS.md (one entry, scripts/migrations paths, fail-closed destructive checks; checks-evidence.sh is read-only and already fails closed on gh errors).

Reviewed scripts/checks-evidence.sh, allow.sh, manage.md, retro.md, guide.md, CHANGELOG. No reuse, efficiency, or comment-bar trim found worth making: the script header is its usage contract, and the repeated points in manage.md each sit at a distinct decision point.

Tests: bash -n and shellcheck -S warning clean; bot/tests 71 OK (18 skipped); acceptance test_checks_evidence 7 OK.

Result: no change. Tip stays aad37f4. Nothing pushed.

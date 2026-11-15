# Discovery: standalone, 2026-11-15

Window: 725e270f..origin/main (9caa17e). Last run marks: ci=none, issue=28, alerts=none.

## Checked
- CI on main: last 30 runs listed, the ones returned (10) all `success`, including 9caa17e. No failures, no flakes.
- Issues: open #29 (/drive) and #39 (/status), both filed by the owner this session as proposals; already filed, not new discovery.
- Dependabot: alerts disabled (403). Dependencies: no package manifest to check.
- New debt: no TODO/FIXME/HACK/XXX added in the window (two grep hits are `mktemp ... XXXXXX` templates in scripts/checkout.sh).
- Overlap with BACKLOG.md: the babysitter `git add -A` (agents/babysitter.md:43), the stale REPO.md CI behavior line (REPO.md:115 vs .github/workflows/ci.yml), the missing `GIT_TERMINAL_PROMPT=0` in checkout.sh `fetch_origin`, and the `gh pr edit` fallback are all still true and already in BACKLOG.md.
- Observation (not an item): BACKLOG says `die_legacy` names a `convert` subcommand that does not exist; `checkout.sh convert` now exists (migration 005), so that backlog line is stale and can be dropped.
- Lint drift: not run; the lint command is only `bash -n`/py_compile, no new warnings expected from merged scripts.

## Items
None.

## Watermarks
ci=43759391792 issue=39 alerts=none

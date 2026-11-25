# Discovery: standalone, 2026-11-24 (run 1)

Window: d9b8722..169e3fd (origin/main). Last marks: alerts=none, ci=45109125060, issue=188.

## Checked

- CI on main after run 45109125060: three runs (6cc78f0, 3f121d0, 169e3fd), all success. No item.
- Issues: `discovery.sh uncovered` (watermark 188) printed 209 only. One item below.
- Dependabot alerts: API returns 403 (alerts disabled for the repo). Skipped. No outdated check run (no package manifest the stack check applies to).
- New debt: no added TODO/FIXME/HACK/XXX lines in the window.
- Lint drift: ran `commands.lint` in scratch `discovery-lint` at origin/main; exit 0, no warnings. Scratch removed.

## Items

1. GitHub issue #209: drive-loop.sh passes fail from a sandboxed session; allow.sh should add the API host (and other pass hosts) to the sandbox network allowlist
   - Evidence: issue #209 has a drive log with ERR_PROXY_TUNNEL on every pass, and a verified cause (the sandbox allowlist lacks api.anthropic.com, so the proxy answers CONNECT with 403). The repro is a Bash-tool launch of `scripts/drive-loop.sh` from a sandboxed session.
   - Pipeline: standalone bug. Priority: medium. Confidence: standard.
   - Judgment: the fix is a bounded change to `scripts/allow.sh` (write the hosts into the settings file it already writes) plus an up-front probe in `drive-loop.sh` and a doc line in init.md/docs/guide.md. The host set beyond api.anthropic.com is unverified, and the ask adds behavior, so the owner may want it as a milestone-sized design instead. Not `high` because of that.
   - Why it matters: the loop cannot run from inside Claude Code's sandbox, and it burns two failed passes with a misleading "check its credentials" error.

## Watermarks

alerts=none, ci=45345324398, issue=209

# Discovery: standalone, 2026-11-17

Window: `b61eace..origin/main` (10 commits, tip e2dc6b1). Watermarks in: alerts=none, ci=43968038735, issue=115.

## Checked

- CI on main: 30 runs listed, all `success`, including the 10 newer than ci=43968038735 (newest 44121582157). No failure, no flake. New ci watermark: 44121582157.
- Issues: 22 open. Above issue=115 only #125. Older open issues (#29 to #87) were reported in earlier runs or are covered by tickets or BACKLOG; not re-reported. #125 is not covered by BACKLOG.md, any TASK-GRAPH row, or QUESTIONS.md.
- Dependabot alerts: 403 (disabled for the repo). Skipped. No package manifest, so no outdated check.
- New debt: no TODO/FIXME/HACK/XXX lines added in the window.
- Lint drift: skipped. Lint has no new warnings possible to attribute since the last SHA without a scratch checkout; CI lint passed on every run in the window.

## Items

1. Question bot can run stale code: pull before it starts, restart it after a pull that moves HEAD (GitHub #125). Pipeline: standalone chore. Priority: standard. Confidence: standard.
   Evidence: `scripts/question-bot.sh` `install_service` writes a unit with only `ExecStart=... question-bot.sh run` and `Restart=always`; no `ExecStartPre` pull and no restart hook. Nothing in the repo (`scripts`, `commands`, `agents`, `bot`) mentions the pull timer or `try-restart`, so the pull service lives outside the repo (owner's machine). The issue's 2026-11-17 timeline shows the bot started 07:55:41 and a fast-forward pull landed 34 s later, leaving boot drive passes (#99) unrun until a manual restart.
   Why: bot fixes on main do not take effect until a manual restart. Judgment left: the fix has two parts (unit `ExecStartPre` in the repo; restart-after-pull lives in the owner's pull service), and the owner may want only the in-repo part, or a SHA log line at startup.

## Watermarks

alerts=none
ci=44121582157
issue=125

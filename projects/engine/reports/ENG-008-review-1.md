# ENG-008 review 1

Verdict: APPROVE. Tip b26a5fbeea2a41d65f419bc5cd3dece8e2c3ef00.

Note: local `main` is behind `origin/main`, so `git diff main...HEAD` also shows ENG-005/006/other merged work. The branch's own commit (b26a5fb) and `git diff origin/main b26a5fb` touch only CHANGELOG.md, README.md, commands/manage.md, docs/guide.md.

## Blocking findings
None.

## Acceptance criteria
- README and guide Quick start name `/code-factory:managers` and "which managers run now, on any repo": pass (managers.md description; `lock.sh status` with no argument lists all projects).
- Guide subsection names managers command, footer label, `hooks/register.ts`: pass.
  - (a) one manager per project, lease lock, six subcommands named: pass (lock.sh header; manage.md Manager lock).
  - (b) row fields: pass (managers.md; lock fields kind/mode/phase/started/updated in lock.sh acquire).
  - (c) lapsed omitted: pass (managers.md; status prints only live locks).
  - (d) idle session keeps lock: pass (managers.md; register.ts poll renews every interval regardless of activity).
  - (e) takeover via next manage run, `--force`: pass (managers.md, manage.md HELD bullet).
  - (f) label only in repo with state dir, including after mid-session init: pass (register.ts `locate` retried each poll while repo undefined; label null otherwise).
  - (g) idle and running forms: pass (`IDLE`, `RUNNING`, `mine` filter on repo; slug, mode (fallback kind), phase, age). The text does not over-promise kind or full phase.
  - (h) hook renews and ends locks; without hooks locks lapse and lock.sh warns: pass (poll `renew`, `session.end` `end`, `lapsed_warning`).
- No lease length or poll interval in added README/guide text: pass (grep of added lines for second/minute/digit-s found none).
- Lock/phase/takeover agree across guide, manage.md, managers.md; manage.md status-line sentence fixed: pass. No other "status line" remains in docs/guide.md or commands/.
- Only .md files changed, manage.md edit is prose only: pass.
- CHANGELOG Unreleased line: pass.
- No INVARIANTS regressions: pass. Rules agree across agents (lock and takeover statements consistent); the new text names `hooks/register.ts` and `scripts/lock.sh` as repo-relative paths in prose, not plugin absolute paths.

## Spec gaps
None.

## Bot reconciliation
No `reviewBot` block checked beyond the diff being docs only; no bot findings.

## Non-blocking notes
- The manage.md sentence is now a long line (one line wraps awkwardly at about 110 chars); cosmetic.

## Coverage
Read the full commit diff, `hooks/register.ts`, `commands/managers.md`, `scripts/lock.sh` (header, acquire, phase, lapsed_warning), manage.md Manager lock section. Lint (`bash -n` / py_compile) not run: no script or Python file is in the branch's own change. No UI, so no inspection.

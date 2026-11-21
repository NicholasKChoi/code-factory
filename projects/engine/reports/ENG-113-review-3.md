# ENG-113 review 3

Verdict: APPROVE. Branch eng-113-guide-flow-files, tip a286e79, base origin/main. Docs ticket, Risk low. Full mode (no delta).

## Blocking findings
None.

## Acceptance criteria
1. Every Flow box that runs a file names it: pass. INIT, NEW, UP, RETRO, SLASH, BOARD/CRON/HAND, LOOP, NEXT, DISC, TRI, SA, DBG, MS, GATES, BATCH and PR each have a row in the new "Files behind the boxes" table. The diagram is untouched.
2. Named files and roles: pass. `bot/run.py`, `question-bot.sh`, `control.py`, `next.sh`, `serve.sh` and `run.sh` all appear. All 7 `bot/` modules (run, board, sync, discord_transport, slash, intake, fake) are in the module table; I compared each role with its docstring.
3. Each named file exists and does what the doc says: pass. I checked the repo at the branch tip:
   - All files exist: every script, command, pipeline, agent and migration named is present, and so is `bot/*`.
   - The control flow matches the claims:
     - `bot/run.py` heartbeat and drive loops: the docstring and code agree.
     - `question-bot.sh` runs `run.py`.
     - `slash.py` runs `control.py`, which has `file`, `drive` and `status`.
     - `drive-loop.sh` runs `claude -p ... manage ... drive once` and calls `lock.sh` and `next.sh`.
     - `next.sh` calls `discovery.sh due`.
     - `discovery.sh` has `due`, `record` and `uncovered`.
     - `merge.sh` runs `merge-message.sh`.
     - `001-state-clone.sh:11` runs `migrate-state.sh`.
     - `init.md` calls `init-state.sh`, `locate.sh` and `state-version.sh`, and refers to `allow.sh` and `pipelines/discovery.md`.
   - The script lists match what the agent and command files call:
     - `agents/retro.md` calls `pr-comments.sh`.
     - `agents/spec-gate.md` and `agents/ticket.md` call `ticket-lint.py` and `code-repo.sh`.
     - `agents/review.md` calls `run.sh` and `serve.sh`.
     - `agents/tech-lead.md` calls `graph.sh`, `pr.sh` and `push.sh`.
     - `agents/debugger.md` and `agents/rebase.md` call `checkout.sh` and `push.sh`.
     - `manage.md` calls `ci-wait.sh`, `checks-evidence.sh`, `stale-body.sh`, `simplify-proof.sh`, `pull-main.sh` and `fold-knowledge.sh`.
   - Two claims about `manage.md` hold:
     - `lock.sh` runs under every mode but `status` (Manager lock section).
     - `fold-knowledge.sh` runs when the state dir holds `INVARIANTS.md` or `CONTEXT.md` (Files section).
   - `new-project.md` is a deprecated alias that forwards to `manage.md`.
   - The Handoffs reference exists in `manage.md` Mode `drive`.
4. Only docs changed: pass. `git diff --name-only` shows `docs/guide.md` and `CHANGELOG.md`. README has no Flow copy that went untrue.
5. The Mermaid block still parses: pass by read. The diff adds no lines to the diagram block (additions follow the legend table, 0 diagram lines removed or added). No renderer was run.
6. Doc wording only: pass. A grep of added lines for timings and counts found none.
7. Invariants: no code or `bot/**` change, so No owner answer is lost holds.

## Spec gaps
None.

## Bot reconciliation
`REPO.md` has no `reviewBot` block, so section 3 was skipped.

## Non-blocking notes
- The `INIT` row does not list `discovery.sh`, which `init.md` mentions only in its allow-list. That is correct for the first-run scanners.
- Lint was not run: no script or Python file changed.

## Coverage
Reviewed `docs/guide.md` and the `CHANGELOG.md` entry. Cross-read `scripts/*`, `bot/*.py` headers, `commands/*`, `pipelines/*`, `agents/*` and `migrations/001`. No UI inspection (docs only). No REVIEW.md in the repo.

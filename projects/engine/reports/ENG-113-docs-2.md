# ENG-113 docs report (pass 2)

- Ticket: ENG-113. Branch: eng-113-guide-flow-files (base origin/main, 5b824ac). Tip: a286e797a22f3b9ddd4381afc36145c7d94e10f0.
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-113-guide-flow-files (created fresh; no own-commit check needed).

## Docs touched
- `docs/guide.md`: new "#### Files behind the boxes" under Flow (box table, run.sh/serve.sh note, bot module table).
- `CHANGELOG.md`: one Unreleased entry.

## Doc claims (source)
- Box table rows: each file named was opened (script headers; command/pipeline/agent grep of `scripts/*` references). Key sources: `scripts/question-bot.sh` header (runs `bot/run.py`); `bot/slash.py` docstring (runs `scripts/control.py`); `scripts/next.sh:62` (`discovery.sh due`); `scripts/drive-loop.sh` (`lock.sh`, `next.sh`); `agents/tech-lead.md` (`pr.sh`, `push.sh`, `graph.sh`); `agents/debugger.md` (`checkout.sh`, `push.sh`); `agents/spec-gate.md` and `agents/ticket.md` (`ticket-lint.py`, `code-repo.sh`); `agents/retro.md` (`pr-comments.sh`); `commands/manage.md` (`ci-wait.sh`, `checks-evidence.sh`, `merge.sh`, `stale-body.sh`, `simplify-proof.sh`, `pull-main.sh`, `fold-knowledge.sh`); `scripts/merge.sh` header (runs `merge-message.sh`); `commands/upgrade.md` (`state-version.sh`, `upgrade-plan.sh`, `lock.sh`, `allow.sh`); `migrations/001-state-clone.sh:11` (`migrate-state.sh`); `commands/init.md` (`init-state.sh`, `locate.sh`, `state-version.sh`, `allow.sh`, section 5 discovery); `commands/new-project.md` (deprecated alias).
- "`run.sh` ... implementer, review, and suite gates call it": `scripts/run.sh` header; `agents/implementer.md:32`, `agents/suite.md:20`, `agents/review.md:55`.
- "`serve.sh` ... review's UI inspection": `scripts/serve.sh` header; `agents/review.md:53,64`.
- Bot module roles: each module's docstring (`bot/run.py`, `board.py`, `sync.py`, `discord_transport.py`, `slash.py`, `intake.py`, `fake.py`).
- "`lock.sh` runs under every manager mode but `status`": guide's own Manager locks section; not restated elsewhere.

## Removed claims
None.

## CONTEXT.md Design docs
No change.

## Checks
- Every script/migration/command path named exists (ls loop: no MISSING).
- Mermaid diagram untouched; no node ids, edges, or colour legend changed. No renderer run; the diff adds no Mermaid.
- README.md Flow copy: checked, makes no claim the change contradicts; unchanged.
- Lint (`commands.lint`) not run: it checks scripts only, none changed. No codegen. No new links added.
- No timings or counts added.

## Out-of-scope findings
- `SA`/`MS` rows name `checkout.sh` via `agents/ticket.md`; `TRI` calls no script (so "none").
- Not every manager-called script is per-box (`allow.sh` etc. listed where a command calls it); `hooks/register.ts` is not a box and is not listed (already described in the guide).

Status: needs_review

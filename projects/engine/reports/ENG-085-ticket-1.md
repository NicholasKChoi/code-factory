# ENG-085 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-085-checkout-bound-fetch-https-fallback.md

Summary: Bug, scripts, standalone, high priority, Risk standard, ~50 LOC, no dependencies. Issue #44 was partly fixed already: scripts/push.sh bounds `git push` and retries over HTTPS. The remaining gap is `scripts/checkout.sh` `fetch_origin`, which fetches origin with no timeout and no HTTPS retry, so a hung SSH transport stalls every task, scratch, and fetch call. The ticket adds a bounded fetch (`CODE_FACTORY_FETCH_TIMEOUT`, default 30), a single HTTPS retry for SSH-form origin URLs on timeout or exit 128, and keeps the existing last-fetched-refs fallback. Criteria cover the hang, both retry triggers, the no-retry cases (non-SSH URL, other exit codes), a bad env value, and push.sh staying unchanged.

Diagrams: none (single component).
Open questions: none.
Lint: ticket-lint.py passed with no output.
Overlap: none with open tickets (not exhaustively checked beyond ENG-081 to ENG-083 listing).
Out of scope, noted in the ticket: pull-main.sh has a timeout but no HTTPS retry; discovery.sh `due` fetch, init-state.sh ls-remote/clone, and migrate-state.sh fetch are unbounded; agent prompts run unbounded `git fetch`.
Notes: the source report is in `$FACTORY_DIR/discovery/`, not `reports/discovery/`. `checkout.sh` is a criticalPaths file but `fetch_origin` is not a listed symbol, so Risk is standard. No scratch checkout was made, so no checks were run beyond lint and reading origin/main.

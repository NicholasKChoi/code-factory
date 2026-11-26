# ENG-157 ticket report (source: GitHub issue #209)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-157-drive-pass-sandbox-network-allowlist.md

Summary: Bug, component scripts, milestone none, priority medium, risk high (it adds a stop branch to the `drive-loop.sh` failed-pass path, an existing control loop). About 70 lines of business logic, no dependencies, On merge none.

- `scripts/allow.sh` gets an opt-in `--with-network` flag that merges `api.anthropic.com` into `sandbox.network.allowedDomains` of the settings file it already writes. It merges and keeps existing keys, adds no duplicates, and adds no `sandbox` key without the flag.
- `scripts/drive-loop.sh` stops at once, exit 1, when a failed pass shows `ERR_PROXY_TUNNEL`. The log line names `allow.sh --with-network`, to be run from a normal shell. The old behavior was a retry and a misleading "check its credentials" error.
- Docs touched: `commands/init.md` Permissions and `docs/guide.md`.
- Criteria: regression tests for the flag (fails at the base, where the flag is unknown), merge and idempotence, and the one-pass stop. Pre-existing drive-loop failure cases keep their assertions.
- Root cause: nothing writes the sandbox network allowlist, and the loop does not recognise the proxy refusal. The drive-loop tests use a stubbed `claude` outside any sandbox, so they could not catch it.
- Decision: the flag is opt-in because widening the sandbox network allowlist is a permission change. This matches `--with-prs`.
- I left out the startup probe the issue suggests, to keep the ticket small. It is listed as out of scope.

Diagrams: none (one-line no-diagram sentence).

Open questions: one `owner:` question. Which hosts beyond `api.anthropic.com` (OAuth refresh, GitHub hosts, telemetry) should `--with-network` allow? The ticket adds only the confirmed host.

Unverified assumptions (listed in the ticket): Claude Code honors `sandbox.network.allowedDomains` from those settings files, and the proxy refusal text contains `ERR_PROXY_TUNNEL`.

Overlap: none. Size is well under 400 lines.

Lint: `ticket-lint.py --spec` passes. One warning remains, that Open questions is not `none`; it stands because of the owner question above. The risk is high, so no self-check list is needed (spec-gate runs it).

Fixed during lint: the Invariants field now also names "Plugin paths stay portable". I removed a sentence from the open question that lint read as a recorded answer.

## Proposed docs item
Not applicable: docs exist (`docs/guide.md`, `commands/init.md`).

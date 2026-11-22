# ENG-123 spec-gate (report 6)

**Verdict: READY**

ticket-lint printed no errors or warnings. Read at origin/main after `git fetch`; no scratch checkout made.
The two gaps from report 4 are closed by re-spec 2: the old tip off the Auto-merge path must equal the merge base of the new parent tip and the lowest child, with tests for the stale-but-ancestor, unrelated, and equal-to-new-tip cases; an unlisted open PR above a listed child is a base mismatch; the manager skips the script when the recorded head is absent or there are no children.

## Checks

1. Grounded scope: `scripts/push.sh`, `scripts/checkout.sh` (scratch, fetch, `realpath <project>/../..` factory dir), `scripts/allow.sh` (`--with-prs` line 69), `scripts/merge.sh` (prints `merged #<pr> at <pin>`, no `--delete-branch`), `agents/rebase.md`, `agents/tech-lead.md` lines 100-101 and 115-116, `commands/manage.md` Rebases, `docs/guide.md`, `README.md`, and `tests/acceptance/test_allow_coverage.py` exist as described. `prAuthor` exists in `templates/REPO.md` (default `@me`).
2. Criteria are observable. `test_allow_coverage.py` scans every prompt call against `ALL_FLAGS` rules, so adding the rule under `--with-prs` keeps `test_every_prompt_call_is_allowed_or_exempt` passing. The Scope rule for existing tests covers its push-only `--with-prs` row.
8. Decisions and open questions: none open.
10. Risk `high` is right: force pushes in a fixed order.
11. Docs: every stale statement I found is in Scope (`tech-lead.md` 100-101 and 115, `manage.md` Rebases and its cross-references, `agent table` row, `guide.md`, `README.md`, `init.md`, `upgrade.md`). A grep of `agents/ commands/ pipelines/ references/ docs/ README.md` for force-push and rebase-agent wording found no other statement.
14. No overlap with an open ticket (ENG-122 is integrated).
15. Unverified assumptions list the `gh pr list` shape, the base re-pointing, and the lease.
16. Hotspots (old tip, check-before-push order, verify before push, lease, stop at first failure, abort and scratch removal on every exit) each name a failing test. The manager-side order (read `headSha` before overwriting it) lives in prose, but a wrong old tip is caught by the script's merge-base test rows, so it is backstopped.
17. The exception clauses (no agent on exit 0 except Auto-merge; skip the script when the head is unknown) sit in one section, and the criterion lists the statements of the old rule to fix.

## Notes (non-blocking)

- Scope says the Subagents launch-rule paragraph is "what ENG-122 edits, so there is no dependency". ENG-122 is already integrated; the phrase is stale but harmless (ticket-internal).
- `test_base_rules_cover_the_prompt_scripts_and_push_needs_with_prs` has a hard-coded `len(calls) == 7` over its own text; adding a parallel `rebase.sh` row must not change that count.
- The manager's call to the script runs several pushes (each up to the 30 s push timeout) in one Bash call. The implementer should name a Bash tool timeout in the manage.md text, as the existing foreground-timeout wording for long calls does.
- The manager's exit-code dispatch (which exit launches which agent) is mechanical prose checked by reading. It is low damage (an unrebased branch is recoverable), so it is not a gap, but a later ticket could script it.

# ENG-157 spec gate 3

Verdict: READY

Lint: no errors; one warning (Open questions not none). The open question (extra hosts, Q152) is edge behavior. The ticket says what to do meanwhile (only `api.anthropic.com`), so it does not block.

Both gate-1 gaps are closed.

- Detection reads only the last `result` event's text, and criterion 6 covers the string outside that event.
- The docs criterion now matches Scope. `commands/upgrade.md` and `commands/manage.md` Denied call are unchanged by a stated rule.

## Checks

- Grounded scope: `allow.sh`'s single python block, `drive-loop.sh`'s failed-pass branch, `summarize`'s kept result event, the `STUB` `raw` step, `ALL_FLAGS`, and the `python3` stub that fails on more than two arguments all exist at origin/main as described.
- Stale docs: I searched for the failed-pass rule and the flag set. The statements are `commands/manage.md:1226-1228`, `docs/guide.md:448` (stays true), the `drive-loop.sh` header (lines 31-32), `commands/init.md:181` and `:192`, and the `allow.sh` header. All are in Scope. `upgrade.md:45-52` and `manage.md:47` are excluded by a sound rule, since `--with-network` maps to no rule.
- Hotspots (high risk):
  - The stop on the first proxy-refused pass, before the `failed -ge 2` decision, is covered by criteria 5 and 6.
  - The `--user` settings rewrite is covered by criteria 1 to 3 (merge, type check, byte-identical file, no temp file).
- Item 17: the ticket adds no rule exception. Items 5, 7, 8, 9, 12 and 14 are not affected. Size (about 85 lines) and Risk `high` are fine.
- Unverified assumptions: the happy path (allowlist honored) and the refusal text are both listed.

## Notes

- Detection depends on the real CLI putting `ERR_PROXY_TUNNEL` in the result event. The ticket lists this and falls back to the ordinary retry, so the failure is safe.
- Consider asserting `noplugin` still stops with the pass-failed line when its stream also holds the proxy text. This is optional.

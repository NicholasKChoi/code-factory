# ENG-157 spec gate 1

Verdict: NEEDS_SPEC

Lint: no errors. One warning (Open questions not none). The open question (extra hosts, Q152) is edge behavior and the ticket says what to do meanwhile (only `api.anthropic.com`), so it does not block.

## Gaps

1. Item 16 / 2 / 13 (Scope, drive-loop) - where the proxy text is looked for - Scope says "the failed pass's stream shows ... `ERR_PROXY_TUNNEL`" but the criterion says "failed result shows" and Unverified assumptions says "result or error text". An implementer could grep the whole stream file. A pass that failed for another reason, while a tool result or assistant text merely contained the string (factory tickets and issue #209 itself quote it), would then stop at once with the wrong message and skip the retry. This is the high-risk decision and the only test named for it covers "proxy text present" versus "absent". Fix (not mechanical, it fixes behavior): state that detection reads only the final `result` event's result/error text of the failed pass, not tool output or assistant text. Add a criterion: a failed pass whose stream carries the string only outside the result event is still retried once. Note the stub's result event today has fixed text "headline N" (tests/acceptance/test_drive_loop.py stub), so the ticket should say the stub gains a way to set the result text.

2. Item 11 / 2 (docs) - the criterion "no doc in `commands/` or `docs/` describes the allow.sh flag set without it" contradicts Scope, which edits only `commands/init.md` and `docs/guide.md`. Other statements of the flag set remain: `commands/upgrade.md:45` (printed command `[--with-prs] [--with-merge] [--user]`, with a per-flag mapping at lines 47-49) and `commands/manage.md:47-48` (flag-per-script mapping in the denied-script handoff). `--with-network` maps to no rule, so leaving these out may be right, but then the criterion is false. `mechanical` fix: either narrow the criterion to `commands/init.md` and `docs/guide.md`, with a sentence in Scope that upgrade.md and manage.md list only flags that map to a missing rule, or add both files to Scope with the statement each must carry.

## Notes

- Item 16 hotspots: (a) the stop decision on the first proxy-refused pass, before the `failed -ge 2` retry decision (a mutation that retries or that stops on any failure must fail a test; criterion 40 covers it once gap 1 is closed); (b) allow.sh rewriting `~/.claude/settings.json` with `--user`, shared state a revert does not undo. Criterion 38 covers merge-not-replace. Add a case for a settings file whose `sandbox` or `allowedDomains` has an unexpected type (null, string): the run should fail without touching the file rather than clobber it or crash after a partial write.
- The python block receives `settings rules...` as argv, and `tests/acceptance/test_task_clones_migration.py:785` stubs python3 with `(( $# > 2 )) && exit 1`. Keep the no-flag argv shape unchanged (pass domains by a different channel, or only when the flag is set) so that test keeps its expected value.
- The second-run criterion says "reports nothing added" without saying how; the existing output is `added N rule(s)`. Say whether domains count in that line or have their own, so tests do not guess.
- Tests that call allow.sh (test_checkout.py InstallDocsTest, test_allow_coverage.py) were checked: they do not pin the whole output or flag set beyond `ALL_FLAGS`, so Scope's rule covers them. `parse_rules` matches only rule lines, so a distinct domain line form is safe.
- Unverified assumptions field is adequate (happy path and the refusal text both listed).
- Item 17: the ticket adds no rule exception. Items 5, 7, 8, 9, 12, 14 are not affected. Risk `high` is acceptable for drive-loop.sh failure handling.

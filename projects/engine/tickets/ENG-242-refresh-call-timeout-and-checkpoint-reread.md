# ENG-242: Give the refresh call a 600000 ms Bash timeout and make the manager re-read checkpoint.json after it

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: the Bash tool's default timeout is 2 minutes and a call that outlasts its timeout is killed (the repo's existing `rebase.sh` and `ci-wait.sh` calls state a timeout for the same reason); no unit test can fake the tool, so the fix is prose
- **LOC estimate**: ~10 (prose in commands/manage.md Mode `run` step 0.5; no code)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md "[follow-up ENG-236]" (refresh call timeout and checkpoint re-read)

## Context

`commands/manage.md` Mode `run` step 0.5 calls `merge.sh refresh` with no Bash tool timeout, yet `scripts/refresh.py` can spend about a minute waiting for the new head after its `update-branch` push (`CODE_FACTORY_REFRESH_READS` x `CODE_FACTORY_REFRESH_INTERVAL`, default 12 x 5 s) on top of up to `GH_TIMEOUT` (120 s) per `gh` call, so the default 2-minute tool timeout can kill the call after the push and before `checkpoint.json` records the new head, and the next pass pushes again. Separately, `refresh.py` `write_head` rewrites `checkpoint.json` after step 0.4 updated it, and the manager is never told to re-read it, so a later manager write from its earlier copy would drop the recorded `openPRs.<PR>.headSha`.

This fix is prose only: no script or code changes. Root cause: step 0.5's refresh paragraph (the one that starts "After those calls return, for each PR the batched read reports open") states neither a timeout nor that the call writes `checkpoint.json`; the sibling Rebases call states `600000 ms`. Nothing tests prompt wording (CLAUDE.md), which is why no gate caught it. The same pattern elsewhere: the other script calls in `manage.md` that state a Bash timeout (`rebase.sh`, the CI wait calls) already do; `merge.sh` calls in Auto-merge are not slow paths and are out of scope.

Docs: `docs/guide.md` Fresh-session loop, `commands/manage.md` Mode `run` (step 0.5)

## Scope

- `commands/manage.md` Mode `run` step 0.5, the `merge.sh refresh` call paragraph (the only site; Mode `merge` step 1 runs 0.5 whole and Accepted cost only names the call): state that the call runs in the foreground with a Bash tool timeout of 600000 ms, in the form the Rebases section uses for `rebase.sh`, with the reason (the push path waits for the new head). State that `merge.sh refresh` rewrites `checkpoint.json` itself (`openPRs.<n>.headSha`), so the manager re-reads the file after each refresh call returns and before its next write to it, and never writes a copy it read before the call. Keep it to a sentence or two: `manage.md` is capped by `tests/acceptance/test_load_budget.py` `MANAGE_LIMIT`, and this ticket does not edit the limit or the test.
- Searched sites: the statements affected are only the step 0.5 paragraph above. The Recorded PR head paragraph already says `merge.sh refresh` "writes it itself" and needs no edit; the `merge.sh` header already states the head record; `docs/guide.md` names `merge.sh refresh` without a timeout or a re-read, so it stays true. No test pins this wording (CLAUDE.md forbids one).

**Out of scope:** any change to `scripts/refresh.py` or `merge.sh`; timeouts on the other `merge.sh` calls; `MANAGE_LIMIT`; a script that makes the manager's checkpoint write atomic.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Prose-only scenario, timeout: a pass at step 0.5 has a PR whose `update-branch` push succeeds and whose new head becomes visible only on the last allowed read (about a minute after the PUT). The corrected step 0.5 tells the manager to run the call in the foreground with a Bash tool timeout of 600000 ms, so the call is not killed before `refresh.py` records the head; the base prose gives no timeout. The implementer's report quotes the base prose (file and base SHA) and the changed prose.
- [ ] Prose-only scenario, re-read: after step 0.4 updated `checkpoint.json` and `merge.sh refresh` returned `pushed ... head <new>` for PR 7, the manager must write `checkpoint.json` again (for example a recorded `headSha` for another PR). The corrected step 0.5 tells it to re-read the file after each refresh call before that write, so PR 7's new `headSha` survives; the base prose never mentions a re-read.
- [ ] `manage.md` stays at or under `MANAGE_LIMIT` (`python3 -m unittest discover -s tests/acceptance -p 'test_load_budget.py'` passes) and `test_allow_coverage.py` passes.
- [ ] No INVARIANTS.md regressions

## Open questions

none

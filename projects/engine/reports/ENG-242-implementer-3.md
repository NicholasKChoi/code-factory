# ENG-242 implementer report

- Ticket ENG-242, branch eng-242-refresh-timeout-reread, tip 6fab637208eedf5e305320f8655fdf74347aa25b
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-242-refresh-timeout-reread

## Files touched

- `commands/manage.md`: Mode `run` step 0.5 refresh paragraph states the foreground 600000 ms Bash timeout and the checkpoint.json re-read.

## Tests run

- `python3 -m unittest discover -s tests/acceptance -p test_load_budget.py`: 4 tests, OK.
- `python3 -m unittest discover -s tests/acceptance -p test_allow_coverage.py`: 19 tests, OK.
- No unit tests added: prose-only Bug, and CLAUDE.md forbids tests that assert command wording. No acceptance spec added or edited.
- Not run: build, codegen and unit (REPO.md sets none for build or codegen; the change touches no code). The full lint command was not run; its two prompt-relevant parts (load budget, allow coverage) were.

## Pre-existing tests edited

None.

## Prose-only Bug evidence

Base SHA 1dbdacda77c6dcd1fe5ef1faf73a6d496900ed08, `commands/manage.md` step 0.5 (from the checkout at that base):

> (the tip 0.2 fetched). Its header states which PRs it pushes a base merge into, its dedupe, and
> the head it records. Exit 0 or 1: ...

- The base states no Bash timeout, so the 2-minute default applies and can kill a call that waits about a minute for the new head after the push.
- The base never mentions a re-read of `checkpoint.json`.

Changed prose:

> (the tip 0.2 fetched), in the foreground with a Bash tool timeout of 600000 ms (the push path
> waits for the new head, so the default timeout can kill it before it records the head). Its
> header states which PRs it pushes a base merge into, its dedupe, and the head it records. It
> rewrites `checkpoint.json` (`openPRs.<n>.headSha`) itself, so re-read the file after each call
> returns and before your next write to it, never writing a copy read before the call. Exit 0 or 1: ...

The changed prose gives the right behavior for both scenarios. For the timeout scenario, the manager runs the call under 600000 ms. For the re-read scenario, PR 7's new headSha survives the next checkpoint write.

## Doc claims

- "in the foreground with a Bash tool timeout of 600000 ms (the push path waits for the new head, ...)": `scripts/refresh.py` waits `CODE_FACTORY_REFRESH_READS` x `CODE_FACTORY_REFRESH_INTERVAL` after `update-branch`, as the ticket's Context states. I did not re-read refresh.py.
- "rewrites `checkpoint.json` (`openPRs.<n>.headSha`) itself": from the ticket's Context (`write_head` in refresh.py), which I did not re-read. The Recorded PR head paragraph in manage.md says the same.

## Mutation checks

No test, row, or assertion was added or changed, so `mutation-items.sh` has nothing to list. I did not run it, and no `mutate-<id>` scratch was created.

## Codegen, build, lint

Codegen and build are unset. The two lint parts above pass; I did not run the full lint command.

## Invariant check

- Rules agree across agents: the edit is in one paragraph, and the Rebases section uses the same timeout form.
- Merging stays gated and Plugin paths stay portable: unchanged. No absolute path was added.

## Unverified assumptions added

None.

## Defects fixed / out-of-scope findings

None.

## Verdict

verdict: needs_review
tip: 6fab637208eedf5e305320f8655fdf74347aa25b

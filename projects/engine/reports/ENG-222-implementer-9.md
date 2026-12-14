# ENG-222 implementer 9 (rework 2)

- Ticket: ENG-222; branch eng-222-link-py-urls; tip 0ca8f2675ed60bdf9d864aab37ef63a5ffa8092d (unchanged, no new commit)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-222-link-py-urls
- `checkout.sh task` reused the checkout at the same tip (no `origin/<branch>` ref, so no own-commit check applies).

Rework 2 asks only for mutation-record rows. No code or test changed; the task checkout is clean. The only edit is the ticket's Rework 2 box, now ticked.

## Files touched
- projects/engine/tickets/ENG-222-link-py-urls.md: Rework 2 box ticked.

## Tests
Not re-run in full; nothing changed since implementer-7's passing run (29 tests, `commands.unit` 155 OK). The two breaks below ran the one test with `python3 -m unittest discover -s tests/acceptance -p test_link.py -k test_relative_and_absolute`.

## Doc claims
None added or changed.

## Mutation checks
`mutation-items.sh` ran at `at 0ca8f2675ed60bdf9d864aab37ef63a5ffa8092d b74c3d5b2c4bcd08`. That matches implementer-7's final hash, so no test file changed and every row in implementer-7's table still stands. The rows below are added to it.

Breaks ran in scratch `mutate-ENG-222` (stdlib only, no provisioning). `tree-record.sh` on the task checkout before (empty status listing, hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f) and after (same) match. Each break was reset with `git checkout -- scripts/link.py` and `git diff --exit-code` was clean.

| Item (file:line) | Break | Failing line |
|---|---|---|
| :218 assertion `self.ok("state", "notes/a.md")` equals `want` | link.py:209 `blob_url(host, slug, branch, path, span)` instead of `sha`; URL has `/blob/code-factory-state/notes/a.md` | :218 |
| :215 claim: pushed tip | same break as above | :218 |
| :215 claim: relative path | link.py:218 `os.path.join(os.getcwd(), raw)` instead of `root`; exit 3 "the path is outside the state dir" | :218 (via :55 returncode) |
| :219 assertion absolute path equals `want` | implementer-7 row `:215 relative and absolute`, M30 (absolute rejected) | :219 |

## Verdict
verdict: needs_review
tip: 0ca8f2675ed60bdf9d864aab37ef63a5ffa8092d

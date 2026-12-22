# ENG-281 implementer 7 (rework 1)

Ticket ENG-281, branch `eng-281-port-push`, tip `2b2e8c5bf5bea4d0c1de4f56f9000c6c9d4e1bf0` (one new commit on `0d01f70`), checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-281-port-push`.

## Files touched

- `tests/acceptance/test_push.py` - the three Required fixes; no production file changed.

## Rework checklist

- [x] `test_push.py:239` (`test_timeout_that_is_not_a_whole_number_runs_no_git`): removes `self.log` after `self.branch()`; each subTest asserts `assertFalse(os.path.exists(self.log))` (`:248`).
- [x] `test_push.py:250` (`test_missing_checkout_and_no_arguments_run_no_git`): `:258` asserts the log does not exist.
- [x] `test_push.py:168` (`test_urls_without_an_https_form_are_not_retried`): keeps `done = self.push("topic")` and asserts `done.returncode == 128` (`:173`) before the call count (`:174`).

## Tests run

- `test_push*.py`: 68 OK (includes the model test, 27 x 2 impls). `commands.lint`: OK. Not run: the full acceptance suite (acceptance-test's).
- Invariants encoded: a bad timeout, a missing dir, and no arguments run no git command at all (not only no push); each no-HTTPS-form row first exits 128, a retry status.
- Pre-existing tests edited: none beyond the three items above, which review required.

## Mutation checks

`at 2b2e8c5bf5bea4d0c1de4f56f9000c6c9d4e1bf0 c3d32ca82cd11d9c`

Breaks ran in scratch `mutate-ENG-281` (provisioned by `checkout.sh scratch` only; stdlib, nothing to install). `tree-record.sh` of the task checkout before and after: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times; they match.

| item | break (`scripts/push.py`) | failing line |
|---|---|---|
| tests/acceptance/test_push.py:152 | `https_form` returns a URL where it returns None (both sites) | tests/acceptance/test_push.py:174 |
| tests/acceptance/test_push.py:168 | same break; rows fail per origin | tests/acceptance/test_push.py:174 |
| tests/acceptance/test_push.py:173 | `attempt` maps status 128 to 1, so the first status is not a retry status | tests/acceptance/test_push.py:173 |
| tests/acceptance/test_push.py:174 | `https_form` returns a URL where it returns None | tests/acceptance/test_push.py:174 |
| claim tests/acceptance/test_push.py:152 no URL without an HTTPS form is retried | `OWNER_REPO` miss returns a URL (the retry runs) | tests/acceptance/test_push.py:174 |
| tests/acceptance/test_push.py:176 | trailing `/` strip removed | tests/acceptance/test_push.py:182 |
| tests/acceptance/test_push.py:182 | trailing `/` strip removed | tests/acceptance/test_push.py:182 |
| tests/acceptance/test_push.py:183 | HTTPS URL built without `.git` | tests/acceptance/test_push.py:183 |
| tests/acceptance/test_push.py:239 | `url = origin_url(checkout)` moved above the timeout check | tests/acceptance/test_push.py:248 |
| claim tests/acceptance/test_push.py:239 bad value exits 2 | timeout check returns 3 | tests/acceptance/test_push.py:245 |
| claim tests/acceptance/test_push.py:239 message names the value | message drops `got '<value>'` | tests/acceptance/test_push.py:246 |
| claim tests/acceptance/test_push.py:239 trailing newline rejected | regex `[1-9][0-9]*\n?` (shell-unanchored alternative) | tests/acceptance/test_push.py:245 |
| claim tests/acceptance/test_push.py:239 runs no git | `origin_url` moved above the timeout check | tests/acceptance/test_push.py:248 |
| tests/acceptance/test_push.py:243 | regex accepting `5\n` | tests/acceptance/test_push.py:245 |
| tests/acceptance/test_push.py:245 | timeout check returns 3 | tests/acceptance/test_push.py:245 |
| tests/acceptance/test_push.py:246 | message without the value | tests/acceptance/test_push.py:246 |
| tests/acceptance/test_push.py:248 | `origin_url` moved above the timeout check | tests/acceptance/test_push.py:248 |
| tests/acceptance/test_push.py:250 | `origin_url` moved above the dir check | tests/acceptance/test_push.py:258 |
| tests/acceptance/test_push.py:253 | missing-dir exit 3 | tests/acceptance/test_push.py:253 |
| tests/acceptance/test_push.py:254 | message `no checkout` without the dir | tests/acceptance/test_push.py:254 |
| tests/acceptance/test_push.py:256 | no-argument exit 0 | tests/acceptance/test_push.py:256 |
| tests/acceptance/test_push.py:257 | usage text changed | tests/acceptance/test_push.py:257 |
| tests/acceptance/test_push.py:258 | `origin_url` moved above the dir check | tests/acceptance/test_push.py:258 |
| claim tests/acceptance/test_push.py:250 runs no git | same | tests/acceptance/test_push.py:258 |
| tests/acceptance/test_push.py:260 | `--kill-after=1` | tests/acceptance/test_push.py:267 |
| tests/acceptance/test_push.py:267 | `--kill-after=1` | tests/acceptance/test_push.py:267 |
| tests/acceptance/test_push.py:268 | 137 excluded from retry | tests/acceptance/test_push.py:268 |
| tests/acceptance/test_push.py:269 | an extra `pushInsteadOf` attempt before the retry | tests/acceptance/test_push.py:269 |
| tests/acceptance/test_push.py:270 | message loses `retrying over HTTPS` | tests/acceptance/test_push.py:270 |

## Verdict-adjacent notes

- Codegen and build: not set. Lint: passed. Invariants: unchanged (test-only edit). No unverified assumptions added; no out-of-scope findings; no bug ticket.
- Doc claims: none added.

## Verdict

verdict: needs_review
tip: 2b2e8c5bf5bea4d0c1de4f56f9000c6c9d4e1bf0

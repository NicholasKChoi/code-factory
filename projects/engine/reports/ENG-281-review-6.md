# ENG-281 review 6

Branch `eng-281-port-push`, tip `0d01f70aa41eb6ec63bdd04249bfa421b13c816e`, base `origin/main`
c4a1099df1b306d8d2d0c2dd2762187f0e46f759 (one commit). Full review (first review of this ticket).
Scratch: `worktrees/review-eng-281-port-push`.

## Blocking findings

1. `tests/acceptance/test_push.py:238` - test - `test_timeout_that_is_not_a_whole_number_runs_no_git` claims the
   script "runs no git", but its only check of that, `:246` `self.assertEqual(self.push_calls(), [])`, sees only
   calls whose argv holds `push` (`push_calls`, `:80-85`). An implementation that reads origin's URL
   (`git -C <dir> config --get remote.origin.url`) before validating the timeout still passes, though the
   criterion says each bad value "run[s] no git command". The implementer's claim row for "runs no git" points
   at `:246`, which does not check that claim. Direction: after `self.branch()` (`:239`, which logs its own
   setup git calls through the shim), remove `self.log` and assert `self.assertFalse(os.path.exists(self.log))`;
   in each subTest replace `:246` with `self.assertFalse(os.path.exists(self.log))`. Break it fails on: move
   `url = origin_url(checkout)` from `scripts/push.py:86` to just above `scripts/push.py:73`; before the push the
   log does not exist, after it the log holds one `["-C", <code>, "config", "--get", "remote.origin.url"]` call.
2. `tests/acceptance/test_push.py:248` - test - `test_missing_checkout_and_no_arguments_run_no_git` has the same
   gap: `:256` checks only `push` calls, so a `git config` (or any non-push git call) on the missing dir passes.
   No git call goes through the shim before this test's first run (PushCase.setUp writes the shim after the
   scratch is built and makes no git call), so the log is absent at the start. Direction: replace `:256` with
   `self.assertFalse(os.path.exists(self.log))`. Break it fails on: move `url = origin_url(checkout)` from
   `scripts/push.py:86` to just above `scripts/push.py:77` (the dir check); before: no log file, after: the
   log holds one `config --get remote.origin.url` call for `<root>/nowhere`.
3. `tests/acceptance/test_push.py:172` - convention - each row of `test_urls_without_an_https_form_are_not_retried`
   means something only when the first attempt exits a retry status (124, 137, 128); a row whose first push
   exits 1 or 0 can never retry, so it passes whatever `https_form` does. The rows assert no status
   (`self.push("topic")` result discarded), so a git version that reports one of these URLs differently
   (`ssh://git@example.test:port/...`, `https://example.test/...`) turns that row dead silently. LESSONS.md
   (tests/acceptance/**: assert the control condition before the case) and common.md Tests require the
   condition be asserted; the sibling `test_origin_without_https_form_is_pushed_once` asserts it at
   `test_push.py:192`. A probe with git 2.43 and `GIT_SSH_COMMAND=/bin/false` gives 128 for all 10 URLs.
   Direction: `done = self.push("topic")` at `:172`, then `self.assertEqual(done.returncode, 128, done.stderr)`
   before `:173` (no retry runs, so the exit is the first status).

## Acceptance criteria

1. Model passes on both impls, total, `origin.commit` the base tip - pass (by reading). `models/push.json`
   `origin.commit` is c4a1099, equal to `origin/main`; `exits` [0,1,2,124,128,137] each appear in a row; 4 worlds x
   5 push inputs + 7 argument inputs, all 27 pairs covered, `impossible` empty; no pattern holds a literal script
   name; the usage rows match `usage: {script} <checkout dir>` only. Implementer ran it: 54 OK (27 x sh, py). Not
   run here (review runs no acceptance tests).
2. Reachable push once, exit 0, empty stdout, no retry; rejected exits 1, no retry - pass (`test_push.py:95`,
   `:196`; model `*-ok` rows check `stdout: []`, `*-rejected` rows exit 1 with one attempt).
3. SSH-failure retry - pass. Model rows retry on 128/124/137 for scp and `ssh://` with port, one retry with both
   `-c` options, the `retrying over HTTPS` line, both status lines and both outputs in order; `scp-retry-rejected-*`
   exit 1 after first 128/124/137 and `ssh-url-retry-down-hang/killed` exit 128 after 124/137, so "retry failure
   exits with the first status" fails; `*-rejected` rows exit 1 with no retry; no retry for local path, `https://`
   (`test_push.py:184`) and three-segment paths (`:152`).
4. HTTPS-form match same as archived `push.sh` - pass. `test_push.py:131` and `:152` tables; my probe compared the
   base `https_form` (bash) with `push.https_form` over 46 URLs (trailing `/`, `.git/`, `//`, port forms, empty
   port, non-numeric port, embedded and trailing newlines, leading `/`, three segments, non-`git` users,
   `https://`, empty): identical results.
5. Timeout passed as `--kill-after=5 <limit>` on every attempt, default 30, bad values exit 2 naming the value and
   run no git, missing dir 2, no argument 1 - pass on behavior (`push.py:40`, `:73-79`; my probe of base vs port
   over 11 timeout values, no-arg and empty-arg: identical exit and text bar the bash prefix); the test of "run no
   git" is incomplete (findings 1, 2). Python-side timeout would fail `test_default_timeout_is_30_seconds`
   (reads the shim's `timeout.log`) and every model `*-hang` row.
6. `rebase.sh` pushes through `push.py`, `test_rebase.py` unchanged - pass (`rebase.sh:441-442`; `test_rebase.py`
   not in the diff; implementer ran 38 OK).
7. `push.sh` gone; `script_cmd("push")` gives the `.py`; `test_allow_coverage.py` passes - pass (file deleted;
   `plugin.py:41-45` prefers the `.py`; `test_allow_coverage` 20 OK in my lint run).
8. No prompt, doc, or template names `push.sh` - pass (grep over the tree outside `migrations/` finds only
   `models/push.json` `origin.path`, which the model format requires).
9. Pre-existing tests keep their assertions; load budget and allow coverage pass - pass (test_push.py: path via
   `SCRIPT`, a shim branch behind a new flag file, no assertion changed; test_allow_coverage.py: call string only;
   both suites OK in my lint run).
10. No INVARIANTS.md regressions - pass (below).

## Invariants touched

- Rules agree across agents: holds. Every statement naming the push script in agents/, commands/, pipelines/,
  references/ now says `push.py`; `allow.py` WITH_PRS already emits the python3 rule for `push`.
- Merging stays gated: holds. `push.py` runs only `timeout ... git push` and `git config --get`; no `gh pr` call.
- Plugin paths stay portable: holds. Every new call line is `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/push.py" ...`.
- State upgrades are never skipped: holds. No template, REPO.md field, or state format change.
- No owner answer is lost: holds. No `bot/` file changed; nothing in `bot/` names the script.

## Bot reconciliation

No `reviewBot` block in REPO.md; section skipped.

## Non-blocking notes

- `scripts/push.py:62-65`: `origin_url` lets `FileNotFoundError` escape when `git` is not on PATH (the first
  attempt then exits 127 from `timeout`), so the port exits 1 with a traceback where `push.sh` exited 127 (its
  `git config ... || true`). Not reachable in practice (no factory flow pushes without git on PATH).
- `scripts/push.py:40-41`: the attempt's stderr is a pipe read to EOF, where `push.sh` wrote it to a file and
  waited only for `timeout` to exit. A grandchild that leaves the process group but keeps stderr open (an ssh
  ControlPersist master on an OpenSSH that does not redirect its stderr) would hold the port until it exits.
  Not reproduced; recent OpenSSH sends a detached master's stdio to /dev/null.
- Quirk kept (implementer report): bash's `Killed` job line on a hard kill is not reproduced; it is output text
  only, and `rebase.sh`'s `push_error` does not read it.

## Coverage

Reviewed every file in the diff: `scripts/push.py`, deleted `scripts/push.sh` (base text), `scripts/rebase.sh`,
`scripts/checkout.sh`, `tests/acceptance/models/push.json`, `test_push_model.py`, `test_push.py`,
`test_allow_coverage.py`, and the nine prompt files. Compared against siblings `test_checkout_model.py`,
`scripts/allow.py` (ported-script docstring shape), and `test_push.py`'s own earlier tests. Lint
(`commands.lint` via run.sh) passed. `mutation-items.sh check` over the implementer report printed no item
lines (it skips `models/push.json` as an unrecognized kind; the model breaks are in the report's prose and were
read). LSP not available. No UI in the diff; `commands.preview` empty, so no inspection. REPO.md Review checklist
Every diff and Scripts sections applied; Engine prompts section applied to the nine prompt edits (renames of
call lines only, no new step). Not run: acceptance tests (by rule); criteria 1 and 6 rest on reading plus the
implementer's run record.

## Required fixes

- [ ] tests/acceptance/test_push.py:238 - After `self.branch()` remove `self.log`, and in each subTest replace the check at `:246` with `self.assertFalse(os.path.exists(self.log))`, so the test checks that no git command at all runs. It must fail when `url = origin_url(checkout)` moves from `scripts/push.py:86` to above `scripts/push.py:73` (before: no log; after: one `config --get remote.origin.url` call logged).
- [ ] tests/acceptance/test_push.py:248 - Replace `:256` with `self.assertFalse(os.path.exists(self.log))`. It must fail when `url = origin_url(checkout)` moves from `scripts/push.py:86` to above `scripts/push.py:77` (before: no log; after: one `config --get remote.origin.url` call for `<root>/nowhere`).
- [ ] tests/acceptance/test_push.py:172 - Keep the result, `done = self.push("topic")`, and assert `self.assertEqual(done.returncode, 128, done.stderr)` before the call-count check at `:173`, as `test_push.py:192` does, so a row whose first attempt does not exit a retry status fails instead of passing dead.

## Verdict

verdict: REQUEST_CHANGES
tip: 0d01f70aa41eb6ec63bdd04249bfa421b13c816e
text-only: no

# ENG-281 review 8

Branch `eng-281-port-push`, tip `2b2e8c5bf5bea4d0c1de4f56f9000c6c9d4e1bf0`, base `origin/main` c4a1099. Rework 1
re-review after my own bounce (review 6, bounced tip `0d01f70`). The rework adds one commit, `2b2e8c5`, that
changes only `tests/acceptance/test_push.py` (`git diff --quiet 0d01f70 HEAD -- scripts` holds; no prompt, model,
or production file changed). Review 6 reviewed the rest of the branch in full at `0d01f70`, and its findings on
those files still stand unchanged. This pass checked each Required fix, re-read every test in `test_push.py`
against the Bar, ran lint, and ran the mutation-items check. Scratch: `worktrees/review-eng-281-port-push`.

## Blocking findings

None.

## Required fixes from review 6

1. `test_push.py:239` - landed. `os.remove(self.log)` runs after `self.branch()` at `:241`. That call also fails
   loudly if `branch()` stops writing the log. Each subTest now asserts `assertFalse(os.path.exists(self.log))` at
   `:248`. The implementer's break moved `origin_url` above the timeout check, and it fails at `:248`, both as an
   item row and as the "runs no git" claim row.
2. `test_push.py:250` - landed. `:258` asserts the log is absent after both runs, the missing dir and no
   arguments. The break moved `origin_url` above the dir check, and it fails at `:258`.
3. `test_push.py:172` - landed. `done = self.push("topic")` and then `assertEqual(done.returncode, 128,
   done.stderr)` at `:173` come before the call count at `:174`. The break mapped 128 to 1, and it fails at
   `:173`.

## Acceptance criteria

1. Model passes on both impls, total, `origin.commit` the base tip: pass. The model is unchanged since review 6
   and `origin.commit` is c4a1099, which is still `origin/main`. The implementer's run was 68 OK over `test_push*.py`,
   which includes 27 x 2 model rows.
2. Reachable push once, rejected exits 1 with no retry: pass (`test_push.py:95`, `:198`).
3. SSH-failure retry: pass (model rows; `test_push.py:115`, `:260`, `:272`). The no-retry rows now assert the
   first status is 128 (`:173`).
4. HTTPS-form match same as the shell's: pass (`:131`, `:152`). Review 6's base-versus-port probe still applies,
   since `push.py` is unchanged.
5. Timeout `--kill-after=5 <limit>`, default 30, bad values exit 2 and run no git, missing dir exits 2, no
   argument exits 1: pass. "Run no git" is now checked against every git call (`:248`, `:258`).
6. `rebase.sh` pushes through `push.py`, and `test_rebase.py` is unchanged: pass. Nothing changed since review 6.
7. `push.sh` is gone, `script_cmd("push")` returns `.py`, `test_allow_coverage.py` passes: pass. allow coverage
   ran 20 OK in my lint run.
8. No prompt, doc, or template names `push.sh`: pass. Nothing changed since review 6.
9. Pre-existing tests keep their assertions; load budget and allow coverage pass: pass. The rework edits only
   tests the branch added, as review 6 required. Load budget ran 8 OK and allow coverage 20 OK.
10. No INVARIANTS.md regressions: pass.

## Invariants touched

No production or prompt file changed since review 6, so its results stand:
- Rules agree across agents: holds.
- Merging stays gated: holds.
- Plugin paths stay portable: holds.
- State upgrades are never skipped: holds.
- No owner answer is lost: holds.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- Review 6's notes still apply to `scripts/push.py`, which is unchanged: `origin_url` lets `FileNotFoundError`
  escape when git is not on PATH, and the attempt reads its stderr pipe to EOF.
- `:173` asserts that git exits 128 for each URL with no HTTPS form, under `GIT_SSH_COMMAND` exiting 255 and
  `GIT_TERMINAL_PROMPT=0`. That is git's generic fatal status, and it is stable across versions. It was checked
  on 2.43 only; a change on the CI runner would show as a loud failure, not a dead row.

## Coverage

- Reviewed: the delta `0d01f70..2b2e8c5` (`test_push.py`), plus the branch-wide test diff of `test_push.py`,
  each test read against the Bar.
- Lint: `commands.lint` passed via run.sh. shellcheck printed nothing.
- `mutation-items.sh check` over implementer reports 5 and 7 (no `--skip-hash`, since there is no
  acceptance-test report) exited 0 with no item lines. It skipped `models/push.json` as an unrecognized kind,
  and the model breaks were read in review 6.
- LSP: not available.
- UI inspection: not run, since the diff has no UI and `commands.preview` is empty.
- REPO.md Review checklist: Every diff and Scripts were applied in review 6, and the delta touches neither.
- Not run: acceptance tests (by rule).

## Verdict

verdict: APPROVE
tip: 2b2e8c5bf5bea4d0c1de4f56f9000c6c9d4e1bf0

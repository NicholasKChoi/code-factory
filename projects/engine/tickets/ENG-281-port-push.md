# ENG-281: Port push.sh to push.py

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents (prompts that name `push.sh` change together); Merging stays gated (Paths include `scripts/**`; the script pushes code branches and calls no `gh pr` command); Plugin paths stay portable; State upgrades are never skipped (Paths include `templates/**`; the ticket edits no template field, only comment text if one names `push.sh`, and no state format); No owner answer is lost (Paths include `bot/**`; the bot is searched for the name and not edited)
- **Unverified assumptions**: the `timeout` command is on `PATH` and exits 124 when it times out and 137 after `--kill-after` kills the child (the tests wrap it in a shim that logs its arguments, so they check the call, not the kill); `git push` exits 128 on a transport or SSH auth failure and 1 when the remote rejects the push (the tests use a git shim and an unreachable `GIT_SSH_COMMAND`, not a real remote); `gh auth git-credential` is only named in a `-c credential.helper` argument, never run by the tests
- **LOC estimate**: 80 (`scripts/push.py` about 75: argument and timeout checks, the attempt runner, the HTTPS-form match, the retry and error report; the `rebase.sh` call line and its comment text about 3; prompt and doc edits about 15; the model, its test, and test edits excluded)
- **Depends on**: ENG-264, ENG-266, ENG-268
- **On merge**: none
- **Source**: M7.1, M7.2, M7.6; `design/M7.md` Contracts "Ported script" and Behavior rules "port of `<name>`"; `plans/M7.md` row R and the port recipe

## Context

`push.sh` is the one place the factory pushes a code branch to origin, with a timeout and an HTTPS retry when SSH fails; the tech-lead, rebase, babysitter, and debugger agents, the debug pipeline, `rebase.sh`, and `run-pass.py` (state push) call it. M7 replaces every `scripts/*.sh` with a `.py` pinned by a state machine model, so this ticket ports `push` by the port recipe: model on the live `.sh`, then `push.py`, then callers, then delete the `.sh`. A port never fixes behavior, so every quirk of the `.sh` is kept.

## Scope

Pointers are to where to look. The milestone design owns the contract names; ENG-264 (model checker: `ModelCase`, model format, `Scratch.run` by extension, `Scratch.old_scripts`) and ENG-266 are used in their end state, and ENG-268 (migration 020, so the `python3 push.py` rule is installed in repos before the first call) must have landed.

1. **Model, on the live `.sh` first.** New `tests/acceptance/models/push.json` and `tests/acceptance/test_push_model.py` (`from modelcheck import ModelCase`, class with `MODEL = "push"`), written and passing on the live `scripts/push.sh` before `push.py` exists. `script` is `push`, `origin.path` is `scripts/push.sh`, `origin.commit` is the PR's base tip (`origin/main` when the work starts, advanced when the branch is rebased; review checks it). `kind`, the states, the inputs, and the rows are the implementer's, within these rules:
   - The model is total over the states and inputs it declares, and every row passes on both impls.
   - `exits` lists every code the header documents or the script can return: `0`, `1` (no checkout dir argument), `2` (a bad `CODE_FACTORY_PUSH_TIMEOUT`, a missing checkout dir), and the pass-through codes of the last attempt (`1` for a rejected push, `128` for a transport failure with no HTTPS form, and the retry's own failure code). Each appears in at least one row.
   - The worlds to distinguish are at least: a reachable origin; a rejected push; an SSH failure with an scp-style origin URL (retry runs and succeeds, retry runs and fails); an SSH failure with an origin URL that has no HTTPS form (no retry); a hang that ends in 124 or 137 (the existing `test_push.py` shim approach: `timeout` and `git` shims on `PATH`, `GIT_SSH_COMMAND` pointing at an unreachable or hanging command, `CODE_FACTORY_PUSH_TIMEOUT` set small); the bad-argument inputs. Timing is split into inputs that set the timeout variable, not left to chance.
   - A pattern naming the script uses `{script}`; no pattern holds a literal `push.sh` or the new `push.py` name. The no-argument usage row matches `usage: {script} <checkout dir>` only, since bash's `${1:?}` prefixes its message with a path and line number the `.py` does not reproduce.
2. **`scripts/push.py`** (new, stdlib only, `#!/usr/bin/env python3`, run as `python3 <path>`). The docstring is the old `push.sh` header with every `push.sh` changed to `push.py`, and nothing else changed. Behavior is the header's, as at the base:
   - Argument, exits, and the checkout-dir rules: no arguments exits `1` with a `usage: push.py <checkout dir> <git push arguments ...>` line on stderr and nothing run; a `CODE_FACTORY_PUSH_TIMEOUT` that is not a whole number of seconds of at least 1 exits `2` with `push.py: CODE_FACTORY_PUSH_TIMEOUT must be a whole number of seconds, got '<value>'`; a checkout dir that is not a directory exits `2` with `push.py: no checkout at <dir>`. The timeout check is a full match of `[1-9][0-9]*`: a value with a trailing newline is rejected, as the shell's anchored match rejects it. Default 30.
   - The first attempt is the command `timeout --kill-after=5 <limit> git -C <dir> push origin <args>`, run through the `timeout` found on `PATH` and the `git` found on `PATH` (not `subprocess`'s own timeout and not a hard-coded git path), so the tests' shims see the same calls as at the base. Its stderr is captured, not streamed. Success (exit 0) copies that stderr to stderr and exits `0`; the script writes nothing to stdout.
   - The retry runs only when the first status is `124`, `137`, or `128`, and origin's URL (`git config --get remote.origin.url`; empty when the command fails) has an HTTPS form: `git@<host>:<owner>/<repo>` or `ssh://git@<host>[:<port>]/<owner>/<repo>`, with a trailing `/` and a trailing `.git` stripped, the path being exactly two non-empty segments; it becomes `https://<host>/<owner>/<repo>.git`. The patterns accept and reject the same URLs as the shell's. Any other status, or a URL with no HTTPS form, copies the first attempt's stderr to stderr and exits with the first status, no retry.
   - The retry prints `push.py: push over SSH failed (status <rc>); retrying over HTTPS` to stderr, then runs the same `timeout ... git -C <dir>` command with `-c url.<https>.pushInsteadOf=<origin url>` and `-c credential.helper=!gh auth git-credential` before `push origin <args>`. The retry still pushes to the remote `origin`; origin's configured URL is unchanged. Success copies the second attempt's stderr to stderr and exits `0`. Failure prints `push.py: SSH attempt failed (status <rc>):`, the first attempt's stderr, `push.py: HTTPS attempt failed (status <rc2>):`, and the second attempt's stderr, all to stderr, and exits with `rc2`.
   - The git output text reaches stderr unchanged and in order, since `rebase.sh` reads it (its `push_error` takes the first line starting `error:`, `fatal:`, ` ! `, or `remote: error`).
   - A temp-dir cleanup is not needed in the module; the attempts' stderr may be held in memory or in files the script removes on every exit path.
3. **Callers**, per the port recipe:
   - Delete `scripts/push.sh`.
   - Prompt call lines and text that name `push.sh`: `agents/babysitter.md`, `agents/debugger.md`, `agents/rebase.md` (the call lines and the sentence "push only through `push.sh`"), `agents/tech-lead.md`, `pipelines/debug.md`, `commands/init.md` (the `--with-prs` list), `commands/manage.md` (the `--with-prs` list in Plugin script calls), `commands/upgrade.md` (the `push.sh` broad-rule sentence and the denied-push line in Permissions check), `references/manage/prs.md` (the Denied-call sentences). Each call line becomes `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/push.py" ...`, in the Plugin script calls shape. The edited prompts stay under their load-budget caps.
   - `scripts/rebase.sh`, a not-yet-ported shell caller: the call line becomes the new `python3 "$here/push.py"` form with the same arguments and the same `2>&1` capture, the fallback text `push.sh exited non-zero` becomes `push.py exited non-zero` (nothing in `scripts/`, `bot/`, or the tests parses it), and the header's mention of `push.sh` names `push.py`. No other `rebase.sh` line changes.
   - `scripts/checkout.sh`: the comment "same rule as push.sh" names the new `push.py`. No other line changes.
   - `scripts/run-pass.py` (state push) and every other Python caller go through `script_cmd` already and need no edit and no new test; the `script_cmd("push")` criterion and the existing `test_plugin_callers.py` row cover them. (respec 1)
   - Tests that name the script: `tests/acceptance/test_push.py` runs `scripts/push.py` (assertions kept; its text assertions take `push.py:`), `test_allow_coverage.py`'s example call of `push` becomes the `python3 ... push.py` form, and every other test that runs `push.sh`, copies it into a fake plugin dir, stubs it, or asserts a string with its name takes the new name with the assertion kept (the search at the base found these two; rule for any added by an earlier merge). `test_rebase.py` pushes through the real `rebase.sh` call line, so it must still pass unchanged.
   - Docs and comments made untrue, searched over `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`, `templates/`, `scripts/`, `bot/`, `hooks/`, `CLAUDE.md`, and the tests: the sites above are all that name `push.sh`, plus `scripts/allow.*` (the `--with-prs` text and rule table: the allow table already emits the `python3` rule for `push`, and its header text is ported by its own ticket, so no edit here). Frozen text stays: `migrations/*.md` and `migrations/*.sh` (migration 005 and others that name `push.sh` in text are not edited).
4. **Tests added.** `test_push_model.py`; and, in `test_push.py`, a case for a `CODE_FACTORY_PUSH_TIMEOUT` with a trailing newline (exit `2`, no git call) and, with `rebase.sh` calling the new `push.py`, nothing else new beyond what the criteria list.

**Out of scope:** `scripts/allow.*` and its tables; `migrations/*.sh` and `migrations/*.md`; any change to which statuses retry, to the timeout default, or to git's arguments; fixing quirks the model exposes (they go to BACKLOG.md as a follow-up); porting `rebase.sh`, `checkout.sh`, or any other script.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `test_push_model.py` passes on both impls (`sh` from the archived `origin.commit`, `py` the live file): every transition's exit code, stdout and stderr patterns, and resulting state hold on both, and the model is total (a pair neither covered nor marked impossible is a `ModelError`). `origin.commit` is the PR's base tip.
- [ ] `push.py` pushes a branch to a reachable origin with one `git push` call, exit `0`, empty stdout, and no retry; a push the remote rejects exits `1` with git's error text on stderr and no retry (`test_push.py`).
- [ ] SSH-failure retry: with an scp-style or `ssh://` origin and a first attempt that exits 128, `124`, or `137`, `push.py` runs exactly one retry with the `pushInsteadOf` and `credential.helper` options, prints the `retrying over HTTPS` line, and exits `0` when it succeeds; when it fails, stderr holds both attempts' status lines and both attempts' git output and the exit is the retry's status. With an origin URL that has no HTTPS form (a local path, `https://`, a three-segment path), or a first status of `1`, there is no retry and the first status is the exit. A test fails if the retry also runs on status `1`, or if the retry's failure exits with the first status.
- [ ] The HTTPS-form match: scp-style with and without `.git`, `ssh://` with and without a port, with a trailing `/`, and a path that is not exactly `<owner>/<repo>` give the same retry-or-not result as the archived `push.sh` (a table through the model or `test_push.py`; a test fails if a URL the shell rejects is retried or the reverse).
- [ ] `CODE_FACTORY_PUSH_TIMEOUT` is passed to `timeout` as `--kill-after=5 <limit>` on every attempt, default 30; `0`, a negative number, a non-number, and a number with a trailing newline each exit `2` with the message naming the value and run no git command; a missing checkout dir exits `2`, no argument exits `1` (`test_push.py`). A test fails if the call uses a Python-side timeout instead of the `timeout` command the shim logs.
- [ ] `rebase.sh`, run by `test_rebase.py` as it is at the base, force-pushes its children through `push.py` (its `git` log shows the `--force-with-lease=<child>:<tip>` push), prints the same `pushed <branch> <head> from <old>` lines, and on a rejected push stops with `push: <git's error line>`. The pre-existing assertions of `test_rebase.py` are unchanged.
- [ ] `scripts/push.sh` is gone: a test that runs `push.py` through `Scratch.run` passes with no `push.sh` in the plugin dir, and `script_cmd("push")` returns the `.py` form, which is what `run-pass.py`'s state push resolves through (the existing `test_plugin_callers.py` row for `run-pass.py` and `push` covers the caller). (respec 1) `test_allow_coverage.py` passes with the prompts' `python3 ... push.py` calls covered by the `--with-prs` rules.
- [ ] No prompt, doc, or template names `push.sh` as a script to run (no match under `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`, `templates/`), `migrations/` excluded.
- [ ] Pre-existing tests keep their assertions apart from the renames and the new-name text the Scope names; `python3 -m unittest discover -s tests/acceptance -p 'test_load_budget.py'` and `-p 'test_allow_coverage.py'` pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-22

- Underspecified: the `run-pass.py` state-push criterion described a case that already holds at the base.
- Changed: dropped that criterion and folded the coverage into the `script_cmd("push")` criterion; Scope no longer asks for a new state-push test.
- Branch work: none exists (no branch); nothing to preserve.

## Rework 1 - 2026-12-22 (review)
Source: reports/ENG-281-review-6.md; passed tips: none; bounced tip: 0d01f70aa41eb6ec63bdd04249bfa421b13c816e

### Required fixes
- [ ] tests/acceptance/test_push.py:238 - After `self.branch()` remove `self.log`, and in each subTest replace the check at `:246` with `self.assertFalse(os.path.exists(self.log))`, so the test checks that no git command at all runs. It must fail when `url = origin_url(checkout)` moves from `scripts/push.py:86` to above `scripts/push.py:73` (before: no log; after: one `config --get remote.origin.url` call logged).
- [ ] tests/acceptance/test_push.py:248 - Replace `:256` with `self.assertFalse(os.path.exists(self.log))`. It must fail when `url = origin_url(checkout)` moves from `scripts/push.py:86` to above `scripts/push.py:77` (before: no log; after: one `config --get remote.origin.url` call for `<root>/nowhere`).
- [ ] tests/acceptance/test_push.py:172 - Keep the result, `done = self.push("topic")`, and assert `self.assertEqual(done.returncode, 128, done.stderr)` before the call-count check at `:173`, as `test_push.py:192` does, so a row whose first attempt does not exit a retry status fails instead of passing dead.

# ENG-281 implementer report 5

- Ticket ENG-281, branch `eng-281-port-push`, tip `0d01f70aa41eb6ec63bdd04249bfa421b13c816e` (one commit on `origin/main` c4a1099), checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-281-port-push`.
- Prerequisites: `timeout`, `git`, python3 present; ENG-264/266/268 are in the base (modelcheck.py, plugin.py, migration 020 present).

## Files touched

- `scripts/push.py` (new): the port; docstring is the old header with `push.py`.
- `scripts/push.sh`: deleted.
- `tests/acceptance/models/push.json` (new): total model, 4 worlds x 5 push inputs + 7 argument inputs; `origin.commit` is c4a1099df1b306d8d2d0c2dd2762187f0e46f759 (the base tip).
- `tests/acceptance/test_push_model.py` (new): `PushModel(ModelCase)` with a scripted `git` shim.
- `tests/acceptance/test_push.py`: runs `scripts/push.py`; new cases (below).
- `tests/acceptance/test_allow_coverage.py`: example push call is the `python3 ... push.py` form.
- `scripts/rebase.sh`: call line is `python3 "$here/push.py"`, fallback text and header mention name `push.py`. `scripts/checkout.sh`: comment names `push.py`.
- `agents/babysitter.md`, `debugger.md`, `rebase.md`, `tech-lead.md`, `pipelines/debug.md`, `commands/init.md`, `commands/manage.md`, `commands/upgrade.md`, `references/manage/prs.md`: call lines and names changed to `push.py`.

## Tests run

- `test_push` 14 OK, `test_push_model` 54 OK (27 transitions x sh from the archived commit, py), `test_rebase` 38 OK unchanged, `test_allow_coverage` 20 OK, `test_load_budget` 8 OK, `test_plugin_callers` 3 OK, `test_modelcheck` 35 OK, bot unit 163 OK (66 skipped, discord.py absent).
- Model transitions were first written and passing on the live `push.sh` (before `push.py` existed). Invariants encoded: no retry on status 1 or with no HTTPS form; retry on 124/137/128; the retry's status is the exit; both attempts' output and status lines in order; timeout validation order (timeout before dir); empty dir argument is the usage error; trailing-newline timeout rejected.
- Acceptance spec files added or edited: none (unit-style acceptance tests only).
- Pre-existing tests edited: `test_push.py` (all tests: the script path `scripts/push.sh` -> `scripts/push.py` via a `SCRIPT` constant; shim: a `first-ignores-term` flag branch added to the git shim, applying to `push` calls only); `test_allow_coverage.py:test_base_rules_cover_the_prompt_scripts_and_push_and_rebase_need_with_prs`: the call string names `python3 ... push.py`, assertions kept (ticket Scope 3, tests that name the script).
- Pinned outputs: none beyond the model's fake-git lines.

## Doc claims

- `scripts/push.py` docstring: the old header verbatim with `push.sh` -> `push.py`.
- Comment in `attempt` ("timeout kills its own process group after the hard kill, so the shell saw 137 where subprocess reports the signal as a negative number"): true, observed: the sh run prints bash's `Killed` job line and exits 137; the `no-negative-map` break returns 247 in `test_push.py:266`.
- Prompt edits are renames of the script name in call lines and sentences.

## Quirks kept and found (not fixed)

- bash prints a `... Killed timeout --kill-after=5 ...` job line to stderr when the hard kill happens; `push.py` does not reproduce it. The model uses a git shim that exits 137 itself, so both impls match; `test_push.py` pins the real hard-kill path for status and retry only. Backlog candidate (port keeps rule, no fix needed).
- An empty `CODE_FACTORY_PUSH_TIMEOUT` means the default 30 (`${:-30}`); an empty checkout dir is the usage error (`${1:?}`). Both kept in `push.py`; the empty timeout has no model input (it would need a 30 s default run in the hang worlds) and no test.

## Mutation checks

`at 0d01f70aa41eb6ec63bdd04249bfa421b13c816e a66a282f0b23dd8d` is the line of the final `mutation-items.sh` run. Breaks ran in the `mutate-281` scratch (`checkout.sh scratch ... mutate-281 eng-281-port-push eng-281-port-push`); no provisioning needed (stdlib only, no codegen). `tree-record.sh` on the task checkout before and after: empty listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times (matches). Scratch removed.

| item | break | alternative | failing assertion |
|------|-------|-------------|-------------------|
| tests/acceptance/test_push.py:152 | `https_form` returns a URL for every input | retry on every URL | tests/acceptance/test_push.py:173 |
| claim tests/acceptance/test_push.py:152 urls without an https form | `https_form` returns a URL for `git@example.test:repo.git` (one break per row, all 10 rows run) | accept the URL | tests/acceptance/test_push.py:173 |
| claim tests/acceptance/test_push.py:152 are not retried | `https_form` accepts every URL | retry | tests/acceptance/test_push.py:173 |
| tests/acceptance/test_push.py:168 | per URL (10 rows): `https_form` returns a URL for exactly that URL; the failing subTest names that origin each time | accept that URL | tests/acceptance/test_push.py:173 |
| tests/acceptance/test_push.py:173 | `https_form` accepts the URL under test | retry | tests/acceptance/test_push.py:173 |
| tests/acceptance/test_push.py:175 | slash strip removed (scripts/push.py `path = path[:-1] ...`) | no strip | tests/acceptance/test_push.py:181 |
| claim tests/acceptance/test_push.py:175 trailing slash stripped | slash strip removed | no strip | tests/acceptance/test_push.py:181 |
| claim tests/acceptance/test_push.py:175 before the retry | `.git` strip removed (the slash is stripped, the retry URL is wrong) | no `.git` strip | tests/acceptance/test_push.py:182 |
| tests/acceptance/test_push.py:181 | slash strip removed (no retry runs) | no strip | tests/acceptance/test_push.py:181 |
| tests/acceptance/test_push.py:182 | `.git` strip removed | no strip | tests/acceptance/test_push.py:182 |
| tests/acceptance/test_push.py:238 | timeout regex made `re.match(r"[1-9][0-9]*$")` (accepts `5\n`) | the shell-unlike match | tests/acceptance/test_push.py:243 |
| claim tests/acceptance/test_push.py:238 not a whole number rejected | `limit` forced to 30 for `0` | accept 0 | tests/acceptance/test_push.py:243 |
| claim tests/acceptance/test_push.py:238 runs no git | an `attempt` call added before the error message | run git first | tests/acceptance/test_push.py:246 |
| tests/acceptance/test_push.py:241 | per value (5 rows): `limit` forced to 30 for exactly that value (`0`, `-3`, `soon`, `5\n`, `1.5`); each fails its own subTest | accept that value | tests/acceptance/test_push.py:243 |
| tests/acceptance/test_push.py:243 | the error branch returns 3 | exit 3 | tests/acceptance/test_push.py:243 |
| tests/acceptance/test_push.py:244 | message text changed to `must be a number` | wrong text | tests/acceptance/test_push.py:244 |
| tests/acceptance/test_push.py:246 | `attempt(...)` before the error message | git runs | tests/acceptance/test_push.py:246 |
| tests/acceptance/test_push.py:248 | missing-dir branch returns 3 | exit 3 | tests/acceptance/test_push.py:251 |
| claim tests/acceptance/test_push.py:248 missing checkout | message `no dir at` | wrong text | tests/acceptance/test_push.py:252 |
| claim tests/acceptance/test_push.py:248 no arguments | usage branch returns 2 | exit 2 | tests/acceptance/test_push.py:254 |
| claim tests/acceptance/test_push.py:248 runs no git | `attempt(...)` before the missing-dir message | git runs | tests/acceptance/test_push.py:256 |
| tests/acceptance/test_push.py:251 | missing-dir branch returns 3 | exit 3 | tests/acceptance/test_push.py:251 |
| tests/acceptance/test_push.py:252 | message `no dir at` | wrong text | tests/acceptance/test_push.py:252 |
| tests/acceptance/test_push.py:254 | usage branch returns 2 | exit 2 | tests/acceptance/test_push.py:254 |
| tests/acceptance/test_push.py:255 | usage text `usage: pusher <checkout` | wrong text | tests/acceptance/test_push.py:255 |
| tests/acceptance/test_push.py:256 | `attempt(...)` before the missing-dir message | git runs | tests/acceptance/test_push.py:256 |
| tests/acceptance/test_push.py:258 | `--kill-after=1` | shorter hard kill | tests/acceptance/test_push.py:265 |
| claim tests/acceptance/test_push.py:258 hard kill after timeout | `--kill-after=1` | shorter kill | tests/acceptance/test_push.py:265 |
| claim tests/acceptance/test_push.py:258 status 137 | retry message prints `status ?` | no status | tests/acceptance/test_push.py:268 |
| claim tests/acceptance/test_push.py:258 retried | a second retry attempt added | two retries | tests/acceptance/test_push.py:267 |
| tests/acceptance/test_push.py:265 | `--kill-after=1` | shorter kill | tests/acceptance/test_push.py:265 |
| tests/acceptance/test_push.py:266 | retry success returns 1 | wrong exit | tests/acceptance/test_push.py:266 |
| tests/acceptance/test_push.py:267 | a second retry attempt added | two retries | tests/acceptance/test_push.py:267 |
| tests/acceptance/test_push.py:268 | message `(status ?)` | no status | tests/acceptance/test_push.py:268 |

Model (`models/push.json`, not listed by `mutation-items.sh`): each break below failed the named transitions' own exit or stderr check: retry on 1 (`*_rejected` rows); retry failure exits with the first status (`scp_retry_rejected_*`, `ssh_url_retry_down_*`); `re.match ...$` timeout (`newline_timeout`); empty dir accepted (`empty_dir`); dir check before timeout check (`bad_timeout_missing_dir`); port dropped from the ssh pattern (`ssh_url_retry_down_*`); `.git` strip dropped (`scp_retry_ok_*`); 124, 137, or 128 removed from the retry set (`*_hang`, `*_killed`, `*_transport_fail`); failure-output order swapped (`scp_retry_rejected_hang`, `_killed`); credential option dropped, silent retry success, retry note on stdout (`scp_retry_ok_*`); the `timeout` command replaced by a Python-side call (every `*_hang` row errors); the negative-status mapping removal is caught only by `test_push.py:266`; the 30 s default changed to 60 is caught only by `test_push.py` `test_default_timeout_is_30_seconds` (pre-existing). Two cases the model does not catch but `test_push.py` does: the three-segment path (`three-segments` break) and the slash strip.

## Clean

- Codegen, build: not set. Lint (`commands.lint` run through `run.sh`): passes (py_compile, bash -n, shellcheck skipped if absent, `test_allow_coverage`, `test_load_budget`, `migration-check`). `git diff --stat origin/main`: 17 files, nothing outside the Scope; no tool-made changes.

## Invariant check

Merging stays gated: `push.py` calls no `gh pr`; Plugin paths stay portable: call lines use `${CLAUDE_PLUGIN_ROOT}`; Rules agree across agents: every prompt naming `push.sh` changed (grep over `agents commands pipelines references docs README.md templates scripts bot hooks CLAUDE.md tests` finds `push.sh` only in `push.json`'s `origin.path`); State upgrades and bot: no template field or bot file touched.

## Unverified assumptions added

None added to the ticket (the ticket lists `timeout` 124/137, git 128/1, and `gh auth git-credential`); the tests rely on the listed behaviors through shims.

## Defects fixed in code this ticket adds

- `push.py` `attempt`: a hard-killed attempt gives `subprocess` returncode -9, which would exit 247 instead of the shell's 137; mapped to `128 - status`; covered by `test_hard_kill_after_timeout_is_status_137_and_retried`.

## Out-of-scope findings

None.

## Verdict

verdict: needs_review
tip: 0d01f70aa41eb6ec63bdd04249bfa421b13c816e

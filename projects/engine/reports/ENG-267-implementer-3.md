# ENG-267 implementer report

- Ticket: ENG-267 (Port allow.sh to allow.py with both rule forms; resolve the script calls in migrations 001 and 005)
- Branch: `eng-267-allow-py`
- Tip: `fcd2b0b90e70872e2aecc4f98a9d754a24c13e29`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-267-allow-py`
- Base: `origin/main` 7394354966d968f245c2a1d55e315537588ea7e6 (also the model's `origin.commit`)

Commits: 327ce3b (feature), fb69734, 4db1815, fcd2b0b (test tightening found during the mutation checks).

Port order followed: `models/allow.json` and `test_allow_model.py` were written first and passed on the live `scripts/allow.sh` (10 sh transition tests OK; the only failure was the "allow.sh is gone" test, which is expected to fail at that point). Then `allow.py` was added (21 tests OK, sh and py), then `allow.sh` was deleted (21 OK, with sh now the copy archived at origin.commit), then the callers were switched.

## Files touched

- `scripts/allow.py` (new, mode 755): the port. It has one BASE / WITH_RUN / WITH_PRS / WITH_MERGE table of base names. Each name gets a python3 rule always (`RENAMES` from `plugin`) and a bash rule only while `<scripts>/<name>.sh` is a file. It gets the scripts dir from `abspath(__file__)`, runs `locate` through `plugin.script_cmd`, keeps the merge, atomic `.tmp` + `os.replace`, and network steps, and keeps the same exit codes.
- `scripts/allow.sh`: deleted.
- `migrations/001-state-clone.sh`: a `resolve` function (if/else: `<name>.py` with python3 when it is a file, else `<name>.sh` with bash), used for migrate-state, code-repo, and init-state. Header line added.
- `migrations/005-task-clones.sh`: the same `resolve`, used for code-repo, allow, and checkout (`exec "${cmd[@]}" convert`). The `cleanup:` line prints `${cmd[0]} '${cmd[1]}'`. The header now says "allow" instead of "allow.sh" and states the resolution. The opt-in regexes are unchanged.
- `scripts/drive-loop.sh`: the header comment, and the proxy-refused `printf`, which now reads `run python3 %s/scripts/allow.py --with-network %s`.
- `commands/init.md`, `commands/manage.md`, `commands/upgrade.md`, `agents/retro.md`, `references/common.md`, `docs/guide.md`: `allow.sh` became `allow.py`, the printed commands use `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/allow.py"`, and the "rule allow would write" definitions now state the form and both forms.
- `tests/acceptance/models/allow.json` (new): the model.
- `tests/acceptance/test_allow_model.py` (new): `AllowModel(ModelCase)` and `ModelOriginTest`.
- `tests/acceptance/test_state_clone_migration.py` (new): the `FakePlugin` helper and the resolver tests for 001.
- `tests/acceptance/test_task_clones_migration.py`: the allow-failure setup and its expected text, plus a new `MigrationResolverTest` for 005.
- `tests/acceptance/test_allow.py`: path switch and unknown-flag text, plus new classes `AllowBothFormsTest`, `AllowMergeTest`, `AllowFailureTest`, `AllowLocateTest`.
- `tests/acceptance/test_allow_coverage.py`: path switch, `EXEMPT` key, a problem-message word, and the new `test_pinned_shapes_hold_in_both_interpreters`.
- `tests/acceptance/test_checkout.py`, `test_checks_evidence.py`, `test_link.py`, `test_merge_message.py`, `test_pass_context.py`, `test_retro_gather.py`, `test_simplify_proof.py`, `test_upgrade_plan.py`, `test_verdict.py`: `"scripts/allow.sh"` became `"scripts/allow.py"`.
- `tests/acceptance/test_drive_loop.py`: the `ProxyRefusedTest` stop-text assertion.

## Tests run

- Full acceptance suite, `bash scripts/test-parallel.sh` at 327ce3b: 100/100 modules passed (257 s).
- At the final tip, after the test-only follow-up commits, `test-parallel.sh test_allow test_allow_model test_allow_coverage test_state_clone_migration test_task_clones_migration test_modelcheck`: 6/6 modules passed. Counts: test_allow 23 OK, test_allow_model 21 OK, test_allow_coverage 20 OK, test_state_clone_migration 2 OK, test_task_clones_migration 42 OK.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 163 run, OK (66 skipped: discord.py is absent, as REPO.md Tooling gaps says).
- `test_load_budget.py` and `test_allow_coverage.py` pass (both are part of lint).

Invariants the new tests encode:
- **Counterparts.** Every rule the archived `allow.sh` prints has its counterpart, and nothing else is printed. This is checked for each of the five flag sets. No rule names `run.py`.
- **Bash rule tied to the `.sh`.** A bash rule exists only while its `.sh` file exists, and the python3 rule always exists. Shown in a temp scripts dir, with `graph.sh` added between two runs.
- **Rule paths.** Rule paths are the invocation path through a symlink, for both the archived sh and the py.
- **Merge.** Existing entries, unrelated keys, other-path rules, and `Bash(true)` are kept, in order, unedited and not duplicated. The python3 rules are added. A rerun adds 0, leaves the file byte-identical, and leaves no `.tmp`.
- **Failures.**
  - A wrong-typed `sandbox`, `sandbox.network`, or `sandbox.network.allowedDomains` exits 1 with no stdout and the key path on stderr.
  - An unknown flag (also with `--print`) exits 2 with the exact stderr and writes nothing.
  - Invalid JSON exits non-zero and leaves the file unchanged with no `.tmp`.
  - A repo-dir that is not a git repo exits non-zero and creates nothing.
- **Locate.** `locate` is resolved per form (only `.py`, only `.sh`) and run from repo-dir, and its output names the state-dir rules. A failing locate passes its exit code through, writes nothing, and its stderr reaches the caller.
- **Pinned shapes.** For both interpreters: serve `stop`/`status`, plus `start` only with `--with-run`; question-bot `start` only; locate with no wildcard.
- **Migration resolution.** 001 and 005 resolve each call: `.py` only runs python3, `.sh` only runs bash, and with both only the `.py` runs. A failing `.py` is not followed by the `.sh`: 001 stops with that `.py`'s code, and 005 keeps convert's code and prints a `cleanup:` line naming `python3 '<scripts>/allow.py'`.
- **Model.** The model passes on both impls, and `scripts/allow.sh` is absent.

No acceptance spec beyond the files above was added. Every new test is in `tests/acceptance/` and was run as a single module. Commands:
- `python3 -m unittest discover -s tests/acceptance -p test_<name>.py` (each OK).
- `bash scripts/test-parallel.sh <modules>` (OK).

## Pre-existing tests edited

Allowed by Scope 3 "Tests that run the script switch to the new `scripts/allow.py`, assertions kept", and by criterion 69:
- **Path switch only, assertions kept:**
  - `test_allow.py`: `AllowNetworkTest.allow`, `AllowPrintTest.run_allow`, `test_print_does_not_change_unknown_flag_handling` (path), `RunPassAllowTest`, `DriverHandoffAllowTest`, `PythonScriptAllowTest`.
  - `test_checkout.py`: `InstallDocsTest` (5 tests).
  - `test_checks_evidence.py`: `test_plain_allow_adds_the_checks_evidence_rule`.
  - `test_link.py`: `test_allow_prints_a_rule_matching_a_link_call`.
  - `test_merge_message.py`: `test_plain_allow_adds_the_merge_message_rule`.
  - `test_pass_context.py`: `test_base_group_allows_pass_context_and_drive_cost`.
  - `test_retro_gather.py`: `test_base_group_allows_retro_gather`.
  - `test_simplify_proof.py`: `test_plain_allow_adds_the_simplify_proof_rule`.
  - `test_upgrade_plan.py`: `test_plain_allow_adds_rules_for_the_auto_upgrade_scripts`.
  - `test_verdict.py`: `test_plain_allow_adds_the_verdict_rule`.
  - `test_allow_coverage.py`: `AllowCoverageTest.printed`, `test_code_repo_rule_is_in_the_base_group_and_written_to_settings`.
- **Text changes the ticket names:**
  - `test_allow.py:test_print_does_not_change_unknown_flag_handling`: the expected text is now `allow.py: unknown flag --with-everything` (the unknown-flag text exception).
  - `test_allow_coverage.py` `EXEMPT`: the key `allow.sh` became `allow.py` (Scope 3, criterion 67).
  - `test_allow_coverage.py` `problems()`: the message "no allow.sh rule matches" became "no allow rule matches". This is a string in a helper, not an assertion; no test asserts it.
- **005 failure setup and `cleanup:` text** (`test_task_clones_migration.py:Migration.test_allow_failure_prints_the_cleanup_command_and_still_converts`): the python3 PATH stub is gone. Allow is now made to fail by making `settings.local.json.tmp` a directory. The expected `cleanup:` line names `python3 '<scripts>/allow.py'`. This is the Scope 3 exception for the cleanup text and its failure setup.
- **Drive-loop stop text** (`test_drive_loop.py:ProxyRefusedTest.test_proxy_refused_pass`): `assertIn("/scripts/allow.sh --with-network ")` became `assertIn(" run python3 <realpath plugin root>/scripts/allow.py --with-network ")`, and `assertNotIn("allow.sh")` was added. Criterion 66 allows this.

## Doc claims

- `scripts/allow.py` docstring, checked against `allow.py`:
  - "The base group, always allowed, is the BASE table below": `BASE`.
  - "Each script in a group gets a `Bash(python3 <scripts>/<name>.py ...)` rule always (`run` as run-command.py), whether or not that `.py` exists yet, and a `Bash(bash <scripts>/<name>.sh ...)` rule only while <scripts>/<name>.sh is a file": `script_rules`, using `plugin.RENAMES` and `os.path.isfile`.
  - "<scripts> is the directory this script was invoked from, with `..` normalized and symlinks kept": `SCRIPTS = os.path.dirname(os.path.abspath(__file__))`.
  - "--with-run also allows run and serve start"; "--with-prs allows pr ..., push ..., rebase ..., and rebases.py"; "--with-merge allows merge": `WITH_RUN`, `WITH_PRS`, `WITH_MERGE`. Here only the script names lost `.sh`, because both forms are now granted.
  - "It exits 1 and writes nothing when sandbox, sandbox.network, or sandbox.network.allowedDomains holds a value of the wrong type, with stderr `allow.py: <settings>: <key path> is <value, cut to 40 chars>, not a JSON object|array; nothing written`": `read_settings`, which raises `Exit(1, ...)` before `merge` writes.
  - "--print prints every rule the run would grant, both forms, one per line": `main` prints `rule_set` and returns before `merge`.
  - "an unknown flag exits 2 with stderr `allow.py: unknown flag <flag>`": `parse`.
  - "A settings file that is not valid JSON, a repo-dir that is not a git repo, or a failing `locate` exits non-zero before any write, with the failing command's message on stderr": `read_settings` (JSON: `allow.py: <path>: not valid JSON: <err>`), and `output_of`, which leaves stderr uncaptured and raises `Exit(returncode)` before `merge`.
  - "a settings file that cannot be written exits 1 with stderr `allow.py: <settings>: cannot write: <reason>`": the `except OSError` in `merge`.
  - "Exit 0 on success": `__main__`.
  - All other docstring text is the `allow.sh` header with `allow.sh` changed to `allow.py`, `rules=(...)` changed to BASE, and `network_hosts` changed to NETWORK_HOSTS.
- `migrations/001-state-clone.sh` and `005-task-clones.sh` headers: "Each script call runs <name>.py with python3 when that file exists, else <name>.sh with bash." This is `resolve()` (`[[ -f ]]`), and every call goes through it. The 005 header also says "allow runs first to add the checkout rules ... a `cleanup:` line gives the command it ran": the `cleanup:` echo prints `${cmd[0]} '${cmd[1]}'`.
- `scripts/drive-loop.sh` header: "the stop line names python3 allow.py --with-network". This is the `printf` at the proxy-refused stop.
- `commands/init.md`: "(`allow.py --print` lists them: a `python3` rule for each script, and a `bash` rule while its `.sh` exists)". This is `script_rules`.
- `commands/manage.md` Denied call: "the exact entry `allow.py` would write for it now in the denied call's form (it writes a `python3` rule for each script and a `bash` rule while its `.sh` exists)". This is `script_rules`. The other manage.md lines only replace the name: "the two files `allow.py` writes" (`main` settings choice), and the handoff command `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/allow.py" [flag] ...`.
- `commands/upgrade.md`:
  - "in the checked rule's form (`python3` or `bash`)", and "(...; a `python3` rule for each script, and a `bash` rule while its `.sh` exists)": `script_rules`.
  - "skip the `merge-message` lookups, and skip the `checks-evidence` ones too": both forms are printed.
  - "`question-bot`'s current rules are its `start` entries": BASE `("question-bot", " start *")` in both forms.
  - "So a gap of only `checks-evidence` or `merge-message` rules prints plain `allow.py`": both names are in BASE.
  - "`allow.py` is idempotent": `added = [r for r in rules if r not in allow]`, and the rerun test.
- `agents/retro.md` (twice), `references/common.md`, `docs/guide.md`: the name changed only. In guide.md the command is now `python3 scripts/allow.py --with-network [--user] <repo>`.

## Pinned outputs

None. The ticket pins no engine return values. The model's stdout patterns pin the host list, which is `NETWORK_HOSTS` and is the same in the archived sh.

## Mutation checks

The table was built from this `mutation-items.sh` run (checkout against `origin/main`), after the last test edit (fcd2b0b): `at fcd2b0b90e70872e2aecc4f98a9d754a24c13e29 9e77212c763da29e`. The run before the serve-assertion rewrite printed the same items, except that `test_allow_coverage.py` 224/225/226 became 225/227/228. Those three items were re-run at fcd2b0b. Items whose line or text did not change were run at 4db1815 and were not re-run.

How the checks ran:
- All checks ran in the scratch `mutate-ENG-267`, created with `checkout.sh scratch ... mutate-ENG-267 eng-267-allow-py eng-267-allow-py`, once at 4db1815 and again at fcd2b0b. The task checkout was clean, so nothing was copied into the scratch.
- Provisioning: none needed. Everything is stdlib, there is no `commands.codegen`, and the model's history commit was present in the scratch (`git cat-file -e` OK).
- Each break was applied by `/tmp/implementer-ENG-267/mutate.py`. That script runs the one test with `python3 -m unittest <id>` from `tests/acceptance`, takes the innermost test-file frame of each FAIL, then runs `git checkout -- <file>` and `git diff --exit-code`.
- `tree-record.sh` on the task checkout gave `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, with an empty status listing, before each scratch and after the final removal. The before and after records match.

In the table, `allow.py:script_rules` and similar cells name the production function changed. All test paths are under `tests/acceptance/`.

| item | break (file:line, change) | rejected alternative | failing assertion |
|---|---|---|---|
| tests/acceptance/test_allow.py:170 | scripts/allow.py:parse, message `allow.py:` -> `allow.sh:` | | test_allow.py:170 |
| tests/acceptance/test_allow.py:247 | allow.py `WITH_MERGE = ()` (fails the --with-merge and all-three rows) | | test_allow.py:252 |
| tests/acceptance/test_allow.py:251 | allow.py:script_rules, `{plugin.RENAMES.get(name, name)}.py` -> `{name}.py` | | test_allow.py:251 |
| tests/acceptance/test_allow.py:252 | allow.py:script_rules, `.sh` existence check -> `if True:` | both forms always, whatever exists | test_allow.py:252 |
| claim tests/acceptance/test_allow.py:244 every archived rule has its counterparts | allow.py:script_rules, python3 rule append -> `pass` | | test_allow.py:252 |
| claim tests/acceptance/test_allow.py:244 nothing else is printed | allow.py:rule_set, an extra `Glob(...)` state rule | | test_allow.py:252 |
| tests/acceptance/test_allow.py:264 | allow.py:script_rules, `.sh` check -> `if True:` | | test_allow.py:264 |
| tests/acceptance/test_allow.py:265 | allow.py:script_rules, `.sh` check -> `if False:` | | test_allow.py:265 |
| tests/acceptance/test_allow.py:266 | allow.py:script_rules, `.sh` check -> any `.sh` in the dir | bash rule when any `.sh` exists | test_allow.py:266 |
| claim tests/acceptance/test_allow.py:254 a bash rule is printed only while its sh exists | allow.py:script_rules, `.sh` check -> `if True:` | | test_allow.py:264 |
| tests/acceptance/test_allow.py:277 | allow.py:rule_set, `script_rules(BASE)` -> `script_rules(())` | | test_allow.py:277 |
| tests/acceptance/test_allow.py:278 | allow.py `SCRIPTS`, `abspath` -> `realpath` | resolve() the symlink | test_allow.py:278 |
| claim tests/acceptance/test_allow.py:268 rules name the invocation path through a symlink | allow.py `SCRIPTS`, `abspath` -> `realpath` | resolve() the symlink | test_allow.py:278 |
| tests/acceptance/test_allow.py:295 | allow.py:read_settings, keep only `permissions` | | test_allow.py:295 |
| tests/acceptance/test_allow.py:296 | allow.py:merge, `allow.extend(added)` -> `allow[:] = added` | replace instead of merge | test_allow.py:296 |
| claim tests/acceptance/test_allow.py:287 merge keeps existing entries | allow.py:merge, `allow[:] = added` | | test_allow.py:296 |
| tests/acceptance/test_allow.py:297 | allow.py:merge, `added = list(rules)` (no dedupe) | | test_allow.py:297 |
| tests/acceptance/test_allow.py:298 | allow.py:script_rules, python3 rule append -> `pass` | | test_allow.py:298 |
| claim tests/acceptance/test_allow.py:287 adds both forms | allow.py:script_rules, python3 rule append -> `pass` | | test_allow.py:298 |
| tests/acceptance/test_allow.py:299 | allow.py:merge, count `len(added)` -> `len(rules)` | | test_allow.py:299 |
| tests/acceptance/test_allow.py:300 | allow.py:merge, `for r in added` -> `for r in rules` | | test_allow.py:300 |
| tests/acceptance/test_allow.py:304 | allow.py:merge, Read rules re-added on every run | | test_allow.py:304 |
| tests/acceptance/test_allow.py:306 | allow.py:merge, writes `data["runs"] += 1` before the write | | test_allow.py:306 |
| claim tests/acceptance/test_allow.py:287 a rerun is byte identical | allow.py:merge, the `runs` counter | | test_allow.py:306 |
| tests/acceptance/test_allow.py:307 | allow.py:merge, `os.replace` -> copy tmp to path | copy, not atomic replace | test_allow.py:307 |
| tests/acceptance/test_allow.py:318 | allow.py:read_settings, only `sandbox` type-checked (fails the network and allowedDomains rows) | | test_allow.py:323 |
| tests/acceptance/test_allow.py:322 | allow.py:read_settings, `Exit(1` -> `Exit(2` | | test_allow.py:322 |
| claim tests/acceptance/test_allow.py:315 exits 1 | allow.py:read_settings, `Exit(1` -> `Exit(2` | | test_allow.py:322 |
| claim tests/acceptance/test_allow.py:315 with no stdout | allow.py:read_settings, prints `added 0 rule(s)` before raising | | test_allow.py:322 |
| tests/acceptance/test_allow.py:323 | allow.py:read_settings, drop `; nothing written` | | test_allow.py:323 |
| tests/acceptance/test_allow.py:327 | allow.py:parse, unknown flag accepted when `--print` was seen (fails the `--print --bogus` row) | | test_allow.py:329 |
| tests/acceptance/test_allow.py:329 | allow.py:parse, `Exit(2` -> `Exit(1` | | test_allow.py:329 |
| claim tests/acceptance/test_allow.py:325 exits 2 | allow.py:parse, `Exit(2` -> `Exit(1` | | test_allow.py:329 |
| claim tests/acceptance/test_allow.py:325 writes nothing | allow.py:parse, writes `.claude/settings.local.json` before raising | | test_allow.py:329 |
| tests/acceptance/test_allow.py:336 | allow.py:read_settings, invalid JSON -> `data = {}` | | test_allow.py:336 |
| claim tests/acceptance/test_allow.py:332 invalid json exits non zero | allow.py:read_settings, invalid JSON -> `data = {}` | | test_allow.py:336 |
| tests/acceptance/test_allow.py:337 | allow.py:read_settings, message without the path | | test_allow.py:337 |
| tests/acceptance/test_allow.py:339 | allow.py:read_settings, `open(path)` -> `open(path, "w+")` | | test_allow.py:339 |
| claim tests/acceptance/test_allow.py:332 leaves the file | allow.py:read_settings, `open(path, "w+")` | | test_allow.py:339 |
| tests/acceptance/test_allow.py:340 | allow.py:read_settings, creates `<path>.tmp` before parsing | | test_allow.py:340 |
| tests/acceptance/test_allow.py:346 | allow.py:output_of, on failure `return ""` | | test_allow.py:346 |
| claim tests/acceptance/test_allow.py:342 not a git repo exits non zero | allow.py:output_of, `return ""` | | test_allow.py:346 |
| tests/acceptance/test_allow.py:347 | allow.py:output_of, `stderr=subprocess.DEVNULL` | | test_allow.py:347 |
| tests/acceptance/test_allow.py:348 | allow.py:main, `os.makedirs(".claude")` after chdir | | test_allow.py:348 |
| claim tests/acceptance/test_allow.py:342 creates nothing | allow.py:main, `os.makedirs(".claude")` | | test_allow.py:348 |
| tests/acceptance/test_allow.py:368 | allow.py:main, locate always `[sys.executable, locate.py]` (fails the sh row) | | test_allow.py:376 |
| tests/acceptance/test_allow.py:376 | allow.py:main, locate hard-coded `["bash", locate.sh]` (fails the py row) | the base's fixed `bash locate.sh` | test_allow.py:376 |
| claim tests/acceptance/test_allow.py:365 as py or sh | allow.py:main, `["bash", locate.sh]` | the base's fixed `bash locate.sh` | test_allow.py:376 |
| tests/acceptance/test_allow.py:378 | allow.py:main, `os.chdir(SCRIPTS)` before locate | | test_allow.py:378 |
| claim tests/acceptance/test_allow.py:365 locate runs from repo dir | allow.py:main, `os.chdir(SCRIPTS)` | | test_allow.py:378 |
| tests/acceptance/test_allow.py:379 | allow.py:rule_set, `(/{factory}/**)` -> `({factory}/**)` | | test_allow.py:379 |
| claim tests/acceptance/test_allow.py:365 names the state dir rules | allow.py:rule_set, drop the leading slash | | test_allow.py:379 |
| tests/acceptance/test_allow.py:385 | allow.py:output_of, `Exit(done.returncode)` -> `Exit(1)` | | test_allow.py:385 |
| claim tests/acceptance/test_allow.py:381 ends the run with its code | allow.py:output_of, `Exit(1)` | | test_allow.py:385 |
| claim tests/acceptance/test_allow.py:381 writes nothing | allow.py:output_of, `return ""` (failure ignored) | | test_allow.py:385 |
| tests/acceptance/test_allow.py:386 | allow.py:output_of, `stderr=subprocess.DEVNULL` | | test_allow.py:386 |
| tests/acceptance/test_allow_coverage.py:221 | allow.py:script_rules, python3 serve rules tail ` *` (python3 row); bash serve rules tail ` *` (bash row) | | test_allow_coverage.py:223 |
| claim tests/acceptance/test_allow_coverage.py:218 pinned shapes hold in both interpreters | allow.py:script_rules, python3-only serve tail ` *` | | test_allow_coverage.py:223 |
| tests/acceptance/test_allow_coverage.py:223 | allow.py BASE, drop `("serve", " status *")` | | test_allow_coverage.py:223 |
| tests/acceptance/test_allow_coverage.py:225 | allow.py `WITH_RUN`, drop `serve start` | | test_allow_coverage.py:225 |
| tests/acceptance/test_allow_coverage.py:227 | allow.py BASE, question-bot tail `" *"` | | test_allow_coverage.py:227 |
| tests/acceptance/test_allow_coverage.py:228 | allow.py BASE, locate tail `" *"` | | test_allow_coverage.py:228 |
| tests/acceptance/test_allow_model.py:104 | scripts/allow.sh restored from origin/main | | test_allow_model.py:104 |
| claim tests/acceptance/test_allow_model.py:103 the live allow sh is gone | scripts/allow.sh restored | | test_allow_model.py:104 |
| tests/acceptance/test_drive_loop.py:997 | scripts/drive-loop.sh printf, `run bash %s/scripts/allow.sh` | the base line | test_drive_loop.py:997 |
| tests/acceptance/test_drive_loop.py:999 | drive-loop.sh printf, appends `(or bash %s/scripts/allow.sh)` | | test_drive_loop.py:999 |
| tests/acceptance/test_state_clone_migration.py:74 | migrations/001-state-clone.sh:resolve. Always `.sh` (the base): the py-only row fails at 82. Always `.py`: the sh-only row fails at 82. `.sh` wins: the both row fails at 83 | | test_state_clone_migration.py:82 |
| tests/acceptance/test_state_clone_migration.py:82 | 001:resolve, always `bash <name>.sh` | the base's `.sh`-only call | test_state_clone_migration.py:82 |
| claim tests/acceptance/test_state_clone_migration.py:71 each call runs the form that exists | 001:resolve, always `.sh` | the base | test_state_clone_migration.py:82 |
| tests/acceptance/test_state_clone_migration.py:83 | 001:resolve, `.sh` checked first | `.sh` wins | test_state_clone_migration.py:83 |
| claim tests/acceptance/test_state_clone_migration.py:71 the py wins | 001:resolve, `.sh` first | `.sh` wins | test_state_clone_migration.py:83 |
| tests/acceptance/test_state_clone_migration.py:87 | 001 `set -euo pipefail` -> `set -uo pipefail` (fails the migrate-state row); `[ -f ] && python3 \|\| bash` on init-state (fails the init-state row) | | test_state_clone_migration.py:93 |
| tests/acceptance/test_state_clone_migration.py:93 | 001 init-state call -> `[[ -f py ]] && python3 py \|\| bash sh` | `&& \|\|` falls through to the `.sh` | test_state_clone_migration.py:93 |
| claim tests/acceptance/test_state_clone_migration.py:85 stops the migration with its code | same `&& \|\|` break | `&& \|\|` | test_state_clone_migration.py:93 |
| tests/acceptance/test_state_clone_migration.py:95 | 001 init-state call -> `"${cmd[@]}" \|\| { rc=$?; bash sh; exit $rc; }` | retry with the `.sh`, keep the code | test_state_clone_migration.py:95 |
| claim tests/acceptance/test_state_clone_migration.py:85 no sh runs | same retry break | retry with the `.sh` | test_state_clone_migration.py:95 |
| tests/acceptance/test_task_clones_migration.py:829 | migrations/005-task-clones.sh:resolve. Always `.sh`: the py-only row fails at 837. Always `.py`: the sh-only row fails at 837. `.sh` wins: the both row fails at 838 | | test_task_clones_migration.py:837 |
| tests/acceptance/test_task_clones_migration.py:837 | 005:resolve, always `bash <name>.sh` | the base's `.sh`-only call | test_task_clones_migration.py:837 |
| claim tests/acceptance/test_task_clones_migration.py:826 each call runs the form that exists | 005:resolve, always `.sh` | the base | test_task_clones_migration.py:837 |
| tests/acceptance/test_task_clones_migration.py:838 | 005:resolve, `.sh` checked first | `.sh` wins | test_task_clones_migration.py:838 |
| claim tests/acceptance/test_task_clones_migration.py:826 the py wins | 005:resolve, `.sh` first | `.sh` wins | test_task_clones_migration.py:838 |
| tests/acceptance/test_task_clones_migration.py:844 | 005, `exit 1` after the `cleanup:` echo | | test_task_clones_migration.py:844 |
| tests/acceptance/test_task_clones_migration.py:845 | 005 `cleanup:` echo -> `bash '$scripts/allow.sh'` | the base's fixed text | test_task_clones_migration.py:845 |
| claim tests/acceptance/test_task_clones_migration.py:840 its cleanup names the py | same | the base | test_task_clones_migration.py:845 |
| tests/acceptance/test_task_clones_migration.py:847 | 005, runs `bash allow.sh` after the `cleanup:` echo | fall back to the `.sh` | test_task_clones_migration.py:847 |
| claim tests/acceptance/test_task_clones_migration.py:840 a failing allow py runs no sh | same | fall back to the `.sh` | test_task_clones_migration.py:847 |
| tests/acceptance/test_allow.py:244 | allow.py:script_rules, python3 rule append -> `pass` |  | test_allow.py:252 |
| tests/acceptance/test_allow.py:254 | allow.py:script_rules, `.sh` check -> `if True:` |  | test_allow.py:264 |
| tests/acceptance/test_allow.py:268 | allow.py `SCRIPTS`, `abspath` -> `realpath` | resolve() the symlink | test_allow.py:278 |
| tests/acceptance/test_allow.py:287 | allow.py:merge, `allow[:] = added` |  | test_allow.py:296 |
| tests/acceptance/test_allow.py:315 | allow.py:read_settings, `Exit(1` -> `Exit(2` |  | test_allow.py:322 |
| tests/acceptance/test_allow.py:325 | allow.py:parse, `Exit(2` -> `Exit(1` |  | test_allow.py:329 |
| tests/acceptance/test_allow.py:332 | allow.py:read_settings, invalid JSON -> `data = {}` |  | test_allow.py:336 |
| tests/acceptance/test_allow.py:342 | allow.py:output_of, `return ""` |  | test_allow.py:346 |
| tests/acceptance/test_allow.py:365 | allow.py:main, `["bash", locate.sh]` | the base's fixed `bash locate.sh` | test_allow.py:376 |
| tests/acceptance/test_allow.py:381 | allow.py:output_of, `Exit(1)` |  | test_allow.py:385 |
| tests/acceptance/test_allow_coverage.py:218 | allow.py:script_rules, python3-only serve tail ` *` |  | test_allow_coverage.py:223 |
| tests/acceptance/test_allow_model.py:103 | scripts/allow.sh restored |  | test_allow_model.py:104 |
| tests/acceptance/test_state_clone_migration.py:71 | 001:resolve, always `.sh` | the base | test_state_clone_migration.py:82 |
| tests/acceptance/test_state_clone_migration.py:85 | 001 init-state call -> `[[ -f py ]] && python3 py \|\| bash sh` | `&& \|\|` falls through to the `.sh` | test_state_clone_migration.py:93 |
| tests/acceptance/test_task_clones_migration.py:826 | 005:resolve, always `.sh` | the base | test_task_clones_migration.py:837 |
| tests/acceptance/test_task_clones_migration.py:840 | 005 `cleanup:` echo -> `bash '$scripts/allow.sh'` | the base's fixed text | test_task_clones_migration.py:845 |

What the mutation pass changed:
- **Assertions deleted, because a break could not fail them on their own line:** `len(archived) > 40` and a `graph.py`-absent precondition (archived or fixture data, which no production break reaches); `run-command.py`/`graph.py` assertIn lines (an earlier equality always failed first); a symlink equality and a "rerun equals the first output" check (no break reaches either alone); and two prompt-call loops in the coverage test (implied by the exact rule assertions).
- **Assertions folded into one tuple assertion:** "writes nothing" into the unknown-flag and failing-locate assertions.
- **Test renamed:** `test_the_live_sh_is_gone_so_the_archived_one_is_modeled` became `test_the_live_allow_sh_is_gone`, because no break can fail its second claim.
- **Assertions rewritten:** the merge test's kept-key assertion now uses `.get`, and the serve assertions now compare whole `Rule`s. Before that, a wildcard-only break raised a TypeError instead of failing the assertion.

## Codegen, build, lint

- `codegen` and `build` are not set.
- `lint` (`commands.lint`) at the tip printed OK and LINT-OK. That covers `bash -n`, `py_compile`, `shellcheck -S warning` (present at `/usr/bin/shellcheck`), test_allow_coverage, test_load_budget, and migration-check.
- No stage was skipped.
- `git diff --stat origin/main` touches only the files listed above.

## Invariant check

- **Rules agree across agents:** upheld. Every prompt that defines "the rule allow would write" (manage.md Denied call, upgrade.md Permissions check) now states the form and that both forms are written. The call-shape statements in manage.md and common.md agree. `grep allow\.sh` over commands/, agents/, pipelines/, references/, docs/, and README.md finds nothing.
- **State upgrades are never skipped:** upheld. No REPO.md field, state format, or layout changed. Migrations 001 and 005 changed only their script calls, so there is no stateVersion bump, and `migration-check.sh` passes.
- **Merging stays gated:** upheld. `allow.py` calls only `git rev-parse` and `locate`: no gh, no PR.
- **Plugin paths stay portable:** upheld. Prompts use `${CLAUDE_PLUGIN_ROOT}/scripts/allow.py`.

## Unverified assumptions added to the ticket

None. The tests stand in for no new external behavior. The python3/bash rule-matching assumption is already listed.

## Defects fixed in code this ticket adds or changes

- `scripts/allow.py`: an unwritable settings path (an `OSError` on mkdir, the tmp write, or the replace) now exits 1 with `allow.py: <settings>: cannot write: <reason>` instead of a traceback. The migration 005 test requires no traceback in that path. Tested by `test_task_clones_migration.py:Migration.test_allow_failure_prints_the_cleanup_command_and_still_converts`.
- `scripts/allow.py`: invalid JSON now exits 1 with `allow.py: <settings>: not valid JSON: <err>` instead of the base's traceback. Tested by `test_allow.py:AllowFailureTest.test_invalid_json_exits_non_zero_and_leaves_the_file`. An unreadable repo-dir now gives `allow.py: cd <repo>: <reason>` and exit 1, which matches bash's `cd` failure exit.

These three messages are deviations from the `.sh` on failure paths only. Stdout and every documented exit are unchanged, and the model passes on both impls.

## Out-of-scope findings

- `migrations/001-state-clone.sh`: `cd "$(... code-repo ...)"` does not stop when code-repo fails. Under `set -e` a failed command substitution inside `cd`'s argument is ignored, and `cd ""` succeeds, so init-state then runs in the migration's cwd. Verified with `bash -c 'set -euo pipefail; cd "$(exit 5)"; echo continued'`, which prints `continued`. The port keeps this behavior, as the ticket requires.
- The same file sets `scripts` to a relative path when the migration is invoked by a relative path. After the `cd`, the init-state call would then resolve against the code repo. This is the base behavior, kept.

## Verdict
verdict: needs_review
tip: fcd2b0b90e70872e2aecc4f98a9d754a24c13e29

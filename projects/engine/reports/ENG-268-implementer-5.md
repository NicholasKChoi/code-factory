# ENG-268 implementer report

- Ticket: ENG-268, Migration 020 installs the python allow rules; upgrade runs `.py` migrations (first pass, no Rework)
- Branch: `eng-268-migration-020`, base `origin/main` (f85a7d6b3a0ae658ec0300ab2bc9d730f2898db3)
- Tip: 459c7e0e09a33dc596fa31d2b567ff53e97be13a (one commit)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-268-migration-020 (new; the own-commit check was skipped because the checkout did not exist before the call)

## Files touched

- `migrations/020-python-allow-rules.py` (new, 177 lines with header): the migration.
- `commands/upgrade.md`: step 2 adds the `.py` branch; "Writing a migration" adds the `.py` form, its `#` header lines, and makes the exit-3 sentence cover `.py` steps.
- `commands/manage.md`: Fallback wording "a denied `.sh` migration's file" becomes "a denied migration's file".
- `templates/REPO.md`: `stateVersion` 19 -> 20 (020 is the next free number on origin/main).
- `tests/acceptance/test_python_allow_rules_migration.py` (new): 15 tests.

## Tests

- `python3 -m unittest discover -s tests/acceptance -p test_python_allow_rules_migration.py`: 15 run, 15 pass, 0 skipped (uid 1000, so the two permission-bit tests ran). This is the only acceptance spec file I added or edited. `acceptanceSetup` is empty, so the single-file command is that line alone.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 163 run, OK, 66 skipped (discord.py missing, as `## Tooling gaps` says).
- I did not run the full acceptance suite. That run belongs to acceptance-test.

What the tests check:
- Only rules for this plugin's scripts dir select a file. The repo file is the default. A file that cannot be read as settings is selected.
- Group flags are inferred per file, from that file's own rules, in either interpreter form, and whether or not the script still exists. `--with-network` is never added.
- The migration's group table matches `allow.py --print` on the real plugin tree.
- Every settings file stays byte-identical when the run is blocked, when an unreadable file is involved, and on a rerun (inode and bytes).
- Writability is checked before any write. A non-directory ancestor counts as not writable, also as root.
- After a write fails, the files already written keep their rules and the rerun converges.
- The `normal-shell:` line is one shell command.
- The header lines are read by `state-version.sh` and `upgrade-plan.sh`. The template's `stateVersion` is at least 20.

Pre-existing tests edited: none.

## Doc claims

- Migration header (`migrations/020-python-allow-rules.py:1-35`):
  - "Settings files: each of ... that is present and holds a permissions.allow rule starting `Bash(bash <scripts>/` or `Bash(python3 <scripts>/`, or that cannot be read as settings ...; the repo file when neither is selected." Backed by `ours` (:112), `read_rules` (:75) and :139.
  - "Flags per file, from that file's own rules only ... A file that cannot be read as settings gets no group flag." Backed by `script_keys` (:93) and :143-144 (`rules or []`).
  - Steps 1-4. Backed by `main` :134, :141-148, :150-154 and :156-165.
  - Exit codes. Backed by :133 (2), :65 (1), :154 and :165 (3), :71 and :161 (passthrough), and :175-177 (a timeout exits 1).
- `commands/upgrade.md` step 2: "`.sh`: `bash <file> "$FACTORY_DIR"`; `.py`: `python3 <file> "$FACTORY_DIR"`. Both follow the same rules." and "Exit 3 with `normal-shell:` lines means the sandbox blocks it: ... show each printed command". Backed by the migration: :152-153 and :163-164 can print more than one line.
- `commands/upgrade.md` Writing a migration:
  - "`NNN-<slug>.sh` or `NNN-<slug>.py` taking the state dir as its one argument". Backed by `scripts/state-version.sh` (any extension, the number from the first three digits) and the migration's :132.
  - "A `.py` file starts with `#!/usr/bin/env python3` and puts its `required:` and `unattended:` lines below it as `#` comment lines, still within the first five lines." Backed by `state-version.sh` `head -5 ... == *'required: yes'*` and `upgrade-plan.sh`'s first-five-lines rule. The test at :342 exercises it.
  - "a `.sh` or `.py` step that needs a normal shell stops itself with exit 3 and a `normal-shell:` line". Backed by the migration's :154 and :165.
- `commands/manage.md` Fallback: "a denied migration's file". This drops the extension and adds no claim.

## Base search for extension-only statements

`grep` over `commands agents pipelines references docs README.md` found migration-extension statements only at `upgrade.md` step 2, `upgrade.md` Writing a migration, and `manage.md` Fallback. All three are changed. I did not add the rule that new migrations are not `.sh`.

## Mutation checks

The table is built from this run:

`at 459c7e0e09a33dc596fa31d2b567ff53e97be13a 5e19f03cb8b09b97`

How the checks ran:
- All breaks ran in the scratch `mutate-ENG-268`, created with `checkout.sh scratch "$PROJECT_DIR" mutate-ENG-268 eng-268-migration-020 eng-268-migration-020` at the tip.
- No provisioning was needed: the code is stdlib only, and `commands.codegen` is empty.
- A driver applied each break, ran the named test, reported the failing test-file frames, then ran `git checkout -- <file>` and `git diff --exit-code`.

Tree records:
- `tree-record.sh` before the scratch: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` (empty status listing).
- After the scratch was removed: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` (empty status listing).
- The two match.

Notation:
- T = `tests/acceptance/test_python_allow_rules_migration.py`
- M = `migrations/020-python-allow-rules.py`
- A = `scripts/allow.py` (the real `allow` the migration delegates its merge to)
- "x > y" means the failure was raised at helper line y, called from line x.

| item | break | alternative (stated choice) | failing assertion |
|------|-------|-----------------------------|-------------------|
| tests/acceptance/test_python_allow_rules_migration.py:85 | A:185 `--print` exits 5 instead of printing | | T:213 > T:85 |
| tests/acceptance/test_python_allow_rules_migration.py:103 | M:158 echo allow's stdout on success | | T:128 > T:103 |
| tests/acceptance/test_python_allow_rules_migration.py:106 | M:139 drop the `or [read[0]]` default | | T:155 > T:106 |
| tests/acceptance/test_python_allow_rules_migration.py:113 | A:150 `allow.extend(added)` -> `allow[:0] = added` | | T:129 > T:113 |
| tests/acceptance/test_python_allow_rules_migration.py:114 | M:157 write call runs `--print` (no write) | | T:129 > T:114 |
| tests/acceptance/test_python_allow_rules_migration.py:123 | M:157 write call runs `--print` | | T:129 > T:114 |
| claim tests/acceptance/test_python_allow_rules_migration.py:123 "old sh rules get python rules" | M:157 write call runs `--print` | | T:129 > T:114 |
| claim tests/acceptance/test_python_allow_rules_migration.py:123 "the rest of the file is kept" | A:147 keep only `permissions` | | T:132 |
| tests/acceptance/test_python_allow_rules_migration.py:129 | M:157 write call runs `--print` | | T:129 > T:114 |
| tests/acceptance/test_python_allow_rules_migration.py:132 | A:147 `data = {"permissions": ...}` | | T:132 |
| tests/acceptance/test_python_allow_rules_migration.py:134 | M:139 `selected = read` | | T:134 |
| tests/acceptance/test_python_allow_rules_migration.py:136 | M:139 `selected = read` | | T:157 |
| claim tests/acceptance/test_python_allow_rules_migration.py:136 "settings file selection" (each row) | M:139 `selected = read`; `[:1]`; no default; M:113 any `/scripts/` | any plugin path selects (M:113 `"/scripts/" in r`) | T:157, T:159, T:155, T:161, T:163 |
| tests/acceptance/test_python_allow_rules_migration.py:144 | rows: "both" M:139 `[:1]`; "only user" `selected = read`; "neither" `selected = read` and no default; "foreign" M:113 any `/scripts/` and `selected = read` | foreign row: any plugin path selects | both T:159; user T:157; neither T:163 and T:155; foreign T:155 and T:161 |
| tests/acceptance/test_python_allow_rules_migration.py:155 | M:139 drop default (rows neither, foreign) | | T:155 > T:106 |
| tests/acceptance/test_python_allow_rules_migration.py:157 | M:139 `selected = read` (row only-user) | | T:157 |
| tests/acceptance/test_python_allow_rules_migration.py:159 | M:139 `[:1]` (row both) | | T:159 > T:114 |
| tests/acceptance/test_python_allow_rules_migration.py:161 | M:139 `selected = read` (row foreign) | | T:161 |
| tests/acceptance/test_python_allow_rules_migration.py:163 | M:139 `selected = read` (row neither) | | T:163 |
| tests/acceptance/test_python_allow_rules_migration.py:165 | M:146 `if True:` (always pending) | | T:172 |
| claim tests/acceptance/test_python_allow_rules_migration.py:165 "second run changes no byte" | M:146 always pending | | T:172 |
| claim tests/acceptance/test_python_allow_rules_migration.py:165 "leaves no tmp" | A:163 copy tmp into place instead of `os.replace` | | T:174 |
| tests/acceptance/test_python_allow_rules_migration.py:172 | M:146 always pending | | T:172 |
| tests/acceptance/test_python_allow_rules_migration.py:174 | A:163 copy instead of replace | | T:174 |
| tests/acceptance/test_python_allow_rules_migration.py:178 | M:48 drop `pr` | | T:193 > T:114 |
| claim tests/acceptance/test_python_allow_rules_migration.py:178 "a rule of one group infers that group" | M:47-49 drop each name (pr, push, rebase, rebases, merge, run, serve start) | | T:193 > T:114 |
| claim tests/acceptance/test_python_allow_rules_migration.py:178 "only that group" | M:144 any rule of ours infers every group | every group when any plugin rule is present | T:193 > T:114 (all 15 rows) |
| tests/acceptance/test_python_allow_rules_migration.py:186 | rows: drop the name from M:47-49 (both interpreter rows of each of pr, push, rebase, rebases, merge, run/run-command, serve start); M:98 bash-only (7 python3 rows), python3-only (7 bash rows); M:95 no RENAMES map (run-command row); M:47 `"serve"` added (serve stop row); M:103 only existing scripts (all 15 rows) | serve stop row: any `serve` subcommand counts; existing-only: infer only from scripts that still exist | T:193 > T:114 for each row |
| tests/acceptance/test_python_allow_rules_migration.py:193 | M:48 drop `pr` | | T:193 > T:114 |
| tests/acceptance/test_python_allow_rules_migration.py:194 | M:144 append `--with-network` | | T:194 |
| tests/acceptance/test_python_allow_rules_migration.py:196 | M:143 keys from every file's rules | | T:203 > T:114 |
| claim tests/acceptance/test_python_allow_rules_migration.py:196 "each file gets only its own flags" | M:143 union of keys; repo file's keys for every file | flags from all files | T:203 > T:114; T:204 > T:114 |
| tests/acceptance/test_python_allow_rules_migration.py:203 | M:143 union keys | | T:203 > T:114 |
| tests/acceptance/test_python_allow_rules_migration.py:204 | M:143 `script_keys(read[0][2] or [])` | | T:204 > T:114 |
| tests/acceptance/test_python_allow_rules_migration.py:208 | M:144 append `--with-network` | | T:208 |
| tests/acceptance/test_python_allow_rules_migration.py:210 | M:48 drop `rebases` | | T:220 > T:114 |
| claim tests/acceptance/test_python_allow_rules_migration.py:210 "every rule allow adds for a flag infers that flag" | M:48 drop `rebases` | | T:220 > T:114 |
| tests/acceptance/test_python_allow_rules_migration.py:214 | A:70 `WITH_MERGE = ()` | | T:214 |
| tests/acceptance/test_python_allow_rules_migration.py:216 | rows (13 real-tree rules): drop each name from M:47-49 (both rows of run, serve start, pr, push, rebase, merge; rebases.py); M:98 bash-only (7 python3 rows), python3-only (6 bash rows) | | T:220 > T:114 for each row |
| tests/acceptance/test_python_allow_rules_migration.py:220 | M:48 drop `rebases` | | T:220 > T:114 |
| tests/acceptance/test_python_allow_rules_migration.py:224 | M:120-121 drop the non-directory check | | T:230 |
| claim tests/acceptance/test_python_allow_rules_migration.py:224 "exits 3" | M:120-121 drop the non-directory check | only `os.access` decides | T:230 |
| claim tests/acceptance/test_python_allow_rules_migration.py:224 "writes nothing" | M:120 replace the regular file with a directory; M:137 `makedirs` of `$HOME/.claude` | | T:229; T:231 |
| tests/acceptance/test_python_allow_rules_migration.py:229 | M:120 remove the non-dir ancestor and make a dir | | T:229 |
| tests/acceptance/test_python_allow_rules_migration.py:230 | M:120-121 drop the non-directory check | only `os.access` decides | T:230 |
| tests/acceptance/test_python_allow_rules_migration.py:231 | M:137 `makedirs` of `$HOME/.claude` | | T:231 |
| tests/acceptance/test_python_allow_rules_migration.py:234 | M:154 `Exit(1)` | | T:241 |
| claim tests/acceptance/test_python_allow_rules_migration.py:234 "exits 3" | M:154 `Exit(1)` | | T:241 |
| claim tests/acceptance/test_python_allow_rules_migration.py:234 "before any write" | M:150 write each file right after its check | write as you check | T:242 |
| tests/acceptance/test_python_allow_rules_migration.py:241 | M:153 drop `--user` from the line | | T:241 |
| tests/acceptance/test_python_allow_rules_migration.py:242 | M:150 write right after check | write as you check | T:242 |
| tests/acceptance/test_python_allow_rules_migration.py:244 | M:165 `Exit(done.returncode)` | | T:251 |
| claim tests/acceptance/test_python_allow_rules_migration.py:244 "exits 3" | M:165 `Exit(done.returncode)` (exit 1) | | T:251 |
| claim tests/acceptance/test_python_allow_rules_migration.py:244 "the rerun converges" | A:163 user file not replaced; M:146 always pending | | T:258 > T:114; T:259 |
| tests/acceptance/test_python_allow_rules_migration.py:251 | M:165 `Exit(done.returncode)` | | T:251 |
| tests/acceptance/test_python_allow_rules_migration.py:252 | M:162 drop `sys.stderr.write` | | T:252 |
| tests/acceptance/test_python_allow_rules_migration.py:253 | M:157 skip the first file's write | | T:253 > T:114 |
| tests/acceptance/test_python_allow_rules_migration.py:254 | A:157 truncate the settings file before the tmp write | | T:254 |
| tests/acceptance/test_python_allow_rules_migration.py:258 | A:163 replace only `.local.json`, drop the user tmp | | T:258 > T:114 |
| tests/acceptance/test_python_allow_rules_migration.py:259 | M:146 always pending | | T:259 |
| tests/acceptance/test_python_allow_rules_migration.py:261 | M:128 code path unquoted | | T:271 |
| claim tests/acceptance/test_python_allow_rules_migration.py:261 "one shell command with spaced paths" | M:128 code path unquoted | raw path, not `shlex.quote` | T:271 |
| tests/acceptance/test_python_allow_rules_migration.py:267 | M:165 `Exit(done.returncode)` | | T:267 |
| tests/acceptance/test_python_allow_rules_migration.py:269 | M:163 `pending[i:i + 1]` (line for the failing file only) | | T:269 |
| tests/acceptance/test_python_allow_rules_migration.py:271 | M:128 code path unquoted | | T:271 |
| tests/acceptance/test_python_allow_rules_migration.py:276 | M:146 `or not_writable(path)` | | T:288 > T:103 |
| claim tests/acceptance/test_python_allow_rules_migration.py:276 "a rerun after the owner ran the command needs no write access" | M:146 writability counted before missing rules | check writability first | T:288 > T:103 |
| tests/acceptance/test_python_allow_rules_migration.py:283 | M:153 lines to stderr | | T:283 |
| tests/acceptance/test_python_allow_rules_migration.py:286 | A:157 `raise Exit(1, "broken")` before the write | | T:286 |
| tests/acceptance/test_python_allow_rules_migration.py:292 | M:148 drop the unreadable-first sort | | T:306 |
| claim tests/acceptance/test_python_allow_rules_migration.py:292 "stops the run before any write" | M:148 drop the sort | repo file first | T:306 |
| tests/acceptance/test_python_allow_rules_migration.py:296 | rows: "not valid JSON" M:84 `return []`; "permissions.allow is a string" M:88 drop the allow-type check | | T:304 (each row) |
| tests/acceptance/test_python_allow_rules_migration.py:304 | M:84 `return []` | | T:304 |
| tests/acceptance/test_python_allow_rules_migration.py:305 | M:161 `raise Exit(done.returncode)` without stderr | | T:305 |
| tests/acceptance/test_python_allow_rules_migration.py:306 | M:148 drop the sort | repo file first | T:306 |
| tests/acceptance/test_python_allow_rules_migration.py:308 | M:134 return 0 when code-repo fails | | T:322 |
| claim tests/acceptance/test_python_allow_rules_migration.py:308 "an unresolvable code repo" | M:134 return 0 on failure | | T:322 |
| claim tests/acceptance/test_python_allow_rules_migration.py:308 "a missing script" | M:65 exit 127 | | T:325 |
| claim tests/acceptance/test_python_allow_rules_migration.py:308 "writes nothing" | M:135 `makedirs` of the repo `.claude`; M:137 `makedirs` of `$HOME/.claude` | | T:328; T:329 |
| tests/acceptance/test_python_allow_rules_migration.py:313 | rows: "outside git" M:134 return 0; "no allow" M:65 fake success for allow; "no code-repo" M:65 fake success for code-repo | | T:322; T:322; T:325 |
| tests/acceptance/test_python_allow_rules_migration.py:322 | M:134 return 0 when code-repo fails | | T:322 |
| tests/acceptance/test_python_allow_rules_migration.py:323 | M:71 drop stderr from `passed` | | T:323 |
| tests/acceptance/test_python_allow_rules_migration.py:325 | M:65 exit 127 | | T:325 |
| tests/acceptance/test_python_allow_rules_migration.py:326 | M:65 message split over two lines | | T:326 |
| tests/acceptance/test_python_allow_rules_migration.py:327 | M:65 message without the script name | | T:327 |
| tests/acceptance/test_python_allow_rules_migration.py:328 | M:135 `makedirs` of the repo `.claude` | | T:328 |
| tests/acceptance/test_python_allow_rules_migration.py:329 | M:137 `makedirs` of `$HOME/.claude` | | T:329 |
| tests/acceptance/test_python_allow_rules_migration.py:331 | M:132 `len(argv) > 1` | | T:337 |
| claim tests/acceptance/test_python_allow_rules_migration.py:331 "wrong argument count exits 2" | M:132 `> 1` and `< 1` | | T:337 |
| tests/acceptance/test_python_allow_rules_migration.py:334 | rows: 0 args M:132 `> 1`; 2 args M:132 `< 1` | | T:337 (each row) |
| tests/acceptance/test_python_allow_rules_migration.py:337 | M:132 `< 1` | | T:337 |
| tests/acceptance/test_python_allow_rules_migration.py:338 | M:133 usage text changed | | T:338 |
| tests/acceptance/test_python_allow_rules_migration.py:342 | M:2 `# required: yes` moved to line 6 | | T:354 |
| claim tests/acceptance/test_python_allow_rules_migration.py:342 "state-version lists it as required" | M:2 required line moved past line 5 | | T:354 |
| claim tests/acceptance/test_python_allow_rules_migration.py:342 "upgrade-plan as runnable" | M:3 `# unattended: no` | | T:356 |
| tests/acceptance/test_python_allow_rules_migration.py:346 | templates/REPO.md:9 `stateVersion: 19` | | T:346 |
| tests/acceptance/test_python_allow_rules_migration.py:354 | M:2 required line moved to line 6 | | T:354 |
| tests/acceptance/test_python_allow_rules_migration.py:356 | M:3 `# unattended: no` | | T:356 |

Assertions deleted because no break could fail them on their own line:
- the no-duplicates check in `assert_granted` (allow dedups);
- a second `assertIn` for the lock.py rule (already covered by T:114);
- the file-absent precondition on `pr.sh`, and the not-a-git-repo probe (data preconditions no production break reaches);
- the byte check after the read-only rerun, and `stdout == ""` in the unreadable case (an earlier exit-code assertion always failed first);
- the `state-version` and `upgrade-plan` exit-code checks (the scripts are unchanged).

The flag-inference test now creates an empty `merge.sh` in the plugin copy. Without it, the python3 `merge.py` row could not fail.

## Codegen, build, lint

- codegen and build: empty in REPO.md, nothing to run.
- `commands.lint` through `run.sh` at the tip: exit 0. It covers `bash -n`, `py_compile` and `shellcheck` (present at /usr/bin/shellcheck), plus `test_allow_coverage.py` (20 OK), `test_load_budget.py` (8 OK) and `migration-check.sh` (silent, exit 0).
- `python3 -m py_compile migrations/020-python-allow-rules.py`: OK. Lint does not cover `migrations/*.py`; the ticket leaves that to the CI ticket.
- `git diff --stat origin/main` shows only the 5 files above. No tool-made changes needed reverting.

## Invariant check

- State upgrades are never skipped: upheld. The migration is added with the `stateVersion` 20 bump, and no state format changes.
- Rules agree across agents: upheld. The `.py` form appears in `upgrade.md` step 2 and Writing a migration, and `manage.md` Fallback is extension-neutral. The grep found no other site.
- Merging stays gated: upheld. The migration calls only `code-repo` and `allow`, with no `gh` and no PR.
- Plugin paths stay portable: upheld. The new prompt text names no plugin path, and the existing `${CLAUDE_PLUGIN_ROOT}` uses are unchanged.

## Unverified assumptions added

None. The tests use the real `allow.py`, `plugin.py`, `code-repo.sh` and `locate.sh`; there is no stub. The failing write past the check is a directory at `<settings>.tmp`, which makes `allow`'s `open(tmp, "w")` fail even as root.

## Defects fixed in code this ticket adds

None found beyond the tests' own construction.

## Out-of-scope findings

- `scripts/allow.py:148-150` (`merge`): a settings file whose `permissions` is not an object, or whose `permissions.allow` is a string, crashes with an `AttributeError` traceback (exit 1) instead of an `allow.py: <settings>: ...` message.
  - It still fails before any write, so the migration's no-write guarantee holds.
  - Evidence: the `permissions.allow is a string` row of T:296. With the unreadable-first pass-through removed, stderr shows `AttributeError: 'str' object has no attribute 'extend'`.

## Verdict
verdict: needs_review
tip: 459c7e0e09a33dc596fa31d2b567ff53e97be13a

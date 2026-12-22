# ENG-272 implementer report (rework 1)

- Ticket ENG-272, branch `eng-272-port-state-version`, tip `449a2a33cbc62b236889d485d0de53867c9d6f2d` (one commit on top of the reviewed tip `1598c96`, which sits on `origin/main` c4a1099), checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-272-port-state-version`.
- Pre-call record: the checkout held no `origin/eng-272-port-state-version` ref, so the own-commit check was skipped (common.md Skips). `checkout.sh task` printed `reused ... 1598c96...` (the tip did not move).
- Rework 1 Required fixes: both done and ticked in the ticket.

## Files touched

- `scripts/state-version.py`: the REPO.md path is `f"{state}/REPO.md"` (was `os.path.join(state, "REPO.md")`), plus a one-line comment naming the rejected `os.path.join`.
- `tests/acceptance/test_state_version.py`: `call()` takes `cwd`; added `OutputTest.test_an_empty_argument_ignores_a_repo_md_in_the_working_directory`; replaced four separate kind/extension tests with one `KindTest.test_kind_by_content_and_extension` table.

## Tests run

- `python3 -m unittest discover -s tests/acceptance -p 'test_state_version*.py'`: 20 tests OK. `test_upgrade_plan.py`: 12 OK.
- Full acceptance suite `scripts/test-parallel.sh` at the final tip: 103/103 modules passed.
- `commands.unit` (`bot/tests`): 163 tests OK, 66 skipped (discord.py absent; REPO.md Tooling gaps).
- Invariants the new and changed tests encode:
  - An empty `<state-dir>` reads `/REPO.md`, never `./REPO.md`. The test asserts that `/REPO.md` is absent (the data condition) in the same tuple as exit 2 and stdout `no REPO.md in \n`.
  - Kind is read as a substring of the first five lines.
  - A file shorter than five lines, or without a final newline, works.
  - A `.py` migration's `# required: yes` on line 2 makes it `required`.
  - Invalid UTF-8 does not fail the run.
  - `.md`, `.sh` and `.py` migrations are all listed.
- In `test_kind_by_content_and_extension`, each row runs under `subTest`, on a migrations dir recreated with `shutil.rmtree` and `os.makedirs`.
- Acceptance spec files: no harness spec added beyond these unittest cases. `commands.acceptanceSetup` is unset.

## Pre-existing tests edited

- `test_state_version.py`: `test_the_marker_is_a_substring_of_a_longer_line_and_short_files_work`, `test_a_py_migration_is_classified_from_its_first_five_lines`, `test_invalid_utf8_does_not_fail_the_run` (KindTest) and `test_md_sh_and_py_migrations_are_all_listed` (EntryTest) are merged into `KindTest.test_kind_by_content_and_extension`. Each old test is now a row named after it, with the same files and the same expected kinds. These were added earlier on this branch. Rule: Rework 1 Required fix 2.
- `test_marker_in_the_first_five_lines_is_required_and_a_later_one_optional` was not changed.

## Doc claims

- `scripts/state-version.py:40` comment (on the `repo_md` line, `:41`), "Not os.path.join: an empty argument checks /REPO.md, never one in the working directory." This holds because `f"{''}/REPO.md"` is `/REPO.md`. `test_an_empty_argument_ignores_a_repo_md_in_the_working_directory` checks it: reverting to `os.path.join` makes that test fail (break B8).

## Pinned outputs

None.

## Mutation checks

`mutation-items.sh` run the table was built from: `at 449a2a33cbc62b236889d485d0de53867c9d6f2d cbb458f866b95972` (it also printed `skipped tests/acceptance/models/state-version.json: unrecognized test file kind`).

**Where the breaks ran**
- All breaks ran in the `mutate-272` scratch, created by `checkout.sh scratch ... mutate-272 eng-272-port-state-version eng-272-port-state-version` at `449a2a3`. They never ran in the task checkout.
- The task tree was clean, so nothing was copied into the scratch. No provisioning was needed: the code is stdlib only and `codegen` is unset.
- `tree-record.sh` on the task checkout gave `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` with an empty status listing, both before the scratch was created and after it was removed. The two records match.

**How each break ran**
- A runner script (`/tmp/implementer-ENG-272/breaks.py`, outside both checkouts) applied each break.
- It ran the test with `unittest discover -s tests/acceptance -p <file> -k <test>`, printed the FAIL headers and the test-file lines in the traceback, then ran `git checkout -- <file>` and checked `git diff --exit-code` plus an empty status. No breaks stacked.
- The first B19 (version returned as a string) crashed with an IndexError before any assertion. It was replaced by the working wrong reading below and rerun.

**Breaks** (all in `scripts/state-version.py` unless the row names another file)

- B1: missing REPO.md `return 2` -> `return 1`
- B2: the `no REPO.md` message goes to stderr
- B3: message text becomes `no REPO in`
- B4: `number > current` -> `>=`
- B5: version line prints `min(current, target)`
- B5b: exit `current >= target` -> `==`
- B6: `target = max(...)` only for numbers under 10
- B7: `sorted(..., reverse=True)`
- B8: `repo_md = os.path.join(state, "REPO.md")`. This is the base-divergent rejected alternative.
- B9: usage `return 1` -> `return 2`
- B10: usage message goes to stdout
- B11: usage print dropped
- B12: whole-line match, `"required: yes" in text.split("\n")`. This is the rejected alternative.
- B13: `split(b"\n")[:-1][:5]`, which drops an unterminated last line
- B14: `split(b"\n")[:1]`, which reads only line 1. This is the rejected alternative.
- B15: strict `decode("utf-8")`
- B16: MIGRATION regex `[0-9]{3}-.*\.md$`, so only `.md` is listed
- B17: no matching line returns `1 if text.startswith('name') else 0`
- B18: regex `(?:([0-9]+)|[a-z]+)` with `int(group or 1)`, so a non-numeric value reads as 1
- B19: a leading-zero value reads as 0
- B20: `int(group, 8)`, the octal reading. This is the rejected alternative.
- B21: `reversed(text.split("\n"))`, so the last match wins
- B22: blanks `[ \t\v\f\r]*` -> ` ?`
- B23: blanks `*` -> `+`
- B24: `VERSION.search(line)`
- B25: `os.path.realpath` -> `os.path.abspath`
- B26: `or not os.path.exists(path)` dropped
- B27: MIGRATION regex `[0-9]{3}` (no dash)
- B28: create an empty `scripts/state-version.sh` in the scratch
- B29: exit `current >= target` -> `>`
- B30 (`scripts/upgrade-plan.sh`): state-version failure `exit 2` -> `exit 3`
- B31 (`scripts/upgrade-plan.sh`): message names `state-version.sh`
- B32 (`scripts/upgrade-plan.sh`): message prints `exited 1:` instead of `exited $code:`

| item | break | alternative | failing assertion |
|---|---|---|---|
| tests/acceptance/test_state_version.py:39 | B1 `scripts/state-version.py:44` return 2 -> 1 | | tests/acceptance/test_state_version.py:39 |
| tests/acceptance/test_state_version.py:40 | B2 `scripts/state-version.py:43` message to stderr | | tests/acceptance/test_state_version.py:40 |
| tests/acceptance/test_state_version.py:48 | B1 | | tests/acceptance/test_state_version.py:39 (via :50) |
| claim tests/acceptance/test_state_version.py:48 prints on stdout only | B2 | | tests/acceptance/test_state_version.py:40 (via :50) |
| claim tests/acceptance/test_state_version.py:48 exits 2 | B1 | | tests/acceptance/test_state_version.py:39 (via :50) |
| claim tests/acceptance/test_state_version.py:48 missing repo md (the message) | B3 `scripts/state-version.py:43` text `no REPO in` | | tests/acceptance/test_state_version.py:50 |
| tests/acceptance/test_state_version.py:50 | B3 | | tests/acceptance/test_state_version.py:50 |
| tests/acceptance/test_state_version.py:52 | B4 `scripts/state-version.py:56` `>` -> `>=` | | tests/acceptance/test_state_version.py:56 |
| claim tests/acceptance/test_state_version.py:52 prints only the version line | B4 | | tests/acceptance/test_state_version.py:56 |
| claim tests/acceptance/test_state_version.py:52 also when ahead | B5b `scripts/state-version.py:61` `>=` -> `==` | | tests/acceptance/test_state_version.py:39 (via :58) |
| tests/acceptance/test_state_version.py:56 | B4 | | tests/acceptance/test_state_version.py:56 |
| tests/acceptance/test_state_version.py:58 | B5 `scripts/state-version.py:58` prints `min(current, target)` | | tests/acceptance/test_state_version.py:58 |
| tests/acceptance/test_state_version.py:60 | B6 `scripts/state-version.py:55` max only under 10 | | tests/acceptance/test_state_version.py:68 |
| claim tests/acceptance/test_state_version.py:60 lists only higher numbers | B4 | | tests/acceptance/test_state_version.py:69 |
| claim tests/acceptance/test_state_version.py:60 in name order | B7 `scripts/state-version.py:49` reverse sort | | tests/acceptance/test_state_version.py:69 |
| claim tests/acceptance/test_state_version.py:60 target the highest | B6 | | tests/acceptance/test_state_version.py:68 |
| tests/acceptance/test_state_version.py:68 | B6 | | tests/acceptance/test_state_version.py:68 |
| tests/acceptance/test_state_version.py:69 | B7 | | tests/acceptance/test_state_version.py:69 |
| tests/acceptance/test_state_version.py:73 | B8 `scripts/state-version.py:41` back to `os.path.join` | the base-divergent `os.path.join` (relative to cwd) | tests/acceptance/test_state_version.py:75 |
| claim tests/acceptance/test_state_version.py:73 an empty argument ignores a repo md in the working directory | B8 | `os.path.join(state, "REPO.md")` | tests/acceptance/test_state_version.py:75 |
| tests/acceptance/test_state_version.py:75 | B8 | `os.path.join` | tests/acceptance/test_state_version.py:75 |
| tests/acceptance/test_state_version.py:78 | B9 `scripts/state-version.py:38` usage return 2 | | tests/acceptance/test_state_version.py:80 |
| claim tests/acceptance/test_state_version.py:78 exits 1 | B9 | | tests/acceptance/test_state_version.py:80 |
| claim tests/acceptance/test_state_version.py:78 nothing on stdout | B10 `scripts/state-version.py:37` usage to stdout | | tests/acceptance/test_state_version.py:81 |
| claim tests/acceptance/test_state_version.py:78 message on stderr | B11 `scripts/state-version.py:37` print dropped | | tests/acceptance/test_state_version.py:82 |
| tests/acceptance/test_state_version.py:80 | B9 | | tests/acceptance/test_state_version.py:80 |
| tests/acceptance/test_state_version.py:81 | B10 | | tests/acceptance/test_state_version.py:81 |
| tests/acceptance/test_state_version.py:82 | B11 | | tests/acceptance/test_state_version.py:82 |
| tests/acceptance/test_state_version.py:94 | B12 `scripts/state-version.py:32` whole-line match | whole-line match | tests/acceptance/test_state_version.py:120 |
| claim tests/acceptance/test_state_version.py:94 kind by content | B14 `scripts/state-version.py:28` `[:1]` | only line 1 | tests/acceptance/test_state_version.py:120 [a py migration ...] |
| claim tests/acceptance/test_state_version.py:94 and extension | B16 `scripts/state-version.py:12` regex `[0-9]{3}-.*\.md$` | | tests/acceptance/test_state_version.py:120 [md, sh and py ...] |
| tests/acceptance/test_state_version.py:116 | B12, B13, B14, B15, B16 (one row each, below) | | tests/acceptance/test_state_version.py:120 |
| claim tests/acceptance/test_state_version.py:116 row "the marker is a substring of a longer line" | B12 | whole-line match | tests/acceptance/test_state_version.py:120 [the marker is a substring ...] |
| claim tests/acceptance/test_state_version.py:116 row "... and short files work" | B13 `scripts/state-version.py:28` `[:-1][:5]` | | tests/acceptance/test_state_version.py:120 [the marker is a substring ... short files work] (only this row fails) |
| claim tests/acceptance/test_state_version.py:116 row "a py migration is classified from its first five lines" | B14 | reading only line 1 | tests/acceptance/test_state_version.py:120 [a py migration ...] (only this row fails) |
| claim tests/acceptance/test_state_version.py:116 row "invalid utf8 does not fail the run" | B15 `scripts/state-version.py:31` strict decode | | tests/acceptance/test_state_version.py:40 (stderr traceback, via :44 from :120) [invalid utf8 ...] (only this row fails) |
| claim tests/acceptance/test_state_version.py:116 row "md, sh and py migrations are all listed" | B16 | | tests/acceptance/test_state_version.py:120 [md, sh and py ...] |
| tests/acceptance/test_state_version.py:120 | B12 | | tests/acceptance/test_state_version.py:120 |
| tests/acceptance/test_state_version.py:124 | B20 `scripts/state-version.py:21` `int(g, 8)` | octal | tests/acceptance/test_state_version.py:140 |
| tests/acceptance/test_state_version.py:137 | one break per row, below | | tests/acceptance/test_state_version.py:140 |
| claim tests/acceptance/test_state_version.py:137 no line | B17 `scripts/state-version.py:22` | | tests/acceptance/test_state_version.py:140 [no line] |
| claim tests/acceptance/test_state_version.py:137 non-numeric | B18 `scripts/state-version.py:11,21` | | tests/acceptance/test_state_version.py:140 [non-numeric] |
| claim tests/acceptance/test_state_version.py:137 leading zeros are decimal | B19 `scripts/state-version.py:21` leading zero reads 0 | | tests/acceptance/test_state_version.py:140 [leading zeros are decimal] |
| claim tests/acceptance/test_state_version.py:137 leading zero on a number that is not octal | B20 | octal reading | tests/acceptance/test_state_version.py:140 [leading zero on a number that is not octal] |
| claim tests/acceptance/test_state_version.py:137 first matching line wins | B21 `scripts/state-version.py:18` reversed | last match | tests/acceptance/test_state_version.py:140 [first matching line wins] |
| claim tests/acceptance/test_state_version.py:137 blanks after the colon | B22 `scripts/state-version.py:11` ` ?` | | tests/acceptance/test_state_version.py:140 [blanks after the colon] |
| claim tests/acceptance/test_state_version.py:137 no space after the colon | B23 `scripts/state-version.py:11` `+` | | tests/acceptance/test_state_version.py:140 [no space after the colon] |
| claim tests/acceptance/test_state_version.py:137 an indented line is not the field | B24 `scripts/state-version.py:19` `search` | match anywhere | tests/acceptance/test_state_version.py:140 [an indented line is not the field] |
| tests/acceptance/test_state_version.py:140 | B20 | | tests/acceptance/test_state_version.py:140 |
| tests/acceptance/test_state_version.py:144 | B25 `scripts/state-version.py:57` `abspath` | link path, not real path | tests/acceptance/test_state_version.py:150 |
| claim tests/acceptance/test_state_version.py:144 printed by its real path | B25 | | tests/acceptance/test_state_version.py:150 |
| tests/acceptance/test_state_version.py:150 | B25 | | tests/acceptance/test_state_version.py:150 |
| tests/acceptance/test_state_version.py:152 | B26 `scripts/state-version.py:52` exists check dropped | | tests/acceptance/test_state_version.py:157 |
| claim tests/acceptance/test_state_version.py:152 a dangling symlink is ignored | B26 | | tests/acceptance/test_state_version.py:157 |
| claim tests/acceptance/test_state_version.py:152 names without the number prefix are ignored | B27 `scripts/state-version.py:12` no dash | | tests/acceptance/test_state_version.py:157 |
| tests/acceptance/test_state_version.py:157 | B26 | | tests/acceptance/test_state_version.py:157 |
| tests/acceptance/test_state_version.py:161 | B28 `scripts/state-version.sh` created | | tests/acceptance/test_state_version.py:162 |
| claim tests/acceptance/test_state_version.py:161 the old state-version.sh is deleted | B28 | | tests/acceptance/test_state_version.py:162 |
| tests/acceptance/test_state_version.py:162 | B28 | | tests/acceptance/test_state_version.py:162 |
| tests/acceptance/test_state_version_model.py:95 | B28 | | tests/acceptance/test_state_version_model.py:96 |
| claim tests/acceptance/test_state_version_model.py:95 the live state-version.sh is gone | B28 | | tests/acceptance/test_state_version_model.py:96 |
| tests/acceptance/test_state_version_model.py:96 | B28 | | tests/acceptance/test_state_version_model.py:96 |
| tests/acceptance/test_upgrade_plan.py:112 | B29 `scripts/state-version.py:61` `>=` -> `>` | | tests/acceptance/test_upgrade_plan.py:112 |
| tests/acceptance/test_upgrade_plan.py:174 | B30 `scripts/upgrade-plan.sh:32` `exit 3` | | tests/acceptance/test_upgrade_plan.py:179 |
| claim tests/acceptance/test_upgrade_plan.py:174 exit 2 | B30 | | tests/acceptance/test_upgrade_plan.py:179 |
| claim tests/acceptance/test_upgrade_plan.py:174 naming the script | B31 `scripts/upgrade-plan.sh:32` `state-version.sh exited` | | tests/acceptance/test_upgrade_plan.py:180 |
| claim tests/acceptance/test_upgrade_plan.py:174 and its code | B32 `scripts/upgrade-plan.sh:32` `exited 1:` | | tests/acceptance/test_upgrade_plan.py:180 |
| tests/acceptance/test_upgrade_plan.py:179 | B30 | | tests/acceptance/test_upgrade_plan.py:179 |
| tests/acceptance/test_upgrade_plan.py:180 | B31 | | tests/acceptance/test_upgrade_plan.py:180 |

Notes:
- **B12** also fails the py and utf8 rows. Each of those rows fails its own subTest at `:120`.
- **B16** also fails the py row, which ends up with nothing pending and fails at `:39`. The extension row fails at `:120`.
- **B4** also fails `:69`.
- **The empty-argument test's `/REPO.md` check** sits inside the `:75` tuple, so it has no item of its own. A separate `assertFalse` for it could not be failed by any production break.
- **Renamed test:** it was first named `..._checks_root_not_the_working_directory`. No break can show that root, rather than some other missing path, is what gets checked, so the name now claims only what B8 fails.

## Codegen, build, lint

- `codegen` and `build` are unset.
- `commands.lint` ran in full and exited 0:
  - `bash -n`, `py_compile` and `shellcheck -S warning` (present)
  - allow coverage: 20 OK
  - load budget: 8 OK
  - `migration-check.sh`
- `git status` is clean after lint and the suite, and the diff against `origin/main` lists only the ticket's 20 files.

## Invariant check

- **State upgrades are never skipped:** upheld. No state format changed. The only change to the listing is the REPO.md path, which now matches the base.
- **Rules agree across agents:** upheld. No prompt changed in this pass.
- **Merging stays gated:** upheld. No `gh` call.
- **Plugin paths stay portable:** upheld. No prompt changed in this pass.
- **No owner answer is lost:** not touched.

## Unverified assumptions added

None.

## Defects fixed in code this ticket adds

- `scripts/state-version.py:41`: an empty argument read `./REPO.md` instead of `/REPO.md`. Test: `test_state_version.py:test_an_empty_argument_ignores_a_repo_md_in_the_working_directory`.

## Out-of-scope findings

None new. Review's non-blocking notes still stand and were left untouched, since this pass fixes only the Required fixes:
- An unreadable REPO.md exits 1 in the port, but exited 2 in the base.
- An unreadable `migrations/` dir exits 1, but exited 0 in the base.

These are in the code this ticket adds. They are not Required fixes, so I left them for the manager to route, for example as a BACKLOG `[follow-up ENG-272]`.

## Verdict
verdict: needs_review
tip: 449a2a33cbc62b236889d485d0de53867c9d6f2d

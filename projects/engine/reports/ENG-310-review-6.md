# ENG-310 review 6

- Ticket ENG-310, branch `eng-310-migration-021-prune`, tip `342fc48b1c3f8f6bcb2db64d1fdfcdf12d194461`, base
  `origin/main` (d7f67fa2). Full review (first review of this ticket), scratch
  `worktrees/review-eng-310-migration-021-prune`.
- Diff: `migrations/021-prune-sh-rules.py` (new), `scripts/allow.py`, `templates/REPO.md`,
  `tests/acceptance/test_allow.py` (additions only), `tests/acceptance/test_prune_sh_rules_migration.py` (new).

## Summary

The code matches the contract. `allow --prune` removes only `bash <SCRIPTS>/<x>.sh` rules whose file is gone,
keeps everything else in order, does its type checks before any write, and refuses the adding flags. The
migration selects files, plans with `--print`, checks writability before writing, and prints quoted
`normal-shell:` lines. I traced it and ran a probe through a symlinked plugin root: the migration's `ours`,
`plugin.script_cmd`, and `allow.py`'s `STALE_RULE` all use the same logical path. The rules naming the
symlink path were removed and the realpath rule was kept, with exit 0 and no output.

The verdict is NEEDS_SPEC because two criteria ask for test results that no test can produce:

1. **Criteria 4 and 5: file selection cannot be observed.** `allow --prune` only removes rules that start
   with `Bash(bash <SCRIPTS>/`, and any such rule also makes `ours()` select the file. Running the prune on a
   file that was not selected therefore never changes a byte, prints nothing, and writes nothing. So "a file
   holding only rules under another plugin path is not selected" (criterion 4), and the claim that "a
   mutation that selects files by a rule for any plugin path fails a case" (criterion 5), cannot be tested.
   The implementer's note is right. Their two-part mutation (select by any plugin path AND prune under any
   directory) is the closest test that can fail, but it is not the mutation the criterion names.
2. **Criterion 6: "made in a way a root test run cannot bypass" cannot hold for the pre-write check.** The
   check is `os.access(W_OK)` on the file and its directory (Scope item 2, as 020's `not_writable` does).
   020's root-safe branch (a path component that is a regular file) cannot be reached here, because a
   pending file exists, so its parent is a directory. For root, `os.access(W_OK)` is true for every file on
   a writable filesystem. So no setup can make the exit-3-before-write case, or the "writability before
   staleness" rerun mutation, fail under root. The tests at `:153`, `:164`, and `:179` use chmod and skip
   under root, with the condition stated, as 020's permission-bit tests do. The one root-proof setup (a
   `<file>.tmp` directory, `:187`) goes through the write-failure path. That path prints a line for the
   failing file and for each later writable file, so it cannot meet "one line per such file" together with
   "a second, writable selected file is also unchanged".

The blocking findings below stay on the list. The implementer should fix them with the respec.

## Blocking findings

- `tests/acceptance/test_allow.py:515` - test - The wrong-type stderr regex is `^allow\.py: \S+: <key> is .*, not a JSON (object|array); nothing written\n$`. `\S+` accepts any token where the settings path goes, and `.*` accepts any value. Criterion 3 requires the line to name the settings file, and Scope item 1 says "The implementer's test pins the text the code prints". The pinned text recorded in the report (`top level is [1, 2]`) is not what the regex checks. - Why it matters: a wrong path in the message passes. - Direction: match `re.escape(self.settings)` in place of `\S+`, and give each row its expected value text (`[1, 2]`, `"x"`, `{"a": 1}`, `null`) in place of `.*`. Breaks that should fail it: in `scripts/allow.py` `require`, format `os.path.basename(path)` instead of `path` (before the fix the test passes, after it fails); or print `str(value)` instead of `json.dumps(value)[:40]` (row `null` prints `None`).
- `tests/acceptance/test_allow.py:460` - test - `test_print_lists_exactly_the_removed_rules_and_writes_nothing`, and criterion 2 ("`--print` ... writes no file or directory (also with `--user`)"). The test only re-reads an existing file's bytes. No `--print` run happens on an absent file, so a `--print` that creates `.claude/` is not caught. - Direction: add a `--print` run (repo file and `--user`) with no settings file present, and assert that `os.path.dirname(path)` does not exist afterwards. Precondition: the directory is absent before the run (assert it). Break: in `scripts/allow.py` `prune`, call `os.makedirs(os.path.dirname(path), exist_ok=True)` at the top of the `if print_only:` branch. The directory then goes from absent to present.
- `tests/acceptance/test_prune_sh_rules_migration.py:128` - test - The row name "the user file holds only another plugin's stale-looking rule: it is not selected" claims something no assertion can check, because selection cannot be observed (Spec gaps, first line). The row only checks that the file stays byte-identical, and that holds whether or not the file is selected. - Direction: once the spec decides, rename the row to what it checks ("... is left byte-identical"), or check whatever the respec makes observable.
- `tests/acceptance/test_prune_sh_rules_migration.py:43`, `:45`, `:48-50`, `:71`, and `tests/acceptance/test_allow.py:457` - convention - Code copied from 020 that no caller uses. The `World(real=...)` parameter, its branch, and the docstring sentence "`real` runs the plugin tree itself" have no caller: `Headers` uses `ScratchCase`. `self._printed = {}` is never read; in `test_python_allow_rules_migration.py:82-87` it backs `printed()`, which this file does not have. In the symlink test, `done = ...` is left over after its assertion was removed. - Direction: drop `real`, its branch, and that docstring sentence; drop `_printed`; call `self.s.run(...)` without assigning the result.

## Acceptance criteria

1. pass - `test_allow.py:427`, `:442`, `:451`. Stale, live, foreign, subdir, `py`, `Read`, non-string, `Bash(true)`, bare, and pinned rules all behave as the criterion says. My probe through a symlinked root confirms the result end to end.
2. fail (test gap) - The code passes (the `prune` print branch returns before any write). The "no directory" part has no test (blocking finding at `:460`). Output, rerun, no `.tmp`, and `--user` are covered at `:460`, `:475`, `:482`.
3. fail (test gap) - The code passes: `require` prints `allow.py: <path>: <key> is <json[:40]>, not a JSON ...; nothing written`, and the conflict check runs before `chdir`. The test does not check that the line names the settings file (blocking finding at `:515`). The other parts are covered at `:494`, `:520`, `:534`.
4. NEEDS_SPEC - The rows for both files, user-only, and neither pass (`:123`). "is not selected" cannot be observed (Spec gaps).
5. NEEDS_SPEC - The result and rerun pass (`:109`), and the `--prune`-less mutation is recorded as failing at `:115`. No mutation can catch "selects files by a rule for any plugin path" (Spec gaps).
6. NEEDS_SPEC - The behavior passes (`:153`, `:164`, `:179`, `:187`: exit 3, nothing written, quoted lines, `--user` only on the user line, a rerun that is read-only exits 0, and the writability-before-staleness mutation recorded as failing at `:176`). The root-proof clause cannot hold for the pre-write check (Spec gaps).
7. pass - `:203` (invalid JSON and an `allow` that is a string, each selected even though the repo file holds rules, nothing written to either file), `:219`, `:241`.
8. pass - `:252`: `optional` in both `state-version` and `upgrade-plan`, and template `>=` 21.
9. pass - The docstring has `--prune` in the usage line and in the flag text. The "Existing settings are kept" sentence is amended. `--print` and the output sentences cover `--prune`. The wrong-type exit is stated. It is in the `--prune` paragraph, a few lines after the sandbox wrong-type sentence rather than right beside it (note). `test_load_budget.py` and `test_allow_coverage.py` pass (my lint run).
10. partly unverified - I ran `commands.lint` at the tip and it is clean (shellcheck present). The implementer last ran the full suite at an earlier commit and re-ran the touched modules at the tip; I ran no acceptance suite (review runs none). No existing test changes an assertion: `test_allow.py` only gains lines.
11. pass - see Invariants.

## Invariants touched

- State upgrades are never skipped: holds. 021 and `stateVersion: 21` land together, and `migration-check.py` exits 0.
- Merging stays gated: holds. No `gh` call, and `--prune` only removes rules.
- Rules agree across agents / Plugin paths stay portable: no prompt file changed. `upgrade.md` step 2 already runs `.py` migrations and handles exit 3 with `normal-shell:`. `init.md` and `upgrade.md` list the owner's setup flags, which do not include `--prune`, so they are still true.

## Mutation record

`mutation-items.py check` over `origin/main` with `ENG-310-implementer-5.md` exits 0: every item has a row, and the hash is current. I read the failing lines: each is the item's own assertion, or the claim's assertion. Two exceptions:

- The `:148` row uses a two-part break (see Summary).
- The `:515` claim rows are real breaks, but they do not cover the path in the message (blocking finding).

## Bot reconciliation

No `reviewBot` block in REPO.md; skipped.

## Non-blocking notes

- `scripts/allow.py:32`: the amended `--print (without --prune) ...` docstring line is 118 characters. The rest of the docstring wraps at about 100.
- `scripts/allow.py:2` and `:7-8`: the opening sentence ("Merges ... allow rules into ...") and "The base group, always allowed, ... `--print` lists it." are not qualified for `--prune`, which merges nothing and lists only the rules it would remove. The ticket did not name these sentences, and the `--prune` paragraph does say "adds nothing".
- `migrations/021-prune-sh-rules.py`: because of the first spec gap, the `read_rules`/`ours` selection changes no outcome. It is kept because the design and Scope prescribe it.
- A whitespace-only settings file is not valid JSON to both `read_rules` and `allow.read_settings`, so the migration stops with allow's message. This is consistent with 020.

## Coverage

- Reviewed in full: all five changed files. For comparison I read `migrations/020-python-allow-rules.py` (full diff against 021), `tests/acceptance/test_python_allow_rules_migration.py`, `scripts/plugin.py` (`script_cmd`, `printed`, logical path), `commands/upgrade.md` step 2 and "Writing a migration", and the archived `allow.sh` history: no `:*`-form `.sh` rules were ever emitted, so `STALE_RULE`'s space-or-`)` lookahead covers every form.
- Probe: migration 021 run through a symlinked plugin root (`/tmp/review-ENG-310/probe.py`). Result as in the Summary.
- Lint: `commands.lint` at the tip, clean.
- REPO.md Review checklist: "Every diff" holds (no REPO.md field change beyond the `stateVersion` bump, which has its migration; no prompt files). "Scripts": the usage header matches `parse` and `main` and exit 2 for a conflict. Writes are gated by `passed()` on the `--print` plan, and `require` and `read_settings` raise before any write, so the check fails closed. No `-A`, nothing that relies on systemd PATH.
- UI inspection: not run. `commands.preview` is empty and the diff has no UI.
- Not run: the acceptance suite (review runs none).

## Spec gaps

- Acceptance criteria 4 and 5 - Selection cannot be observed. `allow --prune` only removes rules that start `Bash(bash <SCRIPTS>/`, and any such rule also makes `ours()` select the file, so running the prune on a file that was not selected changes nothing. Criterion 4's "is not selected" and criterion 5's "a mutation that ... selects files by a rule for any plugin path fails a case" therefore cannot be tested. - Fix: drop "is not selected" from criterion 4 (keep "stays byte-identical"). Replace criterion 5's selection-mutation clause with the testable alternative the implementer used (select by any plugin path together with pruning under any directory), or drop it. The Scope selection rule stays as it is. [mechanical]
- Acceptance criterion 6 - "made in a way a root test run cannot bypass" cannot be met for the pre-write writability check. The Scope's `os.access` check is always true for root on a writable filesystem, and the root-safe non-directory-ancestor case cannot be reached for a file that exists. The only root-proof failure (a `<file>.tmp` directory) takes the write-failure path, which prints lines for later writable files too. - Fix: state, as ENG-268 did, that the permission-bit cases skip under root with the condition stated, and that the root-safe coverage is the write-failure case (exit 3, stderr passed through, one quoted line for the failing file and each later file). [mechanical]

## Verdict

verdict: NEEDS_SPEC
tip: 342fc48b1c3f8f6bcb2db64d1fdfcdf12d194461

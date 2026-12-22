# ENG-268 review 6

- Branch `eng-268-migration-020`, tip 459c7e0e09a33dc596fa31d2b567ff53e97be13a, base `origin/main` (f85a7d6). This is the first review, so I reviewed the whole branch.
- Scratch: `worktrees/review-eng-268-migration-020`.
- Profile loaded: REPO.md, LESSONS.md, CONTEXT.md, INVARIANTS.md, spec-checklist.md, the style sources (CLAUDE.md, references/common.md, commands/upgrade.md), PROJECT.md, design/M7.md (Contracts "Migrations", Behavior rules for 020), the exemplar `tests/acceptance/test_lock.py` (ScratchCase), and the implementer report 5. There is no REVIEW.md.

## Blocking findings

1. `commands/manage.md:138` - invariant (Rules agree across agents) - (text)
   - What: the diff edits this line, and the line still says "(for an exit 3, with the printed `normal-shell:` command)", singular. The same diff changes `upgrade.md` step 2 to "show each printed command", because migration 020 prints one `normal-shell:` line per blocked file (`migrations/020-python-allow-rules.py:152-153`, `:163-164`).
   - Trace: in a headless drive pass, both `<code repo>/.claude/settings.local.json` and `~/.claude/settings.json` hold this plugin's rules. The sandbox keeps both read-only. 020 exits 3 with two `normal-shell:` lines. Fallback then tells the manager to file the handoff item "with the printed `normal-shell:` command", so the item can carry one of the two. The owner runs that one, and the next pass exits 3 again for the other file. That costs one more owner round trip, and owner attention is the thing this project saves. It also leaves manage.md and upgrade.md stating the rule two ways.
   - Direction: replace "(for an exit 3, with the printed `normal-shell:` command)" with "(for an exit 3, with each printed `normal-shell:` command)".
   - Facts kept: the item names the migration left; this applies to an exit 3; it carries the `normal-shell:` command text. The change adds 1 byte to manage.md (51564 of 55000), so rerun `test_load_budget.py`.

## Acceptance criteria

1. Old `.sh` rules gain the `python3` rules, and the rest of the file is kept: **pass**.
   - Code: `migrations/020-python-allow-rules.py:139-147` and `:156-159`. allow merges with `extend` and keeps the other keys.
   - Test: `T:123-134` checks order, the foreign rule, `model`/`env`/`deny`, no output and exit 0.
2. Settings-file selection: **pass**.
   - Code: `M:112-113` and `:139`.
   - Test: `T:136-163`, one row per case. The foreign row checks the user file is byte-identical.
3. Flag inference: **pass**.
   - Code: `M:46-50`, `:93-109` (the `RENAMES` reverse map, either interpreter, no existence check) and `:143-144` (per file).
   - Tests: `T:178-194`, 15 rows. The `serve stop` row is the rejected alternative. `pr.sh` is absent from the copy, so the bash `pr.sh` row covers the deleted-script case.
   - `T:196-208` covers flags not leaking between files and no network hosts.
4. The group table agrees with `allow`: **pass**. `T:210-220` runs on the real tree, one subtest per rule that each flag adds.
5. Idempotent: **pass**. `T:165-174` checks inode and bytes, no `.tmp` file, no output and exit 0.
6. Not writable, root-safe: **pass**.
   - Code: `M:116-121`. The nearest existing ancestor is a non-directory.
   - Test: `T:224-231`. Stdout is exactly `w.line()`, stderr is empty, and no `$HOME/.claude` is created.
7. Not writable, permission bits: **pass**. `T:233-242` skips under root with the condition stated, and `M:150-154` writes nothing before the check.
8. A write that fails past the check: **pass**.
   - Code: `M:160-165`.
   - Test: `T:244-259` uses a directory at `<user>.tmp`, which is root-safe. It checks the repo file is granted, the user file is byte-identical, allow's stderr is passed through, exit 3 and one line, and that the rerun converges with the repo file's stamp unchanged.
9. The `normal-shell:` line is one shell command: **pass**.
   - Code: `M:127-128` uses `plugin.printed("allow")` and `shlex.quote`.
   - Test: `T:261-273` uses spaced plugin and code paths, and two lines (the failing file and the later one).
10. A rerun after the owner's command needs no write access: **pass**. `T:275-288` skips under root. The pending check (`M:146`) runs before writability (`M:150`).
11. An unreadable file stops the run before any write: **pass**.
    - Code: `M:75-90` and the sort at `M:148`. `allow` fails on an unreadable file before writing.
    - Test: `T:292-306`, two rows.
    - For the string row, allow's "message" is an `AttributeError` traceback. The implementer reported this out of scope, and it is noted below.
12. Code repo or a script is missing, or the argument count is wrong: **pass**. `T:308-338`, with `M:61-66`, `:132-134`.
13. `state-version` and `upgrade-plan` read the `#` header lines, and the template's stateVersion is at least 20: **pass**.
    - Test: `T:342-356`. It uses `assertGreaterEqual`, as LESSONS requires.
    - `state-version.sh:20` uses `head -5`. `upgrade-plan.sh` prints `<file> required` lines.
14. upgrade.md and manage.md prose, and the two prompt tests: **fail**.
    - `upgrade.md:90-95` states the `.py` run form and its exit-3 handling, and `cleanup:` lines are collected at `:100`. "Writing a migration" (`upgrade.md:117-127`) names the `.py` form and its `#` header lines.
    - The manage.md denied wording is extension-neutral. A grep of commands, agents, pipelines, references, docs and README finds no `.sh`-only statement. `test_load_budget.py` (8 OK) and `test_allow_coverage.py` (20 OK) pass.
    - It fails on blocking finding 1: manage.md:138 still says one command where upgrade.md now says each.
15. `commands.lint` and the full suite pass; no existing test changes an assertion: **partly unverified**.
    - Lint: I ran the full `commands.lint` and added `py_compile` of `migrations/*.py`. It passed (LINT-OK).
    - The full acceptance suite is unverified: acceptance-test owns that run.
    - No pre-existing test changed: the only test path in the diff is the new file.
16. No INVARIANTS.md regressions: **fail**. See the invariants below.

## Invariants touched

- **State upgrades are never skipped**: holds. Migration 020 lands with `templates/REPO.md` stateVersion 20, and no state format changes.
- **Rules agree across agents**: does not hold. See blocking finding 1. Everything else agrees: `manage.md:114` defers to upgrade.md step 2, and the denied-migration wording is neutral.
- **Merging stays gated**: holds. The migration runs only `code-repo` and `allow`, with no `gh`.
- **Plugin paths stay portable**: holds. The new prompt text names no plugin path.

## Mutation record

- `mutation-items.sh check <task checkout> origin/main ENG-268-implementer-5.md` printed nothing and exited 0. I passed no `--skip-hash`, because no acceptance-test report of this ticket exists.
- I spot-read the claim rows against the test names: selection rows, write-as-you-check, writability-first, the unreadable-first sort, and the `serve stop` rejected alternative. Each failing line is the assertion that checks its claim.

## Bot reconciliation

REPO.md has no `reviewBot` block, so no bot ran.

## UI inspection

Not run: `commands.preview` is empty and the diff has no browser UI.

## Non-blocking notes

- **Symlinked plugin root**: `M:41`, together with `scripts/state-version.sh:21`.
  - state-version prints each pending migration as `realpath "$f"`, and upgrade.md runs that path. So under a plugin root reached through a symlink, `SCRIPTS` is the resolved path. Rules the owner wrote through the logical `${CLAUDE_PLUGIN_ROOT}` path then select no file, and the migration writes resolved-path rules that the prompts' calls do not match.
  - The ticket specifies the migration-file-relative logical path, and that is followed. The realpath comes from state-version, which is untouched. I did not confirm that Claude Code ever hands out a symlinked `CLAUDE_PLUGIN_ROOT`, so this is a note for whoever owns migration 021 and the state-version port.
- **Relative HOME loop**: `M:116-119`. A relative `HOME` whose first component does not exist makes `os.path.dirname` reach `""`, and the `while not os.path.lexists(node)` loop never ends. HOME is absolute in practice.
- **Timeout exit undocumented**: `M:175-177`. A timeout of an `allow` write on a readable file exits 1, while the header gives exit 3 for a failed readable write and exit 1 for a missing script. The header does not mention a timeout.
- **Quoting example in the header**: `M:25` shows the paths quoted as `'<scripts>/allow.py'`. `shlex.quote` leaves a path with no special characters unquoted.
- **chmod without cleanup**: `T:280-282` chmods the repo dir with no `addCleanup` before `migrate()`. A timeout there leaves a 0555 dir for `rmtree(ignore_errors=True)`.
- **Precondition not asserted**: `T:308` relies on the temp root being outside any git repo, and that precondition is not asserted. `GIT_CEILING_DIRECTORIES` would make it hold for sure. If it is violated the test still fails loudly, but allow would first write into the enclosing repo's `.claude`.
- **Test fixture not shared**: `World` (`T:42-60`) rebuilds the plugin-copy part of `FakePlugin` (`tests/acceptance/test_state_clone_migration.py:14-25`). FakePlugin has no way to name the root (needed for the spaced-path case) and stubs scripts instead of copying real ones, so this departure is reasonable.
- **allow crash (outside this diff)**: `scripts/allow.py:148-150` crashes with an `AttributeError` traceback on a non-object `permissions` or a string `permissions.allow`. It still exits before any write. This is the implementer's out-of-scope finding, and I confirm it from the code.

## Coverage

- Files reviewed: `migrations/020-python-allow-rules.py` (every line), `tests/acceptance/test_python_allow_rules_migration.py` (every line), and the `commands/upgrade.md`, `commands/manage.md` and `templates/REPO.md` hunks.
- Context read: `scripts/allow.py`, `scripts/plugin.py`, `scripts/code-repo.sh`, `scripts/state-version.sh`, `scripts/upgrade-plan.sh`, `manage.md` Load state steps 2-5 and Fallback, `references/manage/drive.md` handoffs, and `docs/guide.md:137`.
- REPO.md Review checklist: I applied Every diff, Engine prompts (`commands/**`) and Scripts (`migrations/**`). No git command, destructive step or systemd path is in the diff, and staging is not touched.
- No LSP tool was available.
- Not reviewed: the full acceptance suite run.

## Required fixes

- [ ] commands/manage.md:138 - (text) replace "(for an exit 3, with the printed `normal-shell:` command)" with "(for an exit 3, with each printed `normal-shell:` command)", then rerun `test_load_budget.py`.

## Verdict
verdict: REQUEST_CHANGES
tip: 459c7e0e09a33dc596fa31d2b567ff53e97be13a
text-only: yes

# ENG-181 review 6

- Branch: `eng-181-requirechecks-unrun-workflow`, tip `8553e3920400f11b0b86546c714dba4264de9e5a`, base `origin/main` (8c7cd80). Full review (first review of this ticket).
- Scratch: `worktrees/review-eng-181-requirechecks-unrun-workflow`, created with `checkout.sh scratch`.

## Blocking findings

1. `scripts/required-checks.sh:82` - correctness - The bare-key block reader stops at the first line indented two spaces or less and returns the items it collected so far. A block sequence at the key's own indent is valid YAML for `[ci]`:
   ```
   autoMerge:
     requiredChecks:
     - ci
   ```
   It is read as the empty list: exit 0, nothing printed. A probe of that text gave `rc=0 out=''`, also with `method: squash` after it and with `\t- ci` as the item. So a REPO.md that names `ci` in this common YAML style requires nothing. `ci-wait.sh` then runs only the single watch, and a head with only a passing `vercel` check qualifies and auto-merges. That is the exact defect this ticket fixes, and it fails silently.
   - Why it matters: it breaks the fail-closed rule (LESSONS, and the ticket's "a malformed value is not read as the empty list"). It also breaks PROJECT.md Decision 2026-11-23: hand readers "reject any form they do not know".
   - Direction: in `block()`, when the line that ends the block (indent at most 2, non-blank) starts with `-` once leading whitespace is stripped, call `fail(line.strip())` instead of `break`. This also covers a tab-indented item, since `lstrip()` strips tabs.
   - Header: update the syntax note at `scripts/required-checks.sh:9-11` to say that a `- ` item indented two spaces or less is a config error.
   - Test: add rows to `tests/acceptance/test_required_checks.py` `test_malformed_values_exit_the_config_code`:
     - `("block item at the key's indent", repo_md("  requiredChecks:\n  - ci\n"), "- ci")`
     - `("tab-indented block item", repo_md("  requiredChecks:\n\t- ci\n"), "- ci")`
   - What the rows show: at the tip the script exits 0 with empty stdout, so `:79` fails (0 != 5). After the fix it exits 5 with stderr `autoMerge.requiredChecks: unreadable value: - ci`. Reverting the new check to a plain `break` fails the rows again; record that break in the mutation table.

## Acceptance criteria

1. Pass. With `[ci]`, a head with only a passing `vercel` check does not qualify.
   - `test_ci_wait.py:98` row "only a passing vercel check" expects 124 and that `ci` is named (`:108`).
   - `test_checks_evidence.py:173` expects 124 with `...after 2s: ci)`.
   - Base regression record (implementer-5): `:102` and `:179` fail `0 != 124` at 8c7cd80.
2. Pass. Each bucket has a row: pass, pending, fail, cancel, skipping. Duplicates have rows: pass+fail and pass+pending. Breaks are recorded for "any pass satisfies" (`if "pass" in buckets: continue`) and for "skipping counted as pass".
3. Pass. The match is whole, on `name` or `workflow`. Rows "ci-extra is not ci" (substring and prefix breaks) and "workflow ci matches" (name-only break).
4. Pass. Row "one of two names absent".
5. Pass as written: every listed form is a row, and the malformed rows fail closed. See finding 1 for an unlisted form that is read as the empty list.
6. Pass.
   - `test_ci_wait.py:134`: exit 5, calls `[]`.
   - `test_checks_evidence.py:196`: exit 5, line has no `qualified at`, `gh_calls()==[]`, with the gh call log cleared per row.
7. Pass. The usage rows include no `--factory`, both option orders, and with and without an interval. The `checks-evidence.sh` usage test is unchanged.
8. Pass. `test_ci_wait.py:124`: bound 3, exit 124, more than one poll, elapsed under 5.5 s.
9. Pass. The `checks_evidence` setUp writes `requiredChecks: []`; the `run_pass` setUp asserts the template has `[]`. No pre-existing assertion changed. `EmptyListTest` covers absent and `[]` as the single watch.
10. Pass. `test_checks_evidence.py:184` has rows `[ci]` (124, `pr checks` called) and `[]` (0, no `pr checks`).
11. Pass. `test_run_pass.py:1489` records the args, including `--factory <factory>`. Exit 5 is an `error` item; exit 8 is the `ci babysitter` item.
12. Pass. The migration test covers:
   - insertion once, at three anchors;
   - idempotence;
   - kept values, including the bare-key block;
   - a missing file and a file with no block;
   - pending at N-1;
   - the template at least N.

   `test_pass_driver_migration.py` is loosened per the Scope rule. No test pins 013.
13. Pass.
   - `commands/manage.md` and `commands/init.md` name `requiredChecks`.
   - The one `ci-wait.sh` call in `commands/` (`manage.md:1787`) passes `--factory "$FACTORY_DIR" --bound 3600`.
   - `allow.sh` `ci-wait.sh *` matches the new call.
   - No doc says `requireChecks` alone guards a check that never ran.
14. Fail. No INVARIANTS.md regression, but the gate is not met while finding 1 stands. Merging stays gated in letter: no new `gh pr ready` or `merge` call.

## Invariants touched

- **Rules agree across agents**: holds.
  - The `manage.md` statements agree: step 3, Auto-merge conditions, Decline classes, and Mode `babysit` with exit 5 and exit 124 for both waits.
  - The Rebases restart prose defers to the Mode `babysit` call.
  - `agents/`, `pipelines/`, and `references/` hold no statement of `ci-wait`, `checks-evidence`, or `requireChecks`.
- **State upgrades are never skipped**: holds. `migrations/013-required-checks.sh` exists and `templates/REPO.md` has `stateVersion: 13`. 013 is still the next number on the base.
- **Merging stays gated**: holds. The diff only adds conditions; `merge.sh` is unchanged.
- **Plugin paths stay portable**: holds. The call uses `${CLAUDE_PLUGIN_ROOT}/scripts/ci-wait.sh`.

## The base failures the manager asked about

The `test_ci_wait.py:102` and `test_checks_evidence.py:179` failures (`0 != 124`) are not regressions. They are the Bug regression record: the branch's new tests were copied onto base 8c7cd80 and run there, and they must fail, because the base `ci-wait.sh` exits 0 when only `vercel` passes. On the branch the implementer reports both passing. I ran no acceptance tests (review gate rule).

## Mutation record check

I ran `mutation-items.sh <task checkout> origin/main`.
- Every printed item has a row in the implementer-5 table with its own `file:line`.
- Each table row's subtest count matches the test's rows: 14, 2, 2, 4, 6, 12, 9, 12, 3, 3, 3, 2, 3.
- The breaks were run at 4a9e67e. `git diff 4a9e67e 8553e39` over scripts, migrations, tests, and templates changes only base files (`babysit-start.sh`, `allow.sh`, `pass-context.sh`, `test_babysit_start.py`) and a 2-line comment in `ci-wait.sh`, so every record still applies.
- The Bug record fails at base on the assertion that names the bug (`:102`, `:179`). The `cw-base` break reproduces the base behavior.

## Lint

`commands.lint` passes: bash -n, py_compile, and shellcheck -S warning (shellcheck present).

## Bot reconciliation

`REPO.md` has no `reviewBot` block; skipped.

## Non-blocking notes

- `scripts/required-checks.sh:114` reads only the first `requiredChecks` line. A duplicate key (`[]` then `[ci]`) reads as empty. Failing on a second key would be safer.
- `commands/init.md:96-97`: "else its file name". With no `name:`, GitHub reports the workflow by its path (`.github/workflows/ci.yml`), so a bare file name offered as a required name would never match the `workflow` field and would poll to the bound. That fails closed, but the init offer could name the path.
- `scripts/ci-wait.sh:21`: Exit 124 says "stderr names each required name still absent or pending". With no required names and `--bound`, it prints "checks still pending" instead. The text is incomplete rather than contradicted.
- Out of scope, existing behavior: a babysitter GREEN after a `ci-wait.sh` exit 1 for a skipped required check is still recorded as GREEN in Mode `babysit`. The open-PR pass ignores that GREEN when `requiredChecks` is set, but the in-session walk's GREEN feeds Auto-merge through the Head pin. The ticket puts the babysitter's classification out of scope; it is worth a backlog item.
- `scripts/required-checks.sh` and `migrations/013-required-checks.sh` are mode 100644. Callers invoke them with `bash`, and there is precedent (`babysit-start.sh`, `005-task-clones.sh`).

## Coverage

- **Read in full:**
  - Scripts and templates: `scripts/ci-wait.sh`, `scripts/checks-evidence.sh`, `scripts/required-checks.sh`, the `scripts/run-pass.py` hunks with `add_handoff` and its sibling error items, `migrations/013-required-checks.sh`, `templates/REPO.md`.
  - Docs: the `commands/manage.md` and `commands/init.md` hunks with context (Head pin, Rebases restart), `docs/guide.md`.
  - Tests: all 6 test files.
- **Probed:** `required-checks.sh` on edge inputs: compact sequence, tab item, 4-space child, duplicate key, `#` inside quotes, CRLF, no front matter, tab after the colon.
- **Not run:** acceptance tests (gate rule). UI inspection does not apply: no browser UI, and `commands.preview` is empty.
- **Checked:** the `REPO.md` Review checklist (Every diff, Engine prompts, Scripts). No destructive step in the diff; the migration writes atomically through `.tmp` and `os.replace`.

## Required fixes

- [ ] scripts/required-checks.sh:82 - In `block()`, when the line that ends the block (non-blank, indent at most 2) starts with `-` after `lstrip()`, call `fail(line.strip())` instead of `break`, so a block item at the key's indent or a tab-indented item exits 5 instead of reading as the empty list. Update the header at lines 9-11 to say a `- ` item indented two spaces or less is a config error. In `tests/acceptance/test_required_checks.py` `test_malformed_values_exit_the_config_code`, add rows `("block item at the key's indent", repo_md("  requiredChecks:\n  - ci\n"), "- ci")` and `("tab-indented block item", repo_md("  requiredChecks:\n\t- ci\n"), "- ci")`. Today they fail at `:79` (exit 0 instead of 5); after the fix they pass. Record the break (revert to a plain `break`) in the mutation table.

## Verdict
verdict: REQUEST_CHANGES
tip: 8553e3920400f11b0b86546c714dba4264de9e5a
text-only: no

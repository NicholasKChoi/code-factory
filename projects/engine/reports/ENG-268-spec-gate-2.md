# ENG-268 spec-gate report 2

Ticket: `tickets/ENG-268-migration-020.md` (Feature, high, M7). Base `origin/main` (highest migration 019, `stateVersion: 19`). ENG-267 (`allow.py`) is still draft, so I read its ticket for the end state `allow.py` will have.

ticket-lint: no errors. Two warnings:
- `sibling-overlap` with ENG-307. No file overlap: ENG-307 is the drive-loop model and this ticket is a migration. They can run in parallel.
- `review-only` on criterion 9 (the `upgrade.md` and `manage.md` wording). That criterion is on prompt text, which may stay reviewer-confirmed. It also names `test_load_budget.py` and `test_allow_coverage.py`. Fine.

Checked and fine:
- **Grounded scope (item 1).** `scripts/plugin.py` has `script_cmd` and `RENAMES` at the base. `upgrade.md` step 2 and "Writing a migration" exist. The `manage.md` Fallback text "a denied `.sh` migration's file" is at line 137. `state-version.sh` and `upgrade-plan.sh` read `head -5` by substring, as the ticket says. `migration-check.sh` reads the number from the first three digits whatever the extension.
- **Docs (item 11).** My grep of `commands/`, `agents/`, `pipelines/`, `references/`, `docs/`, and `README.md` finds only the sites the ticket names (`upgrade.md` step 2 and "Writing a migration", `manage.md:137`). `docs/guide.md:56` is already neutral.
- **Existing tests (item 2).** No existing test pins `stateVersion` 19, a migration count, or `migrations/*.sh` globs beyond `ci.yml`, which is out of scope. Existing migration tests build their own plugin copies.
- **Hotspots (item 16).** Each has a failing test:
  - writability check order: criteria 6 and 7 (`mutation` named).
  - no write when any selected file is unwritable.
  - file selection by plugin path.
  - flag under-inference, and the group table against `allow --print`.
  - idempotence.
  - `--with-network` never inferred.

## Notes

- `plugin.printed("allow")` shell-quotes the path. The `normal-shell:` line in Scope is shown unquoted. The test should match on a path with no special characters, or Scope should say the path is quoted as `printed` does.
- A `FileNotFoundError` from `script_cmd` (neither `allow.py` nor `allow.sh` exists) is not described. Treat it like the `code-repo` failure: message on stderr, non-zero exit, nothing written.
- A migration run is not in the allow list at the base (neither `.sh` nor `.py`). A `claude -p` drive pass therefore hits the same denied-call fallback for 020 as for any `.sh` migration. This is not new, but "installs the rules before any port is called" holds only where the migration call is permitted.

## Spec gaps

- Scope "Not writable (sandbox)", Acceptance criterion 6, and Unverified assumptions - the ticket checks `os.access(W_OK)` on the file, or on the nearest existing ancestor directory, and offers `chmod` or "a parent that is a file" as the way tests make a path unwritable. The criterion also demands a way "a root test run cannot bypass". These disagree. `chmod` is bypassed by root. A parent that is a regular file makes the nearest existing ancestor that file, not a directory, and `os.access(file, W_OK)` is true for root, so the write then fails with an error. The ticket does not say what happens when the check passes but the write raises `OSError`. An implementer guesses between a traceback, exit 1, and exit 3. Fix: define "not writable" as either `os.access` false on the file or nearest existing directory, or an ancestor on the path that is not a directory. Also state that an `OSError` from `allow`'s write after a passing check counts the same way (the `normal-shell:` line, exit 3). Then name an unwritable construction that works as root, such as a path component that is a regular file.
- Scope "Running allow" and Acceptance criterion 7 - with two selected files, the repo file is written first. If the user file is then invalid JSON or has a wrong-typed value, `allow` exits non-zero after the repo file is already changed. Criterion 7 only says the invalid file stays byte-identical. The ticket does not say whether the migration must write nothing when any selected file fails (as it does for an unwritable one), or may leave the repo file updated. This is a high-risk write to the owner's settings with no test pinning the outcome. Fix: state the rule. Either run `allow --print` for every selected file first and write only if all succeed, or say the earlier write stays and a rerun converges. Then add a criterion with two selected files, the second invalid, asserting the stated outcome for the first file's bytes and exit code.

## Verdict
verdict: NEEDS_SPEC
gaps: 2 owner=0 mechanical=0

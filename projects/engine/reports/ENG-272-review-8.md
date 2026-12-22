# ENG-272 review 8

Branch `eng-272-port-state-version`, tip `449a2a33cbc62b236889d485d0de53867c9d6f2d`, base `origin/main` c4a1099. This is rework 1 of the tip this gate bounced in review 6 (`1598c96`). The rework was not text-only, so I reviewed the delta `1598c96..449a2a3` (one commit, 2 files) and what it touches. I also re-checked the full branch's test files against the Bar.

## Blocking findings

None.

## Required fixes from review 6

1. `scripts/state-version.py:41` now reads `repo_md = f"{state}/REPO.md"`: **landed**.
   - The new test `test_state_version.py:73` asserts `/REPO.md` is absent, then runs the script with `""` and `cwd` set to the state dir, which holds `REPO.md`.
   - It expects exit 2 and stdout `no REPO.md in \n`.
   - Record break B8 (reverting to `os.path.join`) fails `:75`.
   - My probe: `python3 state-version.py ""` in a dir holding `REPO.md` (`stateVersion: 1`) prints `no REPO.md in ` and exits 2.
2. The four kind and extension blocks are merged into `KindTest.test_kind_by_content_and_extension` (`:94`): **landed**.
   - The rows are `(name, [(file, text or bytes, kind), ...])`, each run under `subTest(name)`.
   - Each row gets a fresh migrations dir (`shutil.rmtree` and `os.makedirs`) and asserts `self.pending()` against the realpath and kind lines in row order.
   - All four case names are kept as row names, and each row has its own claim row in the record.
   - `test_marker_in_the_first_five_lines_...` is unchanged.

## Acceptance criteria

1. Model, both impls, exits, and `.sh` absent: **pass**. The model and its test are unchanged since review 6, which passed this criterion.
2. Outputs and exits for missing, current, ahead and behind: **pass**. Unchanged `:48`, `:52` and `:60`.
3. Kind as a substring of the first five lines: **pass**.
   - Line 5 vs line 6 is covered at `:86`.
   - The table rows at `:96` to `:108` cover a longer line, short and empty files, `.py` yes and no, and invalid UTF-8.
   - The whole-line break B12 and the line-1-only break B14 each fail `:120`.
4. `stateVersion` parsing: **pass**. `VersionTest` is unchanged.
5. Symlinks and extensions: **pass**. Symlink tests are at `:144` and `:152`; the extension row is at `:109`, where B16 fails it.
6. No argument: **pass** (`:78`).
7. `upgrade-plan.sh` runs `state-version.py`: **pass**. Unchanged since review 6.
8. Tests switched to the `.py`, assertions kept: **pass**. Unchanged; the delta's test edits are the ones the review 6 Required fixes dictated.
9. Prompts: **pass**. A grep of `commands agents pipelines references docs README.md scripts` for `state-version.sh` finds nothing.
10. Load budget, allow coverage, lint, full suite: **pass** for lint, which I ran in full and which exits 0 (shellcheck present; allow coverage 20 OK; load budget 8 OK; migration-check). The full suite is **unverified** by review, since review runs no acceptance suite. The implementer reports 103/103 modules at this tip.
11. Empty `<state-dir>` reads `/REPO.md` (rework 1): **pass**. Evidence: `:73` and B8 above, plus my probe.
12. No INVARIANTS.md regressions: **pass**.

## Invariants

- **State upgrades are never skipped:** holds. The delta brings the REPO.md lookup back to the base's behavior, so an empty argument no longer reads as current.
- **Rules agree across agents, Plugin paths stay portable:** holds. No prompt changed in the delta.
- **Merging stays gated:** holds. No `gh` call.
- **No owner answer is lost:** not touched.

## Mutation record

- I ran `mutation-items.sh check <task checkout> origin/main` with `ENG-272-implementer-5.md` and `ENG-272-implementer-7.md`. It printed only `skipped tests/acceptance/models/state-version.json: unrecognized test file kind` and exited 0, and the hash is current.
- No acceptance-test report of this ticket exists, so I used no `--skip-hash` or `--skip-item`.
- I read every failing line in report 7, and each one is the item's own assertion.
- B15 (strict decode) is the one indirect case: it fails on the helper's stderr assertion `:40`, reached from `:120`. That assertion does check "does not fail the run".
- The claim rows now use the `claim <file:line>` form.

## Doc claims

- The `scripts/state-version.py:40` comment reads "Not os.path.join: an empty argument checks /REPO.md, never one in the working directory." It is true, since `f"{''}/REPO.md"` is `/REPO.md`.
- It meets the comment bar because it names a rejected alternative a reader would otherwise bring back.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so the bot did not run.

## Non-blocking notes

- Review 6's notes still stand and are out of this delta:
  - An unreadable REPO.md makes the port exit 1, where the base exited 2.
  - An unreadable `migrations/` dir makes the port exit 1, where the base exited 0.
- The manager may route them as a BACKLOG `[follow-up ENG-272]`.

## Coverage

- **Reviewed:** the delta, which changes `scripts/state-version.py` and `tests/acceptance/test_state_version.py`, plus the whole of `test_state_version.py`. The other test files in the branch are unchanged since review 6.
- **Siblings:** the table style matches `VersionTest` in the same file (`:124`).
- **Review checklist:** applied Every diff and Scripts. The delta has no REPO.md field change, no git command and no destructive step.
- **Not run:** UI inspection (`commands.preview` is empty and there is no UI). The LSP tool is not available. Acceptance and model tests were not run, per the review rule.

## Verdict
verdict: APPROVE
tip: 449a2a33cbc62b236889d485d0de53867c9d6f2d

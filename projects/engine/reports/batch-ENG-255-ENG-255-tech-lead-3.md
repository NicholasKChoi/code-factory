# Tech-lead: batch ENG-255-ENG-255

## Decision

No blockers and no untested hotspots, so I opened the draft PR.

- https://github.com/NicholasKChoi/code-factory/pull/344
  - base: `main`
  - kind: new
  - head pushed: 44a61a5414d1c122d04001224fca59540ab455c8
  - branch: `eng-255-model-gate-skip-runlog-scripts`

### Merge risk
**medium** - touches public surfaces (three new script CLIs, manage.md's Gate order, Risk and model choice, and Run log contracts, and the driver's acceptance gate decision). The change is backward-compatible, a revert undoes it, and it touches no `criticalPaths` symbol.

### Review focus
- [`scripts/gate-skip.py:157-181`](https://github.com/NicholasKChoi/code-factory/pull/344/files#diff-d9aecaeee4a24233e85cda073e0cd28287ede60919e157729fc888ff28ef75cdR157-R181) - if a skip rule is checked before the spec and criteria rules, a `low` or Chore task that adds an acceptance spec skips acceptance-test, and its spec never runs before the PR - check that rules 2 and 3 come before `low` and `chore`, and that rules 6 to 8 judge every changed path (an empty diff runs) - pinned by [`tests/acceptance/test_gate_skip.py`: test_each_reason_in_order](https://github.com/NicholasKChoi/code-factory/pull/344/files#diff-437d22cd3c94d5accaaf162c08161faa18e87c086d8651551c1161304dad5ba7R89-R112)
- [`scripts/run-pass.py:908-921`](https://github.com/NicholasKChoi/code-factory/pull/344/files#diff-aff3d7233bfe32e409a6b326423d24136ebc2bc5baf6de6c7315f0b6e98821c6R908-R921) - if the error path fell through to the skip branch, a task whose skip check fails would be set `tested` without acceptance-test - check that a `GateError` forces a launch and logs an `issue:` line - pinned by [`tests/acceptance/test_run_pass.py`: test_skip_check_error_logs_an_issue_and_launches](https://github.com/NicholasKChoi/code-factory/pull/344/files#diff-13d8bec31d13007a927fb086337f8ef5ec886c4f55bd46e93c2b3476e6be3a06R663-R671)
- [`scripts/runlog.py:69-81`](https://github.com/NicholasKChoi/code-factory/pull/344/files#diff-88bb760a889b3cc53a248f69f69bfd82836f8d1bb94f97379d88684d47301366R69-R81) - if the wrong log were resumed (an older log without an `ended` line, or a pick by modification time), a session would append its events to another session's log - check that only the newest log by name is resumed and that a create never opens an existing file for writing - pinned by [`tests/acceptance/test_runlog.py`: test_resume_picks_the_newest_by_name_not_by_mtime](https://github.com/NicholasKChoi/code-factory/pull/344/files#diff-4beee4eb1a60463467b9a4bae95e5901c25e316f7e1b931a10654be1a5fe718bR103-R117)

## What I reviewed

- **Commit range:** 6 commits, `3ddccee5..44a61a54`. The bottom base is the merge-base with `origin/main`.
- **Files:**
  - `scripts/gate-skip.py`, `scripts/model.py`, `scripts/runlog.py` (all new)
  - `scripts/run-pass.py`, `commands/manage.md`, `docs/guide.md`
  - tests: `test_gate_skip.py`, `test_model.py`, `test_runlog.py`, and the edits to `test_run_pass.py`
- **Size:** +1268/-238 in total. Reviewable code is +640/-236 once the tests (+628/-2) are left out.
- **Stack check:** the branch's diff against `main` holds only this task's commits. It is a standalone PR, and the stack footer lists only #344; ENG-258, which depends on this task, has no PR yet.
- **Issue line:** none, because the ticket Source names no `GitHub issue #<n>`.

### Conflicts with main

Main moved from `3ddccee5` to `6c0bbb62` with two commits: 87bebda5 (drive usage cap and agent-phase) and 6c0bbb62 (manage.md Drive, next, and Checkouts sections). `git merge-tree` of `origin/main` with the branch is clean, with no conflicts.

The two changes also fit together:
- Main's diff does not use `create_log`, `log_name`, `choose_model`, the old run-log resume rule, or the Risk and model choice table.
- The merged manage.md restates none of the moved rules.

I did not rebase.

### Invariants checked

- **State upgrades are never skipped:** no template, REPO.md field, or state format changes, and the `models:` comment's "Risk and model choice" heading is kept.
- **Rules agree across agents:**
  - The moved rules are stated once, in the script headers.
  - The only other skip statement, manage.md Rework in place's text-only skip, is out of scope by design.
  - `agents/acceptance-test.md` and the pipelines only point at Gate order.
- **Merging stays gated:** none of the scripts calls gh.
- **Plugin paths stay portable:** the new manage.md calls use `${CLAUDE_PLUGIN_ROOT}`.

The batch-ENG-255-ENG-255-suite-2 report records the suite as PASS.

## Non-blocking notes

- **`.md` files count as docs.** Rule 6 (`docs-only`) treats every `.md` file as docs, as the ticket specifies. In this repo, `commands/`, `agents/`, `pipelines/`, and `migrations/*.md` are product files.
  - The driver (`scripts/run-pass.py` `acceptance_launch`) now skips acceptance-test, as `docs-only`, for a standard or high prompt-only or migration-only diff that adds no spec and whose criteria do not call for one. Before this change it ran there.
  - The acceptance suite cannot pin prompt wording, and CI still runs the suite, so little evidence is lost.
  - It is worth a later look for migration-only diffs.
- **Uncaught exceptions in `gate_skip.decide`.** It catches only `GateError`. A non-UTF-8 ticket file would raise `UnicodeDecodeError` (not an `OSError`) out of `read_row` and stop the pass. I found nothing in production that writes such a ticket, so this is not a blocker.
- **Header rows.** `runlog.py`'s header lists every row `state.graph` returns, while the old prose said "every live row". The archived rows live in ARCHIVE.md, so in practice this is the same set.

## Verdict
verdict: OPENED
pr: ENG-255 344 44a61a5414d1c122d04001224fca59540ab455c8 new

# ENG-314: stale-body.py check rejects a repo argument without a slash as a usage error

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: Merging stays gated (Paths include scripts/**; `stale-body check` PATCHes a PR body through `gh api` and never readies or merges a PR, and this fix keeps that: it adds a rejection before any `gh` call)
- **Unverified assumptions**: none
- **LOC estimate**: 10 (`scripts/stale-body.py`: one argument check in the usage-validation block, plus the model input and its transition; tests excluded)
- **Depends on**: ENG-278, ENG-279
- **On merge**: none
- **Source**: BACKLOG.md follow-up of ENG-278 (`stale-body` `check` crashes when its repo argument has no `/`)

## Context

`stale-body check <host/owner/repo> ...` splits its repo argument at the first `/` (`host, slug = repo.split("/", 1)` in the `check` branch of `scripts/stale-body.py`, the same line in the heredoc of `stale-body.sh` before ENG-278). An argument with no `/` makes the unpack raise `ValueError`, so the script dies with a traceback and exit 1, a code its header does not document (0, 2, 3); the header says a usage error exits 2 with a stderr message and no `gh` call or change. The split runs before the PR loop, so it fails even when no PR is checked. The argument-validation block checks the PR numbers, reason, exit code, project dir, and log path but never the repo, and no test passes a slash-less repo (the tests' `REPO` constant always has slashes), so nothing caught it. The only other reader of the repo value is the `gh pr view --repo` call, which sits after the split. Callers (`scripts/automerge.py` `stale_body`, `scripts/gate.py`, `scripts/run-pass.py`) pass the configured `<host>/<owner>/<repo>`, so the crash needs a hand-run or misconfigured call; this is why it is low priority.

Docs: `references/manage/prs.md` Batch gate (Stale PR body; names the script's header as the contract)

## Scope

`scripts/stale-body.py`, `tests/acceptance/models/stale-body.json`, and `tests/acceptance/test_stale_body_model.py` are new files from ENG-278 (not at the base yet; at the base the script is still `stale-body.sh`). ENG-279 edits the same script's docstring, so this ticket waits for it.

1. `scripts/stale-body.py` (new in ENG-278): in the `check` arm of the argument-validation block (the one that already calls `usage` with exit 2), reject a repo argument that has no `/` through the existing `usage` helper: exit 2, a stderr message that names the script and the bad repo, the usage lines, no `gh` call, no file or log change, empty stdout. The check runs with the other argument checks, before any `gh` call. Leave the later `repo.split("/", 1)` as it is. Keep the rule to "no `/`"; a one-slash value is out of scope.
2. Model (new files in ENG-278): `tests/acceptance/models/stale-body.json` (ENG-278) gets a usage-error input for a slash-less repo and its transition (`from: *`, exit 2, same stderr pattern shape as the other usage inputs), and `tests/acceptance/test_stale_body_model.py` builds that input's argv. The model stays total. After it, the model's `sh` impl, run from `origin.commit`, would crash with exit 1 on this input: the implementer records how the model marks an input that only the `py` impl satisfies, per the format ENG-264 defines (an `origin.commit` already ahead of the `.sh`'s deletion makes the `sh` impl absent, in which case nothing more is needed). If the format has no way to do that, the implementer raises it as a spec gap instead of weakening the row.
3. `tests/acceptance/test_stale_body.py`: add the case as a row of the `UsageTest` table that already asserts exit 2, the script name in stderr, empty stdout, no `gh` call, and an unchanged reports dir. That table runs `check` with a log and project dir that exist, so the repo argument is the only thing wrong in the new row.
4. Docs and comments made untrue: none. Searched the code repo's docs, prompts, and comments for `stale-body` and `host/owner/repo`: the script's own usage text already states `<host/owner/repo>` and exit 2 for a usage error, and no prompt or doc states a repo-argument format. The implementer leaves the docstring as is.

**Out of scope:** validating the repo beyond containing a `/` (one slash, empty host or slug); changing the `gh` call forms; the `.sh` (ENG-278 deletes it); any other crash path in the script.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `stale-body.py check` with a repo argument that has no `/`, an existing project dir and log, and no PR arguments exits 2 (not 1), prints no traceback, writes a stderr message naming `stale-body.py`, prints nothing on stdout, makes no `gh` call, and changes no file in the project dir; the same with PR arguments given. A test fails at the base, where this exits 1 with a `ValueError` traceback.
- [ ] A repo argument with slashes (`host/owner/repo`) is still accepted: the existing `check` tests keep their assertions and pass.
- [ ] The model has a usage-error input for the slash-less repo, is total, and `test_stale_body_model.py` passes for the `py` impl.
- [ ] Existing tests keep their assertions; the implementer lists every test edited.
- [ ] No INVARIANTS.md regressions

## Open questions

none

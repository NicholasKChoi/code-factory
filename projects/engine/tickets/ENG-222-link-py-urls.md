# ENG-222: Add link.py to build PR, preview, code, and state-file URLs

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M5
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Merging stays gated (a new script under `scripts/**` that calls `gh`; it only reads); Rules agree across agents (`commands/upgrade.md` gains a bullet for the new allow rule); Plugin paths stay portable (the same bullet names the script without an absolute path)
- **Unverified assumptions**: `gh pr view <n> --json headRefOid` returns the PR head's full commit SHA; `gh api` on the repo's `deployments` endpoint filtered by `sha` returns objects with `id` and `created_at`; the `statuses` endpoint of a deployment returns objects with `state`, `created_at`, and `environment_url` (empty or absent when the deployment has none); `git fetch origin` leaves the previously fetched `origin/<branch>` ref in place when it fails; the host's blob view numbers lines split at `\n`, with a final `\n` opening no extra line, so `#L<n>` up to that count highlights a real line
- **LOC estimate**: 180 (`scripts/link.py`: REPO.md reader, four subcommands, URL builder; one allow rule line; one upgrade.md bullet)
- **Depends on**: none
- **On merge**: none
- **Source**: M5 criterion M5.2; `design/M5.md` section `scripts/link.py` and its Behavior rules rows for link.py; plan `plans/M5.md` outline A and Design questions 1 and 2

## Context

Board items need clickable URLs (PR, preview, code at the base tip, state files at the pushed state tip), but no script builds one today; `agents/research.md` hand-builds blob permalinks and forbids linking a state-dir file. This ticket adds only the script that builds them; the board field that holds the URLs and the filers' prose that calls it are separate tickets.

## Scope

New `scripts/link.py` (stdlib only, executable, `python3`), whose header states the contract below (script lessons: stdout line forms, every exit code, and what a caller does on each).

CLI, from the design:

```
link.py code <FACTORY_DIR> <path>[#L<a>[-L<b>]]
link.py state <FACTORY_DIR> <path>[#L<a>[-L<b>]]
link.py pr <FACTORY_DIR> <n>
link.py preview <FACTORY_DIR> <n>
```

Output and exits: exit 0 prints exactly one URL line on stdout. Exit 3 prints nothing on stdout and one reason line on stderr; the caller then writes the plain path or nothing. Exit 2 is a usage error (unknown subcommand, wrong argument count, `<n>` not a positive integer, `FACTORY_DIR` not a directory), usage on stderr; a caller treats it as a bug. The header lists these per subcommand, with what each caller does on each exit (0: use the URL; 3: plain path or nothing; 2: a bug, named in the report).

Inputs and readers:

- `REPO.md` is `<FACTORY_DIR>/REPO.md`. Read the top-level scalars `host`, `repo`, `baseBranch`, `stateBranch`, `pushState` with a hand reader that accepts a bare or quoted scalar with an optional trailing `# comment` and rejects any other form (PROJECT.md Decisions 2026-11-23), not a schema library. A missing or unreadable `REPO.md`, or an empty `host` or `repo`, is exit 3.
- The code repo path is the output of `scripts/code-repo.sh <FACTORY_DIR>`; `code` runs git there, `state` runs git in `FACTORY_DIR` (a clone of the state branch).
- Every `code` and `state` call first runs `git fetch --no-auto-maintenance origin` in its repo. A failed fetch (offline) is not an error: the call goes on with the last fetched `origin/<branch>`, and exits 3 when that ref does not exist.

URLs are `https://<host>/<repo>/blob/<full 40-char sha>/<path>[#L<a>[-L<b>]]`, the SHA being `origin/<baseBranch>` (`code`) or `origin/<stateBranch>` (`state`) as resolved by `git rev-parse`, never the branch name. `pr` is `https://<host>/<repo>/pull/<n>` with no network call. Path segments are URL-encoded; the `#L<digits>[-L<digits>]` suffix is parsed only at the end of the argument, and any other `#` is part of the path and encoded.

`code` exits 3 when the path is not a file at `origin/<baseBranch>` (a directory, or absent), or a line or range is outside it: lines are 1-based, `a` and `b` must be at most the file's line count, and `b < a` exits 3. The line count is the number of lines as the host's blob view numbers them: lines end at `\n`, a final `\n` does not open another line, a last line without a final `\n` still counts, and an empty file has no valid line (every `#L` on it exits 3). The count is taken from the blob's bytes at the resolved SHA, not the working copy.

`state` takes a path relative to the state dir, with the same `#L` form and line check as `code`. An absolute path under `FACTORY_DIR` is made relative; a path that resolves outside `FACTORY_DIR` (including through `..`) exits 3. It exits 3 when `pushState` is not true, the file is not at `origin/<stateBranch>`, or it differs from the working copy (`git diff --quiet origin/<stateBranch> -- <path>` fails, so an unpushed edit is never linked); a path with no working copy file also exits 3.

`preview <n>`: take the head SHA from `gh --repo <host>/<repo> pr view <n> --json headRefOid`; list the deployments for that SHA, order them newest first by `created_at`; for each, read its statuses and take its newest status; the first deployment whose newest status has `state` `success` and a non-empty `environment_url` wins, whatever its environment; print that `environment_url`. Exit 3 when `gh` fails (any call) or no deployment qualifies. All `gh` calls use `--repo`/the repo from REPO.md, per common.md.

`scripts/allow.sh`: add `"Bash(python3 $scripts/link.py *)"` to the base-group `rules=(...)` next to the other `python3` rules. No migration: `/code-factory:upgrade` already checks the rules `allow.sh --print` lists.

Docs and comments this makes untrue (found by search): `commands/upgrade.md`, in the list of scripts and what a missing rule denies, gains a bullet for the new script (`scripts/link.py`) saying the call that builds a board item's URL is denied in a drive pass, so the item carries no link. No other doc names a statement that becomes untrue: `agents/research.md` and the guide's board section still describe hand-built permalinks, but the ticket that makes filers call `link.py` rewrites them, so this ticket leaves them as they are.

Tests: new `tests/acceptance/test_link.py` on `ScratchCase` (`tests/acceptance/fixture.py`; shape of `tests/acceptance/test_lock.py`), with the scratch code repo pushed to its bare origin and the state clone. The scratch `REPO.md` is the template's, so the test sets `host`, `repo`, `stateBranch`, and `pushState` itself. `preview` needs several `gh` answers, so the test writes its own `gh` shim in the scratch `bin` dir that answers by arguments (`Scratch.stub_gh` returns one canned answer). Existing tests that pin the `allow.sh --print` rule list: `tests/acceptance/test_allow.py` asserts only a minimum count, and `tests/acceptance/test_allow_coverage.py` reads the rule list against prompt calls; neither depends on this change (searched: no test pins the whole rule set), so no existing test changes.

**Out of scope:** the `links=` board field and `render()` (a separate ticket); the filers' prose in `agents/research.md`, `agents/debugger.md`, `commands/manage.md`, `pipelines/debug.md`, and `templates/QUESTIONS.md`, plus the guide (a separate ticket); a REPO.md preview URL template; `drive-end.py`.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `link.py pr` prints the pull URL for a positive integer without a network call (it works with `gh` failing); `<n>` that is zero, negative, or not an integer exits 2. A test fails if `pr` calls `gh` or accepts `0`.
- [ ] `link.py code` prints a blob URL whose SHA is the full SHA of `origin/<baseBranch>`, not the branch name, and a test makes the base tip differ from the local checkout's HEAD so a URL built from HEAD or the branch name fails.
- [ ] (respec 1) `code` exits 3 (empty stdout, a stderr reason) for: a path absent at the base tip, a directory, a line past the file's line count, a range with `b < a`, and a line of 0. A line or range inside the file prints the URL with the `#L<a>` or `#L<a>-L<b>` suffix. Line-count boundary cases, each with a test: in a file ending in `\n`, its last line is accepted and the line after it exits 3 (a test fails if the final `\n` is counted as opening a line); in a file whose last line has no final `\n`, that last line is accepted (a test fails if only `\n` characters are counted); in an empty file, `#L1` exits 3. A test per case.
- [ ] A path with a space and a path with a literal `#` that is not a `#L` suffix are URL-encoded in the printed URL and resolve to the right file.
- [ ] `code` and `state` after a fetch that fails (origin unreachable) use the last fetched `origin/<branch>`; with no such ref they exit 3. A test removes or breaks the remote and asserts both.
- [ ] (respec 1) `state` prints a blob URL at the SHA of `origin/<stateBranch>` for a pushed file that equals its working copy, for a path relative to the state dir and for the absolute path of the same file; with `#L` it applies the same line check and line-count rule as `code`: a test shows its last line accepted and the line after it exiting 3.
- [ ] `state` exits 3 for: `pushState` false (the file is otherwise pushed and equal), a file not at `origin/<stateBranch>`, a pushed file whose working copy was edited and not pushed (a test fails if the diff check is dropped), a path resolving outside `FACTORY_DIR` by `..`, and an absolute path outside `FACTORY_DIR`.
- [ ] A `REPO.md` missing `host` or `repo` (or empty) makes `code`, `state`, and `pr` exit 3 with a stderr reason; a `REPO.md` value in a form the reader does not know exits 3 rather than being guessed.
- [ ] `preview` prints the `environment_url` of the newest deployment for the PR head SHA whose newest status is `success` with a non-empty `environment_url`, in any environment. Cases, each failing at a wrong implementation: two deployments with different `created_at` where the older is listed first (the newest successful one wins, so ordering is by `created_at`, not list order); a newest deployment whose newest status is not `success` while an older status of it was (it is skipped); a newest successful deployment with an empty `environment_url` (an older qualifying one is chosen); deployments in different environments (the environment name never filters).
- [ ] `preview` exits 3 when `gh` fails on any of its calls and when no deployment qualifies; the stdout is empty in both.
- [ ] Every exit 0 prints exactly one line on stdout; every exit 3 prints nothing on stdout. An unknown subcommand, a wrong argument count, and a `FACTORY_DIR` that is not a directory exit 2.
- [ ] `allow.sh --print` lists a rule that matches a `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/link.py ...` call (a test over the printed rules), and `commands/upgrade.md` names `link.py` and what its denial costs (review-checked prose).
- [ ] (respec 1) `scripts/link.py` is executable: `tests/acceptance/test_link.py` asserts `os.access` on it with `os.X_OK`. Its header states the stdout line forms, every exit code, and the caller action per exit (review-checked prose).
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-13

- Underspecified: the `#L` line check said "at most the file's line count" without how a final newline or an empty file counts, and the executable bit was left to review though a test can read it.
- Changed: Scope states the line-count rule (blob-view numbering, final `\n` opens no line, empty file has no valid line); the `code` and `state` criteria name the last-line, one-past, no-final-newline, and empty-file cases; the executable criterion is a test on `os.access`; Unverified assumptions add the host's line numbering.
- No branch work exists yet; nothing to keep or discard.

## Rework 1 - 2026-12-13 (review)

Source: reports/ENG-222-review-6.md; passed tips: none; bounced tip: 6d8fec1

### Required fixes


- [x] tests/acceptance/test_link.py:115 - Push a state file first (`self.push_state("notes/a.md", "a\n")`) and use `("state", "notes/a.md")` in the loop. Before the loop, with REPO.md valid, assert that each of the three legs prints a URL with `self.ok`. Then the state leg fails when `link.py:190` reads host and repo unchecked for `state` (exit 0 with `https:///acme/widgets/...` instead of exit 3 on the `host ""` rows).
- [x] tests/acceptance/test_link.py:294 - Merge the four preview tests at `:294`, `:304`, `:313`, and `:320` (and optionally `:285`, keeping its `sha=` assertion) into one named-row table, `test_preview_picks_the_newest_qualifying_deployment`, with rows `(name, deployments, expected_url)` looped with `self.subTest(name)`, as in the `test_lock.py:210-246` table.
- [x] tests/acceptance/test_link.py:56 - After the two fixes above, re-run the breaks and write the mutation record as one row per `mutation-items.sh` item, with the item `file:line`, the break, and the failing `file:line`, plus one claim row per test-name claim. These have no failing break of their own today: `:56` (a stderr line printed on success), `:105` (preview skips `positive_int` at `link.py:289`), the missing-REPO.md claim at `:120` (record a break or delete it), `:214` (`state_path` rejects absolute paths), and `:331`/`:335` (drop the `!= "success"` test at `link.py:268`; an unguarded first status or deployment for `[]`).


## Rework 2 - 2026-12-14 (review)

Source: reports/ENG-222-review-8.md; passed tips: none; bounced tip: 0ca8f2675ed60bdf9d864aab37ef63a5ffa8092d

### Required fixes

- [x] tests/acceptance/test_link.py:218 - Add mutation-record rows for item `:218` and for the "relative" and "pushed tip" claims of `test_relative_and_absolute_paths_link_the_pushed_tip`. For "pushed tip", pass `branch` instead of `sha` to `blob_url` for state at `link.py:209`; the URL then has `/blob/code-factory-state/` and fails `:218`. For "relative", resolve a relative `raw` against `os.getcwd()` instead of `root` at `link.py:218`; that exits 3 and fails `:218` through `:55`. Each row gives the item `file:line`, the break, and the failing line.

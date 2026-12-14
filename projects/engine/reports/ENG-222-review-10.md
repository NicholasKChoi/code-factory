# ENG-222 review 10

Branch `eng-222-link-py-urls`, tip `0ca8f2675ed60bdf9d864aab37ef63a5ffa8092d`, base `origin/main` (2828c80). Scratch `worktrees/review-eng-222-link-py-urls`.

Mode: full review, as the launch asked. Rework 2 added no commit. The tip is still `0ca8f26`, the tip review 8 bounced, and the ticket lists no passed tip. The only change is the mutation record in `reports/ENG-222-implementer-9.md`. I re-read `scripts/link.py` and `tests/acceptance/test_link.py` in full, along with the `scripts/allow.sh` and `commands/upgrade.md` diffs. I also re-checked every record row against `mutation-items.sh`.

## Review 8 Required fixes

1. `tests/acceptance/test_link.py:218`: this fix landed. Implementer-9 adds an item row for `:218` (break: `blob_url(..., branch, ...)` at `link.py:209`, failing at `:218`). It also adds a claim row for "pushed tip" (the same break, failing at `:218`) and one for "relative" (break: `os.path.join(os.getcwd(), raw)` at `link.py:218`, failing at `:218` through `:55`). Each break is the one review 8 prescribed, and each one is a working version of the alternative the claim rejects. The "absolute" claim stays on implementer-7's M30 row, which fails at `:219`. No code or test changed, so nothing else was touched.

## Mutation record

- I ran `mutation-items.sh` over `origin/main..HEAD` and it printed `at 0ca8f2675ed60bdf9d864aab37ef63a5ffa8092d b74c3d5b2c4bcd08`. Implementer-9, the newest implementer report, quotes the same hash. No acceptance-test report of this ticket exists.
- I checked each row against the script's output. Every item and row it prints has a row in implementer-7 or implementer-9 whose failing `file:line` is the item's own assertion or a helper assertion it calls (`:55`, `:62`). This covers items `:42` through `:349`, including the rows at `:88`, `:103`, `:117`, `:159`, `:165`, `:171`, `:185`, `:188`, `:245`, `:263`, `:323`, and `:331`.
- I read every test name for its claims, and each claim has a claim row:
  - `_without_calling_gh`: M04b at `:99`.
  - `_not_head_or_the_branch_name`: M12 and M13 at `:143`.
  - `_or_exits_3`: M60 and M61.
  - `_whatever_the_list_order`: M38.
  - `_even_when_an_older_deployment_qualifies`: M47.
  - `relative`, `absolute`, and `pushed tip`: implementer-9 and M30.
- Choice claims carry a working rejected-alternative break: branch name or HEAD (M12, M13), list order (M38, M39), the working copy rather than the blob (M25), the first `#L` rather than the suffix (M29), and cwd rather than the state dir (implementer-9).

## Blocking findings

None.

## Acceptance criteria

1. pr prints the URL with no network call; `0`, negative, and non-integer exit 2: **pass**. Tests `:97-105`; code `link.py:276-293`.
2. code uses the full SHA of `origin/<baseBranch>`, not HEAD or the branch name: **pass**. Tests `:138-144`; code `link.py:146-154`.
3. (respec 1) code exits 3 for an absent path, a directory, a line past the end, `b < a`, and line 0. It accepts lines in range with the suffix. Each boundary has a case: **pass**. Tests `:154-189`; code `link.py:173-178`, where the count is `count(\n)` plus 1 for an unterminated last line.
4. A space and a literal `#` are encoded and resolve: **pass**. Tests `:197-203`.
5. After a failed fetch, code and state use the last fetched ref, or exit 3 when there is none: **pass**. Tests `:205-211` and `:267-273`; `link.py:149` ignores the fetch exit.
6. (respec 1) state gives the URL for relative and absolute paths, plus the line check: **pass**. Tests `:215-233`; the record gap from review 8 is now closed.
7. state exits 3 for pushState false, a file not at origin, an unpushed edit, `..`, and an absolute path outside: **pass**. Tests `:235-265`.
8. A missing, empty, or unknown-form `host` or `repo` makes code, state, and pr exit 3: **pass**. Tests `:109-128`; each leg is first shown to succeed.
9. preview picks the newest qualifying deployment, covering ordering, newest status, an empty URL, and any environment: **pass**. Tests `:290-325`.
10. preview exits 3 with empty stdout when gh fails or nothing qualifies: **pass**. Tests `:327-343`.
11. Exit 0 prints one stdout line and exit 3 prints none; the usage errors exit 2: **pass**. Tests `:53-64` and `:84-93`.
12. `allow.sh --print` lists the rule, and `upgrade.md` names `link.py` and what its denial costs: **pass**. Test `:347-349`; `scripts/allow.sh:85`; `commands/upgrade.md:75`. I checked the prose against the code: link.py builds a board item's URL, and a denied call leaves the item with no link.
13. (respec 1) The script is executable (`os.access` at `:82`, mode 775 in git), and its header states the stdout forms, the exits, and the caller action for each: **pass**. `link.py:12-21`.
14. No INVARIANTS.md regressions: **pass**.

## Invariants touched

- **Merging stays gated** (`scripts/**`): holds. link.py only reads. It calls `gh pr view`, `gh api` GETs, and git `fetch`, `rev-parse`, `cat-file`, and `diff`. It never creates, readies, or merges a PR.
- **Rules agree across agents**: holds. The one `upgrade.md` bullet matches the shape of its siblings at `commands/upgrade.md:72-74`. `test_allow_coverage.py` passes. `agents/research.md` and the guide's hand-built permalinks are out of scope by the ticket.
- **Plugin paths stay portable**: holds. The bullet names the script with no path.
- **State upgrades are never skipped**: not touched. No REPO.md field or state format changes.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Lint

`commands.lint` passed (exit 0). It ran bash -n, py_compile (including `scripts/link.py` and `tests/acceptance/test_link.py`), shellcheck with no output, `test_allow_coverage.py` (19 OK), and migration-check.

## Non-blocking notes

- `link.py:244`: if one `created_at` were timezone-naive and another aware, `sorted` would raise `TypeError`, which is a traceback and exit 1 rather than exit 3. GitHub always returns `Z` stamps, so production cannot reach this.
- `test_link.py:308-313` (carried from review 8): a last-in-list status implementation still passes every row. A third status (pending 01, success 05, failure 03) would fail both list positions.
- Carried from review 6, unchanged because the production code did not change:
  - A fetch that hangs until `GIT_TIMEOUT` ends at exit 3 instead of falling back to the last fetched ref.
  - preview accepts `http://` URLs, but the design's `links=` field takes only `https://`.
  - In `LINES`, `$` matches before a trailing newline. This is harmless, because `repo_path` rejects `\n`.

## Coverage

- Files reviewed: `scripts/link.py`, `tests/acceptance/test_link.py`, `scripts/allow.sh`, `commands/upgrade.md`. I read the full diff at the tip, and the implementer-7 and implementer-9 records against `mutation-items.sh`.
- Conventions: I compared against `scripts/driver-handoff.py`, which has the same header shape (Usage, per-exit meanings), a `link.py: ` stderr prefix in an exception-with-code style (`driver-handoff.py:225-241`), and stdlib-only code. The test shape matches `tests/acceptance/test_lock.py`, with `ScratchCase` and subTest tables.
- LESSONS: script contract (stated in the header), fail closed (no destructive step), and git-version behavior in tests (only push, clone, rev-parse, update-ref, and remote set-url).
- Review checklist: Every diff (no REPO.md field change, so no migration; rules agree) and Scripts (header against parsing and exits; git runs in the code repo from `code-repo.sh` or in `FACTORY_DIR`; nothing destructive).
- No UI inspection: no UI changed, and `commands.preview` is empty.
- I ran no acceptance tests and no mutations.

## Verdict

verdict: APPROVE
tip: 0ca8f2675ed60bdf9d864aab37ef63a5ffa8092d

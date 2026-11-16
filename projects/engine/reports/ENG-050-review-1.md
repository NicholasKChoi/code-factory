# ENG-050 review 1

Verdict: **REQUEST CHANGES**
Branch: eng-050-stale-worktree-admin-dirs-fetch-gc @ c10002aff0e551e0e042bfe817bdb8ae1541670e, base origin/main (full review, not delta).
Q57 (print every pass) unanswered; the implemented default matches the ticket's assumption and is stated consistently in the header, manage.md, and CHANGELOG.

## Blocking findings

1. `scripts/checkout.sh:57-59` - contract (text) - The Stdout sentence places the new line inside the `kept` reason list: "clean prints `removed <path>`, `kept <path> (<reason>)`, reason one of `live row`, ..., `remove failed`, or the stale-admin-dir `cleanup:` line". Read plainly, the `cleanup:` line is a seventh `kept` reason. The ticket says outright "The new line is not a `kept` reason", and a reader who parses `kept` reasons from this header gets it wrong. Line 59 is also 120 columns, against the header's ~100-column wrap. Direction: replace lines 57-59 with exactly:
   ```
   # `removed <path>` or `absent <path>`; clean prints `removed <path>` or `kept <path> (<reason>)`,
   # reason one of `live row`, `debug branch`, `no graph row`, `legacy worktree`, `no checkout tag`,
   # `remove failed`, and at most one `cleanup: <text>` line for stale admin dirs (not a kept
   # reason); convert prints `converted <path> <branch>`, `removed <path>`,
   ```
   Facts to keep: remove prints `removed`/`absent`; clean prints `removed <path>` and `kept <path> (<reason>)`; the six reasons, unchanged; clean also prints the stale-admin-dir `cleanup:` line; the sentence continues into convert's list. "At most one" holds because `report_stale_admin_dirs` makes a single `printf` (checkout.sh:781-783). ScratchDocsTest still finds `` `removed <path>` ``, `kept <path> (<reason>)`, and all six backticked reasons.

2. `tests/acceptance/test_fetch_wording.py:9` (`GIT_FETCH`) - test - The test is named `test_every_git_fetch_command_skips_auto_maintenance`, but it matches only inline code spans that begin with `git`. It misses a `git fetch` line inside a fenced code block, and those dirs already hold fenced git commands (`agents/babysitter.md:43-45`, `commands/init.md:193`, `commands/upgrade.md:52-53`). It also misses an inline span such as `` `cd x && git fetch origin` ``. Criterion 5 covers "every backticked `git` command ... that runs `fetch`". Mutation that passes today but should fail: add a line `git fetch origin` inside the fenced block at `agents/babysitter.md:43-45`. Before the fix the test still passes (it finds 3 commands, all compliant). After the fix it finds 4 and fails on the new one. Direction: also scan fenced blocks. Track whether each line sits between ``` fences, and on fenced lines match `^\s*(?:\$ )?(.*\bgit\b.*\bfetch\b.*)$`. For inline spans, match `` `([^`\n]*\bgit\b[^`\n]*\bfetch\b[^`\n]*)` `` (git anywhere in the span). Keep the `--no-auto-maintenance` assertion on every hit. Assert `startswith("git fetch")` only on the hit text from `git` onward, so a fenced `$ ` prompt or a `cd x && ` prefix does not trip it. Keep `assertGreaterEqual(len(found), 3)`.

## Spec gaps

None.

## Acceptance criteria

1. clean on a stale admin dir prints one `cleanup:` line (count + `git -C <code repo> worktree prune`), exits 0, and leaves `.git/worktrees` unchanged: **pass**. `report_stale_admin_dirs` (checkout.sh:766-783) only reads. `StaleAdminDirTest.test_line_prints_on_every_path_and_leaves_the_admin_dirs_alone` builds a stale dir with `worktree add` plus rmtree, asserts the exact line, checks exit 0 through `ok()`, and compares the admin dir contents before and after.
2. The line prints with no `<root>`, with an empty `<root>`, and after a judging pass: **pass**. The call sits before the `[[ -d $root ...]] || return 0` early return and before the walk (checkout.sh:791). The test covers each path in turn (`os.makedirs(self.root)` would raise if the root already existed). A check placed after the walk would print nothing on the first two calls and fail.
3. Stale definition (missing, empty, gone; locked and live not counted; mixed count): **pass**. The test covers no worktrees dir, live, locked, relative-live (all print no line), then counts gone, no-gitdir, empty-gitdir, and relative-dead cumulatively (1..4) with the live, locked, and relative-live dirs still present. The implementer's mutation checks (locked check dropped, relative resolution dropped) are consistent with the assertions. Existing `clean` lines and exit codes are unchanged (the only edit to existing test code is `ACTION_LINE`, below).
4. `discovery.sh due` fetches without auto maintenance, and origin/<base> moves: **pass**. discovery.sh:18 adds `--no-auto-maintenance`. The test shows that a plain fetch fires `pre-auto-gc`, then that `due` moves `origin/main` to the new tip without firing it. I reproduced the setup by hand at git 2.43: a plain fetch runs the hook, the stand-in objects survive gc (prune fails on them), a `--no-auto-maintenance` fetch does not run the hook, and a later plain fetch runs it again. So the test can fail at this git. See note 1.
5. Every backticked git fetch in agents/commands/pipelines/references carries the option, with a scanning test: **fail**. The three instruction texts are updated, and a grep finds no other fetch instruction (fenced or inline). The test does not cover fenced blocks or spans with a prefix (blocking finding 2).
6. manage.md and the checkout.sh header document the prune line: **fail**. manage.md:498-500 is accurate, and the exit-0 note (checkout.sh:71-72) is accurate. The Stdout sentence misplaces the line into the kept-reason list (blocking finding 1).
7. No behavior change in `read_rows`, `judge_checkout`, `clear_scratch_path`, and pre-existing tests keep their assertions: **pass**. Those functions are untouched in the diff. The two pinned tests are unchanged. `ACTION_LINE` gained one alternative (see note 3).
8. CHANGELOG Unreleased entry for both changes: **pass** (CHANGELOG.md:5-10).
9. No INVARIANTS.md regressions: **pass** (below).

## Invariants touched

- Rules agree across agents (agents/**, commands/**): **holds**. ticket.md:18, spec-gate.md:17, and manage.md:650 all use `git fetch --no-auto-maintenance ...`, the same form as discovery.sh. A grep of agents/commands/pipelines/references/docs for `worktree prune`, `checkout.sh clean`, and `remove failed` finds no other statement of clean's output that disagrees. manage.md's "No step ... runs `git worktree prune`" stays true.
- Merging stays gated (scripts/**, commands/manage.md): **holds**. No gh pr calls are added.
- Plugin paths stay portable: **holds**. No paths are added.
- State upgrades are never skipped: not touched (no template, migration, or state format change).
- LESSONS (scripts/**, fail closed before a destructive step): not applicable. The new check decides no removal.

## Bot reconciliation

REPO.md has no `reviewBot` block; skipped.

## UI inspection

Not run. `commands.preview` is empty and the diff has no UI.

## Lint

`commands.lint` via run.sh: rc=0 (bash -n, py_compile, shellcheck -S warning). No findings.

## Non-blocking notes

1. `tests/acceptance/test_discovery.py:108-118`: the precondition (auto gc over threshold) is proven for the first plain fetch, but the auto gc that fetch starts runs before the `due` call. The test relies on gc failing to remove the `objects/17` stand-ins. It does fail at git 2.43 (verified), but CI runs a newer git. Calling `due` first and then the plain fetch (asserting the hook fires) would prove the precondition held at the moment `due` ran, whatever gc does.
2. `scripts/checkout.sh:770-771`: `die 1 "cannot read the git dir of $code"` adds a die path in a check the ticket says never changes clean's exit code. It is unreachable in practice, since `load_origin` already ran `git -C "$code" remote get-url` successfully, and it mirrors checkout.sh:949. Fine as is.
3. `tests/acceptance/test_checkout.py:15-17`: `ACTION_LINE` is a validator that `co()` applies to every subcommand's output, so the new alternative would also accept a `cleanup:` line from `task`/`scratch`/`fetch`. The implementer listed it. Narrow and acceptable.
4. Placement: the ticket named `CleanTest`; the tests sit in a new `StaleAdminDirTest(ScratchBase)` next to it. Same base and fixture, so no impact.
5. Wrapping: checkout.sh:71-73 (the exit-0 note now breaks after "convert"), agents/ticket.md:18 and agents/spec-gate.md:17 (124 columns), and manage.md:500 now run past the surrounding ~100-column wrap. Cosmetic; rewrap when touching them.
6. `report_stale_admin_dirs` skips an entry under `worktrees/` that is a file rather than a dir. `git worktree prune` would remove that entry, but the ticket does not define this case and it is not a realistic leftover.

## Coverage

Reviewed: CHANGELOG.md, agents/spec-gate.md, agents/ticket.md, commands/manage.md (clean paragraph and Merges), scripts/checkout.sh (header, `report_stale_admin_dirs`, `cmd_clean`, `load_context`/`git_p`/`die`), scripts/discovery.sh, tests/acceptance/test_checkout.py (new class, `ACTION_LINE`, ScratchDocsTest), tests/acceptance/test_discovery.py (new test), tests/acceptance/test_fetch_wording.py. I compared the git prune semantics against the ticket's definition and reproduced the discovery hook setup by hand in a temp repo. Not run (per role): `commands.acceptance`. REPO.md review checklist: Every diff, Engine prompts, and Scripts sections applied. No REPO.md field change. The single `printf` is the only stdout write and it runs in the code repo context read-only. No destructive step was added.

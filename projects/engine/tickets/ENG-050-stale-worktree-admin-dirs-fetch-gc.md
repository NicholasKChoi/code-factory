# ENG-050: Stop stale `.git/worktrees` dirs from failing every code-repo fetch

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents (the fetch instruction is stated in agents and commands)
- **Unverified assumptions**: the installed git is 2.29 or newer, so `git fetch` accepts `--no-auto-maintenance` (an older git rejects the option, and `discovery.sh` would then silently skip its fetch); a `.git/worktrees/<name>/gitdir` file written with `worktree.useRelativePaths` (git 2.48+) holds a path relative to the admin dir, while tests at git 2.43 can only produce absolute paths; `git worktree prune` removes exactly the admin dirs the check counts (no `gitdir` file, an empty one, or one whose target is gone) and skips a dir holding a `locked` file (seen at git 2.43; `clean` never runs prune, so no test exercises it)
- **LOC estimate**: 40 (a stale-admin-dir check in checkout.sh `cmd_clean` and its header text; one option on the `discovery.sh` fetch; three agent/command fetch lines; business logic only)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #66; discovery/standalone-2026-11-15-4.md item 2

## Context

After task checkouts moved from worktrees to clones, the code repo keeps one `.git/worktrees/<name>` admin dir per old worktree. In a sandbox where that directory is read-only, the automatic maintenance that every `git fetch` starts (`git maintenance run --auto`, which runs `git gc --auto` and its worktree prune) fails on them, so each fetch reports an error until the owner runs `git worktree prune` from a normal shell. Nothing in the factory detects the leftovers or tells the owner, and every fetch the factory runs in the code repo (`git fetch origin` in `agents/ticket.md` and `agents/spec-gate.md`, `git fetch -q origin <baseBranch>` in `commands/manage.md` Merges, `scripts/discovery.sh` `due`) starts that maintenance. The existing tests cover neither: no case builds a stale admin dir, and no fetch test checks whether auto maintenance runs.

## Scope

- `scripts/checkout.sh` `cmd_clean` (not `read_rows`, `judge_checkout`, or `clear_scratch_path`): add a check of the code repo's admin dirs (`<common dir of $code>/worktrees/*`). It runs on every path of `clean` that does not die, including both early returns: no `<root>` (absent or a symlink) and a `<root>` where `walk_checkouts` finds no checkout.
  - An admin dir counts as stale when its `gitdir` file is missing or empty, or the path it holds no longer exists. A relative path in `gitdir` resolves against the admin dir. A dir holding a `locked` file is never counted, since `git worktree prune` skips it. An admin dir whose `gitdir` target exists is not stale.
  - When the count is above zero, `clean` prints one new `cleanup:` line to stdout, the same prefix and stream `convert` uses for its owner-action lines (`clean` has no such line today). The line names the count and the exact command to run from a normal shell, `git -C <code repo> worktree prune`. The line prints on every `clean` pass while stale dirs remain; there is no marker file or once-per-state-dir suppression (owner answer).
  - `clean` never prunes or writes the code repo, and the check never changes `clean`'s exit code.
  - Update the script header: the `clean` paragraph, the Stdout sentence (which today lists only `removed <path>` and `kept <path> (<reason>)` for `clean`), and the exit-0 note, so they describe the new line.
- Fetch option: every fetch the factory runs in the code repo passes `--no-auto-maintenance`, the fetch option that skips `git maintenance run --auto`. This one form is used in scripts and in instruction text alike; it keeps the command starting `git fetch`. The call sites:
  - `scripts/discovery.sh` `due`.
  - The `git fetch origin` instruction in `agents/ticket.md` and `agents/spec-gate.md`.
  - The Merges step fetch in `commands/manage.md`.
  - Any other `git fetch` instruction in `agents/`, `commands/`, `pipelines/`, or `references/` (a grep at the base found only the three texts above). Instructions that call `checkout.sh fetch` are not git fetches. Prose such as "local fetch" or "web search and fetch" is not a fetch instruction either.
  - Fetches inside factory-made clones stay as they are: `checkout.sh` `fetch_origin` and `fetch_branch`, and `scripts/migrate-state.sh`.
- Docs made untrue:
  - `commands/manage.md`: the paragraph on running `clean` at the start of `run`, `drive`, and `babysit` lists the lines `clean` prints and how each is logged. It must also cover the new prune line, which goes in the same `cleanup:` log line. Its sentence "No step ... runs `git worktree prune`" stays true.
  - `CHANGELOG.md` `## Unreleased` gets an entry.
- Existing tests keep their assertions. Two of them already pin that `clean` leaves the code repo alone, and both stay valid: `test_scratch_and_clean_leave_code_repo_refs_config_and_worktrees_alone` (no `.git/worktrees`) and `test_scratch_and_clean_leave_a_legacy_worktrees_admin_dir_alone` (a live legacy worktree, whose `gitdir` target exists). `ScratchDocsTest`'s header check keeps its closed reason list. The new line is not a `kept` reason.
- New tests:
  - `tests/acceptance/test_checkout.py` (`CleanTest`, on `ScratchBase`) for the stale check.
  - `tests/acceptance/test_discovery.py` for the fetch.
  - A test in `tests/acceptance/` for the instruction wording.
  - All of them use the scratch code repo in `tests/acceptance/fixture.py`.

**Out of scope:** pruning from a script or migration (the sandbox makes the code repo read-only and `clean` must not write it); a new migration (no state format changes); changing `convert` or the `.git`-file legacy-worktree handling; checkout.sh's own fetches; a Needs-you board item for the prune line.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `checkout.sh clean` on a code repo with a stale admin dir prints one `cleanup:` line on stdout naming the count and the exact `git -C <code repo> worktree prune` command, exits 0, and leaves the code repo's `.git/worktrees` unchanged. Running `clean` again with the stale dir still present prints the line again, and `clean` writes no marker file. A test creates the stale dir (a worktree whose checkout is then deleted). It fails if the line is missing or the admin dir is removed. (respec 1)
- [ ] The line prints on every path of `clean` that does not die: with no `<root>` dir, with an empty `<root>`, and after a normal pass that judges checkouts. A test row covers each, and a test fails if the check runs only after the walk. (respec 1)
- [ ] Stale means the `gitdir` file is missing, empty, or points at a path that is gone. A dir with a `locked` file is not counted, and neither is a live admin dir whose `gitdir` target exists. Cases a test must cover:
  - no `.git/worktrees`, and only live admin dirs: no line;
  - a missing `gitdir` and an empty `gitdir`: each counted;
  - a locked stale dir: not counted;
  - stale dirs mixed with a live one: the count excludes the live one.
  
  Existing `clean` output lines and exit codes are unchanged. (respec 1)
- [ ] `scripts/discovery.sh due` fetches in the code repo without starting git's auto maintenance. `origin/<base>` still moves to the new remote tip. A test observes whether auto maintenance or auto gc ran during the call: at git 2.43, a fetch over the auto-gc threshold runs the repo's `pre-auto-gc` hook. The test first shows that the same fetch without the option does start it, then fails if `due` starts it. (respec 1)
- [ ] Every backticked `git` command in `agents/`, `commands/`, `pipelines/`, and `references/` that runs `fetch` carries `--no-auto-maintenance`. A test in `tests/acceptance/` scans those directories and fails on any such command without it. Excluded from the scan: `checkout.sh fetch` calls and prose that is not a git command. (respec 1)
- [ ] `commands/manage.md`'s description of what `clean` prints covers the prune line, and the `checkout.sh` header documents it for `clean` (Stdout sentence and exit-0 note). (respec 1)
- [ ] No behavior of `scripts/checkout.sh` `read_rows`, `judge_checkout`, or `clear_scratch_path` changes. Pre-existing tests keep their assertions, including the two that pin `clean` leaving the code repo's `.git/worktrees` alone. (respec 1)
- [ ] `CHANGELOG.md` `## Unreleased` has an entry for both changes.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-15

- Underspecified:
  - The ticket claimed `clean` already prints `cleanup:` lines. It did not say the check runs on `clean`'s early returns, and it left the missing, empty, and locked `gitdir` cases undefined.
  - It gave an invalid fetch syntax (`git fetch -c ...`).
  - Its discovery criterion could not fail (`2>/dev/null || true`, and the ref moves even when gc fails).
  - It used a search over code for `discovery.sh`.
- What changed:
  - The `cleanup:` line is new, on stdout, and printed on every non-dying path.
  - Stale is defined, with test rows for each case.
  - The fetch form is `git fetch --no-auto-maintenance` everywhere. This departs from the gate's suggested `git -c gc.auto=0 -c maintenance.auto=false fetch`. Both stop the hook at git 2.43, but this one keeps the `git fetch` prefix that permission rules match.
  - The discovery test observes the auto-gc hook.
  - The wording criterion is a doc scan.
  - `manage.md`'s `clean` output paragraph joins Scope.
- Existing branch work: none (the ticket was never implemented).

## Rework 1 - 2026-11-15 (review)

Review of tip c10002aff0e551e0e042bfe817bdb8ae1541670e (report `reports/ENG-050-review-1.md`) returned REQUEST CHANGES. Every other gate passed nothing yet (suite and tech-lead not run); acceptance criteria 1-4 and 7-9 passed review, 5 and 6 failed on the findings below. Scope and Acceptance above are unchanged: they already state the end state these fixes meet.

### Findings

- `scripts/checkout.sh:57-59` (text): the Stdout sentence lists the stale-admin-dir `cleanup:` line inside the `kept` reason list. It is not a `kept` reason. Line 59 is also 120 columns.
- `tests/acceptance/test_fetch_wording.py:9` (`GIT_FETCH`): the regex matches only inline code spans that start with `git`. It misses a `git fetch` inside a fenced code block (`agents/babysitter.md:43-45`, `commands/init.md:193`, `commands/upgrade.md:52-53` already hold fenced git commands) and spans like `cd x && git fetch`.

### Required fixes

- [x] Reword the Stdout sentence in the `checkout.sh` header so `cleanup:` is a separate line kind, not a `kept` reason; use the replacement text in `reports/ENG-050-review-1.md` finding 1 as written, and keep lines within the header's usual width. ScratchDocsTest must still pass.
- [x] Make the fetch-wording test find every `git ... fetch` command in `agents/`, `commands/`, `pipelines/`, `references/`: inline code spans containing `git` before `fetch` (including after `&&`), and lines inside fenced code blocks. Exclude `checkout.sh fetch` and prose. Use the regex direction in `reports/ENG-050-review-1.md` finding 2. Prove it can fail: a fenced `git fetch origin` without the option must fail it.
- [x] Non-blocking, do it: in the discovery test call `due` first, then the plain fetch, so a newer CI git does not hide the check.

## Rework 2 - 2026-11-16 (babysit)

CI on #97 at head 0210a1c failed one acceptance test, `test_discovery.DiscoveryTest.test_due_fetches_without_starting_auto_gc` (tests/acceptance/test_discovery.py:117), with "a plain fetch must start auto gc for this test to mean anything"; the other 310 passed. Review passed at c10002a, acceptance-test and suite passed earlier; this rework changes only that test, so those gates run in delta mode. Scope and Acceptance are unchanged.

### Findings

- `tests/acceptance/test_discovery.py:117`: the control assertion that a plain `git fetch` fires the `pre-auto-gc` hook does not hold on the GitHub Actions runner's git, though it holds at git 2.43. The stand-in loose-object setup (two empty files in `objects/17`, `gc.auto=1`) is not a reliable trigger across git versions, so the test fails for a reason unrelated to the diff.

### Required fixes

- [x] Make the control deterministic across git versions: make the plain fetch fire auto gc on any recent git (for example, create enough real loose objects with `git hash-object -w`, or set `gc.auto` and the objects so the loose-object estimate is above the limit and verify by running `git gc --auto` once), or drop the plain-fetch control and keep the assertion that `due` starts no auto gc, with the hook still wired so a removed `--no-auto-maintenance` fails the test. Keep the mutation check: removing `--no-auto-maintenance` from `scripts/discovery.sh` must fail the test.
- [x] Run the whole acceptance suite once (`python3 -m unittest discover -s tests/acceptance`) before handing off, and report the git version used.

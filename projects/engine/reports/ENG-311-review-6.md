# ENG-311 review 6

Branch `eng-311-code-repo-fails`, tip `ef3a33571f921b404153c06d90c40dfa3f59efdb`, base `origin/main` (7394354). Full review (first review of this ticket). Scratch `review-eng-311-code-repo-fails`.

## Blocking findings

1. `bot/tests/test_discord.py:743` - test / contract - `RequestLoopTest.setUp` builds its projects under `tempfile.mkdtemp()` (`board()`, :805), outside any git repo, and three of its tests run the real `scripts/lock.sh acquire` on such a project through `self.lock` (:1047 `test_a_request_waits_while_an_interactive_manager_holds_or_waits_for_the_lock`, :1099 `test_the_drive_resumes_once_the_interactive_holder_releases`, :1236 `test_a_waiting_leftover_survives_until_the_hold_ends`). `self.lock` asserts exit 0 (:1014). With this fix, `lock.sh acquire` (:187) runs `code-repo.sh` on the project, which now exits 128. Reproduced: `lock.sh acquire /tmp/review-ENG-311/p/state/projects/x retro` with the branch's scripts on a dir outside any repo printed `fatal: not a git repository` and exited 128 (at the base it prints `.` and the acquire succeeds). These tests skip locally (no discord.py) but CI's unit job installs `bot/requirements.txt` and runs `bot/tests` (`.github/workflows/ci.yml:29-32`), so the PR's CI goes red. They are exactly the Scope item 5 kind (a caller run outside a git repo only because the fixture builds the project there), so acceptance criterion 6 fails; the implementer skipped `commands.unit` as "no bot code touched". - Direction: in `RequestLoopTest.setUp`, after `self.dir = tempfile.mkdtemp()`, create `os.path.join(self.dir, "state")` and `git init -q` it (`subprocess.run(["git", "init", "-q", <that dir>], check=True, capture_output=True)`), setup only, no assertion changed. Grep `bot/tests/` again for any other real `lock.sh acquire`, `locate.sh`, `discovery.sh`, or `drive-loop.sh` run on a non-repo path. Run the three tests with discord.py installed (`python3 -m pip install -r bot/requirements.txt` in a venv or user site if the sandbox allows, else say so in the report), and list the edit under pre-existing tests edited.

2. `tests/acceptance/test_code_repo.py:56`, `:61`, `:67` - test - the Mutation checks record in `reports/ENG-311-implementer-5.md` has no claim rows for these three tests' names, though each name makes claims: `:56` "the header exit line names the code of the failing run"; `:61` "config wins over the common dir parent"; `:67` "a main checkout" and "a linked worktree" each "print the main checkout" (two claims). The item rows show breaks that would match (`Exit 2` header fails :59; config lookup removed fails :65; `repo=$PWD` and `--show-toplevel` fail :75), but the record must hold one claim row per name claim, and a missing claim row is blocking like a missing item row. - Direction: in the next implementer report's Mutation checks, add claim rows `claim tests/acceptance/test_code_repo.py:56 header exit line names the failing run's code` -> `:59`, `claim tests/acceptance/test_code_repo.py:61 config wins over the common-dir parent` -> `:65`, `claim tests/acceptance/test_code_repo.py:67 main checkout prints the main checkout` -> `:75` (a break that fails the `self.s.code` row), and `claim tests/acceptance/test_code_repo.py:67 linked worktree prints the main checkout` -> `:75` (`--show-toplevel`, failing the `linked` row), each run against the current code (re-run the breaks if test lines move after fix 1; fix 1 does not touch this file).

## Acceptance criteria

1. Outside-repo and nonexistent path: empty stdout, `fatal:` on stderr, non-zero; fails at base - **pass**. `test_code_repo.py:48` with both paths as subTests; base record shows `'.\n' != ''` at :52; my probe of `code-repo.sh` outside a repo gave rc 128 and git's fatal text.
2. Config differing from common-dir parent wins - **pass**. `:61`, `elsewhere` is under the scratch root, not the code repo's parent's child path; the break "config lookup removed" fails :65.
3. Main checkout and linked worktree print the main checkout - **pass**. `:67` (main, linked worktree, subdirectory); `--show-toplevel` break fails the linked row.
4. Header `Exit <n>:` line above `set -euo pipefail` equals the failing run's code - **pass**. `scripts/code-repo.sh:7` `# Exit 128: ...`; `:56` parses it from the text before `set -euo` and compares with the run's code.
5. Callers fail with the real `code-repo.sh` - **pass**. `:79` locate, `:84` allow, `:89` link (`Exit`) and reconcile (`ReadFailed code-repo.sh: `); base failures recorded, reconcile's prefix pinned so the base `git fetch` failure does not pass it.
6. Every pre-existing test keeps its assertions; fixtures outside a git repo pass with only setup changed; edits listed - **fail**. The three acceptance fixtures edited (`test_drive_end.py:442`, `test_drive_end_sweep.py:212-213`, `test_take_request.py:102-103`) are setup only, but the three `bot/tests/test_discord.py` `RequestLoopTest` tests (finding 1) now fail in CI.
7. `bash -n` and `shellcheck -S warning` on `scripts/code-repo.sh` - **pass**. Full `commands.lint` run in the scratch (shellcheck present): rc 0.
8. No INVARIANTS.md regressions - **pass** (below).

## Invariants touched

- Merging stays gated (`scripts/**`): holds. No `gh pr` call added; the diff changes only the code-repo lookup.
- State upgrades are never skipped: not touched (no REPO.md field, state format, or layout change; `scripts/code-repo.sh` is not a `*state*` path).
- Others (agents/commands/pipelines/references, bot/): not touched by the diff.

Ticket Type Bug: regression record present, the base failure is on the assertion naming the bug (`'.\n' != ''` at :52), and the fix lands at the cause the Context names (the nested substitution at the former `scripts/code-repo.sh:12`).

`mutation-items.sh check <task checkout> origin/main reports/ENG-311-implementer-5.md`: exit 0, no lines printed (every item has an item row with a failing line; hash current). Item rows read: each failing `file:line` is the item's own assertion. Pre-existing test edits are setup only, covered by Scope item 5's rule.

## Bot reconciliation

No `reviewBot` block in REPO.md; section skipped.

## Non-blocking notes

- `scripts/code-repo.sh:7`: the new header line is 149 characters; the rest of the header (`:2-6`) and sibling headers such as `scripts/upgrade-plan.sh:15` wrap at about 100. Consider wrapping it as a two-line `# Exit 128: ...` / `#   ...` comment (the test reads only the `^# Exit (\d+):` line, so a continuation line without `Exit` keeps it passing).
- `migrations/001-state-clone.sh:12` `cd "$(bash "$scripts/code-repo.sh" "$dir")"` is another caller the ticket's list omits. Its behavior on failure is unchanged in effect (base: `cd .`; now `cd ""`, a no-op in bash, after git's fatal on stderr), and its dir is a repo by then, so no action here; worth noting for the port tickets.
- `scripts/allow.sh` keeps its same-shape `root=$(dirname "$(git ...)")` line, as the ticket decides (Scope item 2); `locate.sh` fails first, confirmed by `:84`.
- The implementer did not run the full `commands.lint` string or `commands.unit`; I ran lint (clean). `commands.unit` is what would have caught finding 1 in an environment with discord.py.

## Coverage

Reviewed: `scripts/code-repo.sh`, `tests/acceptance/test_code_repo.py`, the setup edits in `tests/acceptance/test_drive_end.py`, `test_drive_end_sweep.py`, `test_take_request.py`; callers `scripts/lock.sh`, `locate.sh`, `link.py`, `reconcile.py`, `pull-main.sh`, `upgrade-plan.sh`, `discovery.sh`, `checkout.sh`, `drive-loop.sh`, `run-pass.py`, `hooks/register.ts`, `migrations/001-state-clone.sh`, `migrations/005-task-clones.sh`; `bot/tests/test_discord.py` lock usage; `tests/acceptance/fixture.py`. Lint run in full. No UI in the diff (`commands.preview` empty), so no UI inspection. LSP not used. Could not run `bot/tests` (discord.py absent locally); finding 1 rests on the `lock.sh acquire` probe and reading `self.lock`'s assertion. REPO.md Review checklist: Every diff and Scripts sections applied (no REPO.md field change, no destructive step, git commands run in the path given); Engine prompts, Bot, Hook sections not touched.

## Required fixes

- [ ] bot/tests/test_discord.py:743 - In `RequestLoopTest.setUp`, after `self.dir = tempfile.mkdtemp()`, create `<self.dir>/state` and `git init -q` it (setup only, no assertion changed) so the real `lock.sh acquire` in `test_a_request_waits_while_an_interactive_manager_holds_or_waits_for_the_lock`, `test_the_drive_resumes_once_the_interactive_holder_releases`, and `test_a_waiting_leftover_survives_until_the_hold_ends` finds a code repo; grep `bot/tests/` for any other real caller run on a non-repo path; run those tests with discord.py installed (or state why not), and list the edit under pre-existing tests edited.
- [ ] tests/acceptance/test_code_repo.py:56 - Add claim rows to the next implementer report's Mutation checks: `claim tests/acceptance/test_code_repo.py:56 header exit line names the failing run's code` -> :59; `claim tests/acceptance/test_code_repo.py:61 config wins over the common-dir parent` -> :65; `claim tests/acceptance/test_code_repo.py:67 main checkout prints the main checkout` -> :75; `claim tests/acceptance/test_code_repo.py:67 linked worktree prints the main checkout` -> :75, each with the break that fails it.

## Verdict
verdict: REQUEST_CHANGES
tip: ef3a33571f921b404153c06d90c40dfa3f59efdb
text-only: no

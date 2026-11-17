# ENG-079 review 9

Branch eng-079-bot-restart-on-change, tip ef8fb405bea756dfc7125b0e5aab415f673929a9, base origin/main (full review, not delta).

**Verdict: REQUEST CHANGES**

The production change in `scripts/question-bot.sh` is correct, matches the ticket's Scope word for word, and the docs and CHANGELOG are accurate. There is one blocking convention finding, and it is in the new test file.

## Blocking findings

1. `tests/acceptance/test_question_bot_stale.py:1-64` - convention - Every other acceptance test builds on `tests/acceptance/fixture.py`. This is the only `tests/acceptance/test_*.py` that does not import it. It rewrites the fixture's helpers itself: `sh` (line 11) stands in for `Scratch.run`/`Scratch.git`, `commit` (line 52) for `Scratch.commit` (fixture.py:74), and it passes git identity with `-c user.name=t -c user.email=t@t` (line 26) where the fixture writes an isolated gitconfig (fixture.py:33-46). The exemplar `tests/acceptance/test_lock.py` uses `ScratchCase`.
   - Why it matters: every git call here (`init`, `add`, `commit`) runs under the developer's or runner's global and system git config, plus the ambient `TMPDIR` and `CODE_FACTORY_*` variables. A global `commit.gpgsign`, `core.hooksPath`, or `init.templateDir` setting breaks or changes the commits. The fixture sets `GIT_CONFIG_GLOBAL`, `GIT_CONFIG_NOSYSTEM`, and `TMPDIR`, and drops `REMOVED_VARS`, to prevent exactly this.
   - Direction:
     - Make `StaleBotCase` a `ScratchCase` with `with_state = False`.
     - Use `self.s.code` (already a git checkout) as the plugin root. Copy `scripts/question-bot.sh`, `bot/requirements.txt`, and `bot/run.py` into it and commit with `self.s.git("add", ...)` / `self.s.git("commit", ...)` and `self.s.commit(self.s.code, rel, text, msg)`.
     - Use `os.path.join(self.s.root, "plugin")` as the root with no git ancestor. `s.root` is a bare mkdtemp, and `s.code` is its sibling, not its parent. Keep the `rev-parse --git-dir` control assertion.
     - Build the env from `self.s.env` plus the `XDG_DATA_HOME`, `XDG_CONFIG_HOME`, `CODE_FACTORY_DISCORD_ENV`, and `CODE_FACTORY_BOT_LOGIN_WAIT` overrides, and drop `INVOCATION_ID`.
     - Put the fake venv and env file under `self.s.root`.
     - Register the `stop` cleanup after `ScratchCase.setUp`, so it runs before `s.cleanup`.
     - The script still runs from the temp copy, so a small `subprocess.run(["bash", script, ...], env=..., timeout=TIMEOUT)` wrapper stays. Import `TIMEOUT` from fixture.
     - Keep all four cases and their assertions unchanged.

## Spec gaps

None.

## Acceptance criteria

1. bot/ change restarts (fails at base, passes with fix): **pass**. `test_restarts_after_bot_change` asserts "started" on the first start and "started" again after `bot/run.py` is committed.
   - Base failure: the debugger's run at base (reports/ENG-079-debugger-1.md, "running (pid 36745), 1 board(s)") and the implementer's mutation that drops the tree from `sig`, which is identical to the base logic. Both fail on the "started" assertion that names the bug.
   - `start` prints "running (pid ...)" on the keep path (question-bot.sh:116) and "started (pid ...)" on the wrapper path (:146), so the two substrings cannot match each other's output.
2. No change keeps running: **pass**. `test_unchanged_head_keeps_running` asserts started, then running. It fails if `sig` varies between calls or the running check breaks.
3. Change outside bot/ keeps running: **pass**. `test_change_outside_bot_keeps_running`; the implementer's `HEAD:bot` -> `HEAD:` mutation made it fail.
4. No git ancestor: exit 0 and "started": **pass**. `test_no_git_ancestor_still_starts` first asserts that `git rev-parse --git-dir` fails there (control), then checks the exit code in `start()` and the "started" output. The implementer's mutation that removes `--verify ... || true` gave 128.
5. Docs no longer say only a board-set change restarts the bot: **pass**. Both now name a committed `bot/` change: docs/guide.md:310-311 and commands/manage.md:432-433.
6. `commands.lint` passes: **pass**. I ran it in the scratch: exit 0, shellcheck present and clean (no "not found" note).
7. No INVARIANTS.md regressions: **pass** (see below).

## Invariants touched

- **No owner answer is lost** (bot/**; the diff does not touch bot/ but changes when restarts happen): **holds**. A restart uses the existing `stop`/wrapper or `systemctl restart` path, unchanged. It now also happens after a committed `bot/` change. The `sig` that `run_foreground` writes under systemd is computed by the same `boards_list`, so the systemd and wrapper paths agree.
- **Merging stays gated** (scripts/**): **holds**. There are no gh calls.
- **Rules agree across agents** (commands/manage.md): **holds**. I grepped agents/, commands/, pipelines/, references/, and docs/ for other statements of the restart rule ("board set", "already serves", "restart the bot"). Only the two edited docs state it.
- **Plugin paths stay portable**: **holds**. The manage.md edit adds no path.

## Contract, scope, checklist

- The hash command is exactly the ticket's form: `git -C "$root" rev-parse -q --verify HEAD:bot 2>/dev/null || true` (question-bot.sh:86). `local botTree` is declared separately from the assignment, so `set -e` still sees the exit status.
- `question-bot.sh` does no pull or fetch. Uncommitted edits are not detected, which is out of scope.
- Doc claims check:
  - guide.md "restarts the service when the board set or the committed `bot/` code changes": true via `sig` and the systemd branch at :121.
  - manage.md "leaves it running when it already serves this board with the current `bot/` code (a changed board set or a committed `bot/` change restarts it)": true.
  - Script comment at :82-84: true; `--verify -q` keeps stdout empty on a missing path.
  - CHANGELOG entry: matches the whole branch diff, and "Outside a git checkout the restart rule is unchanged" is true.
- REPO.md checklist, Every diff: no REPO.md field or state format change, so no migration is needed. CHANGELOG has an entry. Rules are consistent (above).
- REPO.md checklist, Scripts:
  - The usage header is unchanged and still accurate.
  - The git command runs in `$root`, the plugin checkout, via `-C`. If it fails, `botTree` is empty and `start` does not abort.
  - No destructive step depends on the new output beyond the existing restart decision.
  - Under systemd, `git` resolves through the unit's PATH, which is the installing shell's.
- spec-checklist: no Key surfaces change, nothing out of scope, no invented constants, names fine (`botTree`).
- Bug-type record: present (see criterion 1). The fix lands at the cause the ticket names (`boards_list`'s `sig`).
- No pre-existing test was edited.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff changes no UI.

## Non-blocking notes

- `scripts/question-bot.sh:86`: `HEAD:bot` resolves from the top of the enclosing repo, not from `$root`. If the plugin sits in a subdirectory of a repo (a marketplace layout), the lookup finds nothing (or another `bot/`), and the rule falls back to the path. That is no regression, and the ticket prescribes this form. `HEAD:./bot` (resolved relative to `-C "$root"`) would cover that layout; leave it unless the owner wants it.
- `tests/acceptance/test_question_bot_stale.py:67-79`: `test_restarts_after_bot_change` and `test_change_outside_bot_keeps_running` differ only in the committed path and the expected word. They could share a helper (`assert_second_start(rel, expected)`), and `test_unchanged_head_keeps_running` could be a third row with no commit. These are two input/expected twins, below the three-block bar.
- `commands/manage.md:433` and `docs/guide.md:311`: the edited lines run to about 190 and 125 characters, while the surrounding prose wraps near 100. Rewrapping is cosmetic.
- `init_repo` (test :58-59) ignores the return codes of `git init` and `git add`. A failure still surfaces at the commit assertion. With the fixture's `self.s.git(..., check=True)` this goes away.

## Coverage

- Reviewed: scripts/question-bot.sh (whole file), tests/acceptance/test_question_bot_stale.py, docs/guide.md, commands/manage.md, CHANGELOG.md.
- Compared against: tests/acceptance/fixture.py, tests/acceptance/test_lock.py (exemplar), and the subTest usage in test_discovery.py and test_drive_loop.py.
- Not run (by rule): the acceptance tests.
- Not verified: the systemd restart branch, which the ticket lists as an assumption.
- REPO.md has no review-checklist section for tests/acceptance/**.

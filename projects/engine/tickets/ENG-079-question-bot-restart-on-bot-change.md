# ENG-079: Restart the question bot when its bot/ code changed

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: No owner answer is lost (bot/** restarts must not drop an answer; this change makes restarts happen after a `bot/` change, so the existing restart path is used more often); Merging stays gated (scripts/** adjacent, no PR step is touched)
- **Unverified assumptions**: `git -C "$root" rev-parse -q --verify HEAD:bot` prints the tree hash of `bot/` for a checkout, and prints nothing on stdout with exit 1 when `HEAD` has no `bot` path or the directory is not a git checkout (checked by hand: without `--verify`, `-q` does not suppress output, and a missing path prints the literal `HEAD:bot` and exits 128); the systemd restart branch of `start` is not exercised by the regression test (it uses the wrapper path), so that `systemctl --user restart` picks up the new files is assumed
- **LOC estimate**: 5 (`boards_list` in scripts/question-bot.sh, plus comment; business logic only)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #125; $PROJECT_DIR/reports/ENG-079-rca.md (Status confirmed); failing test in reports/ENG-079-debugger-1.md

## Context

`start` in `scripts/question-bot.sh` returns "running" when the bot is up and its signature file equals `sig`. `boards_list` computes `sig` from `$root` (the plugin path) and the registered boards only. The plugin runs from the repo's main checkout, so `$root` is the same before and after a pull: a pull that changes `bot/` never restarts the bot, and it keeps running the Python it loaded. The signature assumed a versioned install path ("the plugin version (its path)"), and no test covered `start` after the code under `$root` changed.

### Cause (from the RCA)

`scripts/question-bot.sh:boards_list` builds `sig` without any code version; `start` treats a matching `sig` as "already running the right bot", and that check comes before the systemd branch, so it covers both the background wrapper and the installed service. Neither `start` nor `install_service` pulls.

### Evidence

- Code read at origin/main: `boards_list` sets `sig` from `$root` and `${list[@]}`; `start` compares it to the sigfile and returns "running (pid ...)".
- The failing test (below, Scope): start, commit a change to `bot/run.py`, start again prints `running (pid ...), 1 board(s)` instead of restarting.
- `bot/run.py` has no self-reload; only its child scripts (`scripts/drive-loop.sh`, `discovery.sh`) are re-read from disk per call.

### Ruled out

- ENG-078's `scripts/pull-main.sh` fixing it: it fast-forwards HEAD but neither it nor the reconcile text restarts the bot.
- A self-reload in `bot/run.py`.

## Scope

- `scripts/question-bot.sh`, `boards_list`: add the tree hash of `bot/` at the plugin checkout's `HEAD` to the input of `sig`, read with `git -C "$root" rev-parse -q --verify HEAD:bot 2>/dev/null || true` (`--verify` is required: without it a missing path prints the literal `HEAD:bot`). The script runs under `set -euo pipefail`. When `bot` is missing at `HEAD` or `$root` is not a git checkout, the contribution is empty, so a versioned install keeps the path-based rule, and the failure does not abort `start`. (respec 1) Update the comment above `sig`, which says the restart is keyed on the board set and the plugin's path.
- Do not make `question-bot.sh` pull or fetch. Pulling the main checkout stays `scripts/pull-main.sh`'s job (owner-only checkout, safety skips).
- Add `tests/acceptance/test_question_bot_stale.py`, the unittest in `reports/ENG-079-debugger-1.md` (section "Failing test"), on the style of the neighboring acceptance tests: a temp git checkout holding `scripts/question-bot.sh` and `bot/run.py`, a fake venv python that logs "logged in as", `start` prints "started", a commit that changes `bot/run.py`, `start` again must print "started" (not "running"). The implementer may adapt it to the repo's helpers (`tests/acceptance/fixture.py`) but keeps the discriminating case and the teardown that stops the bot. The same file also holds the cases for the other `start` criteria: a second `start` with no change keeps the bot running; a commit that changes only a file outside `bot/` keeps it running; and a plugin root with no git ancestor (a temp dir no enclosing repo can contain, so `git -C` cannot find a parent repo and the fallback really runs) still starts. (respec 1)
- Docs the change makes untrue, to fix: `docs/guide.md` (Answering questions from Discord) says `question-bot.sh start` restarts the service "when the board set changes"; `commands/manage.md` Bot bullet says `start` "leaves it running when it already serves this board". Each now also restarts after a `bot/` change.
- `CHANGELOG.md` `## Unreleased` entry.
- Optional follow-up, not part of this ticket: once ENG-078's reconcile step prints `pulled` and the merged diff touched `bot/`, its handoff text can run `question-bot.sh start $PROJECT_DIR/QUESTIONS.md` instead of asking the owner to restart the bot. Do not edit that text here.

**Out of scope:** pulling inside `question-bot.sh`; reconcile or `pull-main.sh` changes; detecting uncommitted edits to `bot/` (the signature follows committed `HEAD`); hashing code outside `bot/` (the child scripts are re-read from disk per call).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `tests/acceptance/test_question_bot_stale.py` fails at the base and passes with the fix: after a commit that changes a file under `bot/`, a second `start` with the same board restarts the bot (prints "started") instead of printing "running".
- [ ] A second `start` with no change to `bot/` and the same board still prints "running" and does not restart (respec 1) (a case in `tests/acceptance/test_question_bot_stale.py` covers it; it fails if `sig` varies between calls).
- [ ] A commit that changes only a file outside `bot/` does not restart the bot (respec 1) (a case in `tests/acceptance/test_question_bot_stale.py` fails if the hash covers all of `HEAD`).
- [ ] In a plugin root with no git ancestor, `start` exits 0 and prints "started" (respec 2) (a case in `tests/acceptance/test_question_bot_stale.py` fails if the git failure aborts `start`).
- [ ] The two docs named in Scope no longer state that only a board-set change restarts the bot.
- [ ] `commands.lint` passes (`bash -n`, `shellcheck -S warning`) for the changed script.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-17

- Underspecified: the hash command lacked `--verify` (without it a missing `bot` path prints `HEAD:bot` and exits 128, so the fallback was not empty), and Scope named only the `bot/` change test, not the cases for the no-change, outside-`bot/`, and non-git criteria.
- Changed: Scope gives the `--verify ... 2>/dev/null || true` form under `set -euo pipefail`, corrects the Unverified assumption, and puts all four `start` cases in `tests/acceptance/test_question_bot_stale.py`, the non-git one at a root with no git ancestor.
- Branch work: none exists yet; the RCA, debugger test, and doc/changelog scope stand.

## Re-spec 2 - 2026-11-17

- Underspecified: criterion 4 described the signature's internals instead of the observable outcome, and criterion 5 was a negative search-style check on code behavior.
- Changed: criterion 4 now states that `start` exits 0 and prints "started" in a root with no git ancestor; criterion 5 is dropped (Scope still says the script must not pull).
- Branch work: none exists yet; everything else stands.

## Rework 1 - 2026-11-17 (review)

Findings:
- tests/acceptance/test_question_bot_stale.py:1-64: the only acceptance test not built on tests/acceptance/fixture.py. It hand-rolls sh/git/commit helpers and passes git identity with -c, so git runs under the user's global and system gitconfig and the ambient TMPDIR and CODE_FACTORY_* variables.

Required fixes:
- [ ] Make the test a ScratchCase with with_state = False (exemplar: tests/acceptance/test_lock.py). Use self.s.code as the plugin root and commit with self.s.git / self.s.commit.
- [ ] For the no-git-ancestor case use self.s.root/plugin as the root. Build the env from self.s.env plus the overrides.
- [ ] Keep all four cases and their assertions unchanged.

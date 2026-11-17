# ENG-079 root cause: question bot can run stale code (no pull before start, no restart after a pull that moves HEAD)

- **Status**: confirmed
- **Passes**: 1 of 6; board round trips 0 of 3
- **Debug branch**: none
- **Ticket**: tickets/ENG-079-question-bot-restart-on-bot-change.md

## Symptom

GitHub #125: `scripts/question-bot.sh` `install_service` starts the question bot from the checkout as it stands; it does not pull first, and a running bot is not restarted after a pull that moves HEAD, so the bot can run code older than main. Source: BACKLOG.md (debug) item, discovery standalone 2026-11-17 (reports/discovery/standalone-2026-11-17-1.md). Related: Q77 (main 15 commits behind), ENG-078 (auto-pull main).

## Evidence

- BACKLOG.md (debug) item for #125.
- Pass 1, code read at origin/main e2dc6b1, `scripts/question-bot.sh`: `boards_list` sets `sig=$(printf '%s\n' "$root" "${list[@]}" | sha1sum ...)`, i.e. the plugin's path plus the board list. `start` returns "running (pid ...)" without restarting when the lock is held and the sigfile equals `sig` (line 111). This check runs before the systemd branch, so it covers both the background wrapper and the installed service. Nothing in the signature depends on HEAD or on `bot/` contents; the comment "the plugin version (its path)" assumes a versioned install path, which does not hold when the plugin runs from a git checkout.
- `$FACTORY_DIR/REPO.md` Conventions: "The plugin runs from this repo's main checkout, which only the owner updates." So `$root` is the same path before and after a pull.
- `install_service` and `run_foreground` contain no fetch/pull; `install_service` does `stop` then `systemctl restart`, so it loads the files on disk at install time. systemd `Restart=always` re-reads files only when the process exits.
- ENG-078 commit 65f7634 (read via `git show`, worktree not touched): adds `scripts/pull-main.sh` (fast-forward only, prints `pulled|current|skipped`), called from manage.md reconcile step 0.2. It does not change `scripts/question-bot.sh` or `bot/` (empty diff vs origin/main). After `pulled`, a `bot/` change only "files or extends that handoff to restart the bot", i.e. a manual owner step. The manager's `question-bot.sh start` runs at the start of each mode, before reconcile, and on later modes it no-ops because `sig` is unchanged.
- Pass 1, failing test `tests/acceptance/test_question_bot_stale.py` (scratch `debug-ENG-079`, not committed; full text in reports/ENG-079-debugger-1.md): git checkout with `scripts/question-bot.sh` + `bot/run.py`, fake venv python that logs "logged in as"; `start` -> "started"; commit a change to `bot/run.py` (HEAD count asserted 2); `start` again -> `running (pid 36745), 1 board(s)` instead of a restart. FAIL, reproduces the mechanism.

## Hypotheses

1. (confirmed) `start`'s restart signature is `$root` + boards only, so a pull that moves HEAD (even changing `bot/`) never triggers a restart; and nothing pulls before `start`/`install-service`.

## Ruled out

- ENG-078 fixing it: its `pull-main.sh` moves HEAD but neither it nor the reconcile text restarts the bot; it leaves an owner handoff.
- A self-reload in `bot/run.py`: no HEAD/git check there; it only re-reads `scripts/drive-loop.sh` and `discovery.sh` from disk per call (those child scripts do pick up new code; the bot's own Python does not).

## Cause

`scripts/question-bot.sh:boards_list` computes the restart signature `sig` from `$root` and the board list only; `start` (line 111) treats a matching `sig` as "already running the right bot". When the plugin runs from a git checkout, a pull changes the code under the same `$root`, so the signature does not change and the running process keeps the `bot/` code it loaded. Neither `start` nor `install_service` pulls, and ENG-078's `pull-main.sh` does not restart the bot.

## Why it escaped

The signature was designed for a versioned plugin install, where a new version means a new path ("the plugin version (its path)"). The repo's own convention (plugin runs from the main checkout) breaks that assumption, and no test covers `start` after the code under `$root` changes; there are no `question-bot.sh` tests in `tests/acceptance/`.

## Fix direction

- Add the code version to `sig` in `boards_list`: e.g. `git -C "$root" rev-parse -q HEAD:bot 2>/dev/null` (tree hash of `bot/`, so only bot changes restart it), falling back to empty when `$root` is not a git checkout (versioned installs keep the path rule). Then the manager's per-mode `question-bot.sh start` restarts a bot whose `bot/` changed, through the existing systemd or wrapper path.
- In ENG-078's reconcile text (or a follow-up), after `pull-main.sh` prints `pulled` and the merged diff touched `bot/`, run `question-bot.sh start $PROJECT_DIR/QUESTIONS.md` instead of filing a restart handoff.
- Pulling inside `question-bot.sh` is not recommended: pulling the main checkout stays `pull-main.sh`'s job (owner-only checkout, safety skips).
- Land the failing test above as `tests/acceptance/test_question_bot_stale.py`.

## Owner repro steps

## Pass log

- Pass 1: read `scripts/question-bot.sh` at origin/main and ENG-078's `pull-main.sh` + manage.md reconcile; wrote and ran failing test in scratch `debug-ENG-079` (second `start` after a `bot/` commit prints "running" instead of restarting). Cause confirmed.

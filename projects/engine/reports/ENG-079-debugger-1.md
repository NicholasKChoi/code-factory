# ENG-079 debugger pass 1

## Step taken

Read `scripts/question-bot.sh` at origin/main (e2dc6b1) in scratch `debug-ENG-079`; read ENG-078's
`scripts/pull-main.sh` and manage.md reconcile text read-only with `git show 65f7634` (ENG-078 worktree
untouched); wrote and ran a failing unit test in the scratch.

## Result

- `boards_list` sets `sig = sha1($root + boards)`; `start` line 111 returns "running" when the lock is
  held and the sigfile matches. The check comes before the systemd branch, so it covers both run modes.
- With the plugin running from the main checkout (REPO.md Conventions), `$root` never changes, so a
  pull that changes `bot/` never restarts the bot.
- `start`, `install_service`, `run_foreground` never pull. ENG-078's `pull-main.sh` fast-forwards but
  does not restart the bot; reconcile files a manual "restart the bot" handoff for `bot/` changes.
- Test run: first `start` -> "started"; commit to `bot/run.py`; second `start` ->
  `running (pid 36745), 1 board(s)`. FAIL. The test bot was stopped in tearDown (PID confirmed gone).

## RCA diff

Status investigating -> confirmed; Passes 0 -> 1. Added Evidence (code read, REPO.md convention,
ENG-078 read, failing test); Hypothesis 1 confirmed; Ruled out: ENG-078 fixing it, a self-reload in
`bot/run.py`. Filled Cause (`scripts/question-bot.sh:boards_list` signature / `start` line 111), Why it
escaped, Fix direction; one Pass log line.

## Failing test

`tests/acceptance/test_question_bot_stale.py`, written in scratch `debug-ENG-079` (not committed, no
branch; the scratch is removed). Full text for the fix ticket:

```python
"""A running bot must restart when `start` runs after the checkout's HEAD moved."""
import os
import shutil
import subprocess
import tempfile
import unittest

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")


def sh(*args, **kw):
    return subprocess.run(args, capture_output=True, text=True, timeout=120, **kw)


class StaleBot(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.root = os.path.join(self.tmp, "plugin")
        os.makedirs(os.path.join(self.root, "scripts"))
        os.makedirs(os.path.join(self.root, "bot"))
        shutil.copy(os.path.join(SRC, "scripts", "question-bot.sh"), os.path.join(self.root, "scripts"))
        shutil.copy(os.path.join(SRC, "bot", "requirements.txt"), os.path.join(self.root, "bot"))
        with open(os.path.join(self.root, "bot", "run.py"), "w") as f:
            f.write("# v1\n")
        g = ["git", "-C", self.root, "-c", "user.name=t", "-c", "user.email=t@t"]
        self.git = g
        sh("git", "init", "-q", self.root)
        sh(*g, "add", ".")
        sh(*g, "commit", "-qm", "v1")

        data = os.path.join(self.tmp, "data")
        venv_bin = os.path.join(data, "code-factory", "bot-venv", "bin")
        os.makedirs(venv_bin)
        fake = os.path.join(venv_bin, "python")
        with open(fake, "w") as f:
            f.write('#!/bin/bash\necho "logged in as test ($(cat "$(dirname "$1")/run.py"))"\nexec sleep 300\n')
        os.chmod(fake, 0o755)
        shutil.copy(os.path.join(self.root, "bot", "requirements.txt"),
                    os.path.join(data, "code-factory", "bot-venv", ".requirements"))
        env_file = os.path.join(self.tmp, "discord.env")
        with open(env_file, "w") as f:
            f.write("X=1\n")
        self.board = os.path.join(self.tmp, "QUESTIONS.md")
        open(self.board, "w").close()
        self.env = dict(os.environ, XDG_STATE_HOME=os.path.join(self.tmp, "state"),
                        XDG_DATA_HOME=data, XDG_CONFIG_HOME=os.path.join(self.tmp, "config"),
                        CODE_FACTORY_DISCORD_ENV=env_file, CODE_FACTORY_BOT_LOGIN_WAIT="10")
        self.env.pop("INVOCATION_ID", None)
        self.script = os.path.join(self.root, "scripts", "question-bot.sh")

    def tearDown(self):
        sh("bash", self.script, "stop", env=self.env)
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_start_restarts_after_head_moves(self):
        first = sh("bash", self.script, "start", self.board, env=self.env)
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertIn("started", first.stdout)

        with open(os.path.join(self.root, "bot", "run.py"), "w") as f:
            f.write("# v2\n")
        sh(*self.git, "commit", "-qam", "v2")
        self.assertEqual(sh(*self.git, "rev-list", "--count", "HEAD").stdout.strip(), "2")

        second = sh("bash", self.script, "start", self.board, env=self.env)
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertIn("started", second.stdout,
                      "start left the bot running on the code it loaded before HEAD moved: "
                      + second.stdout.strip())


if __name__ == "__main__":
    unittest.main()
```

## Fix direction (summary)

Include `git -C "$root" rev-parse -q HEAD:bot` (empty when not a git checkout) in `sig` in
`boards_list`, so the manager's per-mode `question-bot.sh start` restarts a bot whose `bot/` changed;
optionally have reconcile run `question-bot.sh start` after `pull-main.sh` prints `pulled` with a `bot/`
change instead of filing a restart handoff. Keep pulling out of `question-bot.sh`.

## Verdict

**CONFIRMED**. Cause: `scripts/question-bot.sh:boards_list` restart signature omits the code version
(only `$root` + boards), so `start` keeps a stale bot after a pull. Failing test:
`tests/acceptance/test_question_bot_stale.py` (text above; no branch).

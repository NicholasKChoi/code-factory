"""Fakes the question-bot tests share: a bot venv whose python is a shell script, a systemctl stub, and
bot-lock probes. It holds no TestCase, so a test module that imports it runs no case twice."""
import fcntl
import os
import shutil
import stat
import time

from fixture import PLUGIN_ROOT

UNIT = "code-factory-bot.service"
FAKE_BOT = '#!/bin/bash\necho "logged in as test"\nexec sleep 300\n'
STUB = """#!/usr/bin/env bash
echo "$*" >> "$STUB_CALLS"
case $2 in
  show-environment) exit "$STUB_SHOW_ENV" ;;
  is-enabled) exit "$STUB_ENABLED" ;;
  daemon-reload) exit "${STUB_RELOAD_FAIL:-0}" ;;
  show) [[ -z ${STUB_SHOW_FAIL:-} ]] || exit 1; echo "${STUB_MAINPID:-0}" ;;
  start | restart) echo "logged in as stub" >> "$XDG_STATE_HOME/code-factory/bot.log" ;;
esac
"""


def write_executable(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)
    os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR)


def fake_venv(data_home, bot=FAKE_BOT):
    """The venv `question-bot` uses under `data_home`, with `bot` as its python and a requirements stamp
    that matches the plugin's, so no start installs anything. Returns the venv path."""
    venv = os.path.join(data_home, "code-factory", "bot-venv")
    write_executable(os.path.join(venv, "bin", "python"), bot)
    shutil.copy(os.path.join(PLUGIN_ROOT, "bot", "requirements.txt"), os.path.join(venv, ".requirements"))
    return venv


def lock_held(path):
    """True when a process holds the flock on `path` now."""
    try:
        fd = os.open(path, os.O_RDONLY)
    except FileNotFoundError:
        return False
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return False
    except BlockingIOError:
        return True
    finally:
        os.close(fd)


def lock_frees(path, wait=5):
    """True once nothing holds the flock on `path`, polling up to `wait` seconds."""
    deadline = time.monotonic() + wait
    while lock_held(path):
        if time.monotonic() > deadline:
            return False
        time.sleep(0.1)
    return True

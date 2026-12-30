#!/usr/bin/env python3
"""Pushes a code branch to origin, falling back to HTTPS when the SSH transport fails or hangs.
Usage: push.py [--project <PROJECT_DIR>] <checkout dir> <git push arguments after the remote ...>
  e.g. push.py "$DIR" my-branch
       push.py "$DIR" --force-with-lease=my-branch HEAD:refs/heads/my-branch
       push.py "$DIR" --delete debug/x
Runs `git push origin <args>` in the checkout under `timeout`: CODE_FACTORY_PUSH_TIMEOUT seconds
(default 30), then a hard kill 5 seconds later. When that attempt times out (124, or 137 after the
hard kill) or git exits 128 (transport, connection, or SSH auth failure), and origin's URL is
scp-style `git@<host>:<owner>/<repo>` or `ssh://git@<host>[:<port>]/<owner>/<repo>`, it retries once
to `https://<host>/<owner>/<repo>.git` with credentials from `gh auth git-credential`. The retry
still pushes to the remote `origin` (only its push URL is overridden for that command, so a bare
--force-with-lease=<ref> resolves against origin/<ref>), and origin's configured URL is not changed.
Any other status, including 1 (the remote rejected the push), is returned as is without a retry,
and so is any origin URL that has no HTTPS form.
--project is for a manager's push and its subagents': `lock.py recheck <PROJECT_DIR>` runs first, and
unless it exits 0 (REPO.md globalLock is off, or this machine still has the lock) nothing is pushed, one
stderr line says why, and the exit is 3, which git push never gives.
Exit status: the last attempt's; 2 for a bad CODE_FACTORY_PUSH_TIMEOUT or a missing checkout dir;
1 when no checkout dir is given.
"""
import os
import re
import subprocess
import sys

import plugin

SCP_URL = re.compile(r"git@([^:/]+):([^/][^:]*)")
SSH_URL = re.compile(r"ssh://git@([^:/]+)(?::[0-9]+)?/(.+)", re.DOTALL)
OWNER_REPO = re.compile(r"[^/]+/[^/]+")
RETRY_STATUSES = (124, 137, 128)


def err(data):
    if isinstance(data, str):
        data = data.encode(errors="surrogateescape")
    sys.stderr.buffer.write(data)
    sys.stderr.buffer.flush()


def attempt(limit, checkout, *args):
    """Runs one git attempt under `timeout`; returns (status, captured stderr bytes)."""
    try:
        done = subprocess.run(["timeout", "--kill-after=5", limit, "git", "-C", checkout, *args],
                              stderr=subprocess.PIPE)
    except OSError as e:
        return 127, f"timeout: {e.strerror}\n".encode()
    # timeout kills its own process group after the hard kill, so the shell saw 137 where
    # subprocess reports the signal as a negative number.
    status = done.returncode
    return (128 - status if status < 0 else status), done.stderr


def https_form(url):
    m = SCP_URL.fullmatch(url) or SSH_URL.fullmatch(url)
    if not m:
        return None
    path = m.group(2)
    path = path[:-1] if path.endswith("/") else path
    path = path[:-4] if path.endswith(".git") else path
    if not OWNER_REPO.fullmatch(path):
        return None
    return f"https://{m.group(1)}/{path}.git"


def origin_url(checkout):
    done = subprocess.run(["git", "-C", checkout, "config", "--get", "remote.origin.url"],
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    return os.fsdecode(done.stdout.rstrip(b"\n")) if done.returncode == 0 else ""


def main(argv):
    project = None
    if argv[:1] == ["--project"] and len(argv) > 1:
        project, argv = argv[1], argv[2:]
    if not argv or not argv[0]:
        err("usage: push.py <checkout dir> <git push arguments ...>, or --project <PROJECT_DIR> before them\n")
        return 1
    checkout, args = argv[0], argv[1:]
    limit = os.environ.get("CODE_FACTORY_PUSH_TIMEOUT") or "30"
    if not re.fullmatch(r"[1-9][0-9]*", limit):
        err(f"push.py: CODE_FACTORY_PUSH_TIMEOUT must be a whole number of seconds, got '{limit}'\n")
        return 2
    if not os.path.isdir(checkout):
        err(f"push.py: no checkout at {checkout}\n")
        return 2

    why = plugin.lock_lost(project) if project is not None else ""
    if why:
        err(f"push.py: not pushed: {why}\n")
        return 3

    rc, first = attempt(limit, checkout, "push", "origin", *args)
    if rc == 0:
        err(first)
        return 0

    url = origin_url(checkout)
    https_url = https_form(url) if rc in RETRY_STATUSES else None
    if https_url is None:
        err(first)
        return rc

    err(f"push.py: push over SSH failed (status {rc}); retrying over HTTPS\n")
    rc2, second = attempt(limit, checkout,
                          "-c", f"url.{https_url}.pushInsteadOf={url}",
                          "-c", "credential.helper=!gh auth git-credential",
                          "push", "origin", *args)
    if rc2 == 0:
        err(second)
        return 0
    err(f"push.py: SSH attempt failed (status {rc}):\n")
    err(first)
    err(f"push.py: HTTPS attempt failed (status {rc2}):\n")
    err(second)
    return rc2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

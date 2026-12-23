#!/usr/bin/env python3
"""Runs one command in a checkout with the repo's toolchain loaded.
Usage: run-command.py <dir> <command string>
cd's into <dir>, evaluates REPO.md commands.shellSetup (for example
`source ~/.nvm/nvm.sh && nvm use 24`) with its output discarded, then runs the command string
with bash -c. Agents call this instead of chaining setup, cd, and the command in one Bash call,
which the permission checker often cannot parse and stops for the owner's approval.
"""
import os
import re
import signal
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import plugin  # noqa: E402

NAME = os.path.basename(__file__)
SETUP_LINE = re.compile(r"\s*shellSetup:\s*\"(.*?)\"\s*(#.*)?$")
# One bash evaluates the setup and then becomes the command, so what the setup exports reaches it.
WITH_SETUP = ('set -o pipefail; setup=$1 cmd=$2; shift 2; eval "$setup" >/dev/null 2>&1 || '
              '{ echo "$0: shellSetup failed: $setup" >&2; exit 2; }; exec bash -c "$cmd"')


def shell_setup(factory_dir):
    path = os.path.join(factory_dir, "REPO.md")
    if not os.path.isfile(path):
        return ""
    with open(path) as f:
        for line in f:
            m = SETUP_LINE.match(line)
            if m:
                return m.group(1)
    return ""


def main(argv):
    if len(argv) < 2:
        print("usage: %s <dir> <command string>" % NAME, file=sys.stderr)
        return 2
    try:
        os.chdir(argv[0])
    except OSError as e:
        print("%s: cd: %s: %s" % (NAME, argv[0], e.strerror), file=sys.stderr)
        return 1

    done = subprocess.run(plugin.script_cmd("locate"), stdout=subprocess.PIPE, text=True)
    if done.returncode:
        return done.returncode

    command = " ".join(argv[1:])
    setup = shell_setup(done.stdout.rstrip("\n"))
    # Python starts with these ignored, and exec would pass the ignore on to the command.
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    signal.signal(signal.SIGXFSZ, signal.SIG_DFL)
    if setup:
        os.execvp("bash", ["bash", "-c", WITH_SETUP, NAME, setup, command])
    os.execvp("bash", ["bash", "-c", command])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

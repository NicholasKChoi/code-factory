#!/usr/bin/env python3
"""Starts, checks, and stops a dev server for an agent, so agents never hand-roll `&`, sleep loops,
or pkill (each of which stops for the owner's approval or is blocked outright).

  serve.py start <dir> <port> <command string> [timeout-seconds]
      Runs the command through run-command.py in its own process group, logs to $STATE/<port>.log,
      and waits (default 120s) until 127.0.0.1:<port> accepts connections. Prints the URL and the
      log path. Exits 1, stopping the server and printing the log tail, if it dies or times out.
  serve.py stop <port>     Kills the process group started for <port>; confirms the port is free.
  serve.py status <port>   Prints running or stopped.

<port> must be a canonical TCP port, 1 to 65535 in decimal digits; any other value exits 2.

$STATE is ${CODE_FACTORY_SERVE_DIR:-${XDG_STATE_HOME:-$HOME/.local/state}/code-factory/serve}, the
per-user dir, so sessions with different TMPDIRs see the same servers.
"""
import os
import re
import signal
import socket
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import plugin  # noqa: E402

NAME = os.path.basename(__file__)
POLLS = 20
POLL_SECONDS = 0.5


def state_dir():
    explicit = os.environ.get("CODE_FACTORY_SERVE_DIR")
    if explicit:
        return explicit
    base = os.environ.get("XDG_STATE_HOME") or os.path.join(os.path.expanduser("~"), ".local", "state")
    return os.path.join(base, "code-factory", "serve")


def bad_port(port):
    """True, after printing the reason, when port is not a canonical TCP port (1-65535, no sign or leading zero)."""
    if re.fullmatch(r"[1-9][0-9]{0,4}", port) and int(port) <= 65535:
        return False
    print("%s: invalid port %r: expected a TCP port number from 1 to 65535" % (NAME, port), file=sys.stderr)
    return True


def listening(port):
    try:
        with socket.create_connection(("127.0.0.1", int(port)), timeout=5):
            return True
    except (OSError, ValueError, OverflowError):
        return False


def read_pid(pid_file):
    """The pid the file holds, or None when it is absent or does not hold a positive integer."""
    try:
        with open(pid_file) as f:
            text = f.read().rstrip("\n")
    except OSError:
        return None
    return int(text) if text.isascii() and text.isdigit() and int(text) > 0 else None


def process_alive(pid, child=None):
    """A child is checked by polling it: an exited, unreaped child still answers signal 0."""
    if child is not None:
        return child.poll() is None
    if pid is None:
        return False
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    return True


def alive(pid_file, child=None):
    return os.path.isfile(pid_file) and process_alive(read_pid(pid_file), child)


def kill_group(pid, sig):
    if pid is None:
        return
    try:
        os.killpg(pid, sig)
    except OSError:
        pass


def stop(state, port, child=None, quiet=False):
    pid_file = os.path.join(state, "%s.pid" % port)
    if os.path.isfile(pid_file):
        pid = read_pid(pid_file)
        kill_group(pid, signal.SIGTERM)
        for _ in range(POLLS):
            if not process_alive(pid, child):
                break
            time.sleep(POLL_SECONDS)
        kill_group(pid, signal.SIGKILL)
        try:
            os.remove(pid_file)
        except FileNotFoundError:
            pass
    for _ in range(POLLS):
        if not listening(port):
            if not quiet:
                print("stopped: port %s free" % port)
            return 0
        time.sleep(POLL_SECONDS)
    print("port %s still in use by a process %s did not start" % (port, NAME), file=sys.stderr)
    return 1


def print_log_tail(log):
    sys.stderr.flush()
    with open(log, "rb") as f:
        lines = f.readlines()
    sys.stderr.buffer.write(b"".join(lines[-20:]))
    sys.stderr.buffer.flush()


def wait_seconds(text):
    try:
        return max(int(float(text)), 0)
    except (ValueError, OverflowError):
        return 0


def start(state, args):
    if len(args) < 4:
        print("usage: %s start <dir> <port> <command> [timeout]" % NAME, file=sys.stderr)
        return 2
    directory, port, command = args[1:4]
    if bad_port(port):
        return 2
    limit = args[4] if len(args) > 4 and args[4] else "120"
    pid_file = os.path.join(state, "%s.pid" % port)
    log = os.path.join(state, "%s.log" % port)
    if alive(pid_file):
        print("already running: http://127.0.0.1:%s (log %s)" % (port, log))
        return 0
    if listening(port):
        print("port %s already in use by another process" % port, file=sys.stderr)
        return 1
    with open(log, "wb") as log_file:
        child = subprocess.Popen(plugin.script_cmd("run", directory, command), stdin=subprocess.DEVNULL,
                                 stdout=log_file, stderr=log_file, start_new_session=True)
    with open(pid_file, "w") as f:
        f.write("%d\n" % child.pid)
    for _ in range(wait_seconds(limit)):
        if listening(port):
            print("running: http://127.0.0.1:%s (log %s)" % (port, log))
            return 0
        if not alive(pid_file, child):
            print("server exited before listening on %s; log tail:" % port, file=sys.stderr)
            print_log_tail(log)
            try:
                os.remove(pid_file)
            except FileNotFoundError:
                pass
            return 1
        time.sleep(1)
    print("timed out after %ss waiting for port %s; log tail:" % (limit, port), file=sys.stderr)
    print_log_tail(log)
    stop(state, port, child, quiet=True)
    return 1


def main(argv):
    state = state_dir()
    try:
        os.makedirs(state, exist_ok=True)
    except OSError as e:
        print("mkdir: cannot create directory \u2018%s\u2019: %s" % (e.filename, e.strerror), file=sys.stderr)
        print("%s: cannot create state dir %s" % (NAME, state), file=sys.stderr)
        return 1
    sub = argv[0] if argv else ""
    if sub == "start":
        return start(state, argv)
    if sub in ("stop", "status"):
        if len(argv) != 2:
            print("usage: %s %s <port>" % (NAME, sub), file=sys.stderr)
            return 2
        if bad_port(argv[1]):
            return 2
        if sub == "stop":
            return stop(state, argv[1])
        print("running" if alive(os.path.join(state, "%s.pid" % argv[1])) else "stopped")
        return 0
    print("usage: %s start|stop|status ..." % NAME, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

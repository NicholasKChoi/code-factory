"""State-machine model of scripts/serve (tests/acceptance/models/serve.json).

A state is what the world holds for one per-case port: the pid file in the scratch state dir, the process
group it names, and who listens on the port. Builders start no server through the script under test, so a
world does not depend on the impl. Commands the inputs start record their leader pid in `leader`, so the
teardown finds a group whose pid file the script removed. Teardown kills every recorded group, then fails
when a group or the port is still alive.
"""
import os
import signal
import socket
import subprocess
import sys
import time

from fixture import TIMEOUT
from modelcheck import ModelCase
from test_serve import free_port

GONE_WAIT = 10


def listening(port):
    with socket.socket() as sock:
        return sock.connect_ex(("127.0.0.1", port)) == 0


def group_alive(pid):
    try:
        os.killpg(pid, 0)
    except ProcessLookupError:
        return False
    return True


def wait_for(condition):
    deadline = time.monotonic() + GONE_WAIT
    while time.monotonic() < deadline:
        if condition():
            return True
        time.sleep(0.05)
    return condition()


class ServeModel(ModelCase):
    MODEL = "serve"
    with_state = False

    def _fresh_scratch(self):
        super()._fresh_scratch()
        self.port = free_port()
        self.pids = set()
        self.foreign = None
        self.addCleanup(self.teardown, self.s, self.port, self.pids)

    def p(self, *parts):
        return os.path.join(self.s.root, *parts)

    @property
    def state_dir(self):
        return os.path.join(self.s.env["XDG_STATE_HOME"], "code-factory", "serve")

    @property
    def pid_file(self):
        return os.path.join(self.state_dir, f"{self.port}.pid")

    def file_pid(self, path):
        try:
            with open(path) as f:
                text = f.read().strip()
        except FileNotFoundError:
            return None
        return int(text) if text.isdigit() else None

    def teardown(self, s, port, pids):
        """Kills every recorded group, then fails when one is still alive or the port is still taken."""
        pid_file = os.path.join(s.env["XDG_STATE_HOME"], "code-factory", "serve", f"{port}.pid")
        for path in (pid_file, os.path.join(s.root, "leader")):
            pid = self.file_pid(path)
            if pid:
                pids.add(pid)
        for pid in pids:
            try:
                os.killpg(pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        survivors = [pid for pid in pids if not wait_for(lambda: not group_alive(pid))]
        if survivors:
            self.fail(f"process groups {survivors} outlived the case")
        if not wait_for(lambda: not listening(port)):
            self.fail(f"port {port} still has a listener after the case")

    def command(self, listen):
        leader = f"echo $$ > {self.p('leader')}; "
        if listen:
            return leader + f"exec {sys.executable} -m http.server {self.port} --bind 127.0.0.1"
        return leader + "exec sleep 300"

    # States.

    def state_idle(self): pass

    def state_running(self):
        os.makedirs(self.state_dir)
        launched = subprocess.run(
            ["bash", "-c", 'setsid "$@" >/dev/null 2>&1 < /dev/null & echo $!', "launch", sys.executable, "-m",
             "http.server", str(self.port), "--bind", "127.0.0.1"],
            capture_output=True, text=True, timeout=TIMEOUT, check=True)
        pid = int(launched.stdout)
        self.pids.add(pid)
        with open(self.pid_file, "w") as f:
            f.write(f"{pid}\n")
        if not wait_for(lambda: listening(self.port)):
            raise RuntimeError("the fixture server never listened")

    def state_foreign(self):
        self.foreign = socket.socket()
        self.foreign.bind(("127.0.0.1", self.port))
        self.foreign.listen()
        self.addCleanup(self.foreign.close)

    def state_stale(self):
        os.makedirs(self.state_dir)
        exited = subprocess.Popen(["true"])
        exited.wait()
        with open(self.pid_file, "w") as f:
            f.write(f"{exited.pid}\n")

    def is_idle(self):
        if os.path.exists(self.pid_file) or listening(self.port):
            return False
        leader = self.file_pid(self.p("leader"))
        return not leader or wait_for(lambda: not group_alive(leader))

    def is_running(self):
        pid = self.file_pid(self.pid_file)
        return bool(pid) and group_alive(pid) and listening(self.port)

    def is_foreign(self):
        return self.foreign is not None and not os.path.exists(self.pid_file) and listening(self.port)

    def is_stale(self):
        pid = self.file_pid(self.pid_file)
        if not pid or listening(self.port):
            return False
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return True
        return False

    # Inputs.

    def input_start_http(self):
        return ["start", self.s.code, str(self.port), self.command(True), "30"], {}

    def input_start_exits(self):
        return ["start", self.s.code, str(self.port), "echo boom; exit 3", "30"], {}

    def input_start_never(self):
        return ["start", self.s.code, str(self.port), self.command(False), "1"], {}

    def input_stop(self): return ["stop", str(self.port)], {}
    def input_status(self): return ["status", str(self.port)], {}
    def input_start_few_args(self): return ["start", self.s.code, str(self.port)], {}
    def input_stop_no_port(self): return ["stop"], {}
    def input_status_no_port(self): return ["status"], {}
    def input_unknown_subcommand(self): return ["restart", str(self.port)], {}
    def input_no_args(self): return [], {}

    def input_blocked_state_dir(self):
        blocker = self.p("blocker")
        with open(blocker, "w") as f:
            f.write("file")
        argv, _ = self.input_start_http()
        return argv, {"env": {"XDG_STATE_HOME": blocker}}


if __name__ == "__main__":
    import unittest
    unittest.main()

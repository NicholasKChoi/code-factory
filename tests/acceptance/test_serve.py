import os
import signal
import socket
import subprocess
import sys
import time
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase

sys.path.insert(0, os.path.join(PLUGIN_ROOT, "scripts"))
import plugin  # noqa: E402


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


class ServeCase(ScratchCase):
    def setUp(self):
        super().setUp()
        self.port = free_port()
        self.ports = []
        self.addCleanup(self.stop_all)

    def stop_all(self):
        for port in self.ports:
            self.serve("stop", str(port))

    def serve(self, *args, env=None):
        merged = dict(self.s.env)
        for key, value in (env or {}).items():
            if value is None:
                merged.pop(key, None)
            else:
                merged[key] = value
        return subprocess.run(
            [sys.executable, os.path.join(PLUGIN_ROOT, "scripts/serve.py"), *args],
            cwd=self.s.code, env=merged, capture_output=True, text=True, timeout=TIMEOUT,
        )

    def start(self, env=None, port=None):
        port = port or self.port
        self.ports.append(port)
        command = f"{sys.executable} -m http.server {port} --bind 127.0.0.1"
        return self.serve("start", self.s.code, str(port), command, "30", env=env)

    def tmp(self, name):
        path = os.path.join(self.s.root, name)
        os.makedirs(path, exist_ok=True)
        return path


class ServeStateDirTest(ServeCase):
    def test_other_tmpdir_sees_and_stops_server(self):
        env_a = {"TMPDIR": self.tmp("tmp-a")}
        env_b = {"TMPDIR": self.tmp("tmp-b")}
        started = self.start(env=env_a)
        self.assertEqual(started.returncode, 0, started.stderr)
        status = self.serve("status", str(self.port), env=env_b)
        self.assertEqual(status.stdout.strip(), "running")
        stopped = self.serve("stop", str(self.port), env=env_b)
        self.assertEqual(stopped.returncode, 0, stopped.stderr)
        self.assertEqual(self.serve("status", str(self.port), env=env_a).stdout.strip(), "stopped")
        with socket.socket() as sock:
            self.assertNotEqual(sock.connect_ex(("127.0.0.1", self.port)), 0)

    def test_default_dir_is_under_xdg_state_home(self):
        self.assertEqual(self.start().returncode, 0)
        base = os.path.join(self.s.env["XDG_STATE_HOME"], "code-factory", "serve")
        self.assertTrue(os.path.isfile(os.path.join(base, f"{self.port}.pid")))
        self.assertTrue(os.path.isfile(os.path.join(base, f"{self.port}.log")))
        tmp_entries = os.listdir(self.s.env["TMPDIR"])
        self.assertEqual(tmp_entries, [])

    def test_unset_and_empty_xdg_state_home_fall_back_to_home(self):
        for xdg in (None, ""):
            with self.subTest(xdg=xdg):
                home = self.tmp(f"home-{xdg is None}")
                port = free_port()
                env = {"HOME": home, "XDG_STATE_HOME": xdg}
                self.assertEqual(self.start(env=env, port=port).returncode, 0)
                base = os.path.join(home, ".local", "state", "code-factory", "serve")
                self.assertTrue(os.path.isfile(os.path.join(base, f"{port}.pid")))
                self.assertEqual(os.listdir(self.s.env["TMPDIR"]), [])
                self.assertEqual(self.serve("stop", str(port), env=env).returncode, 0)

    def test_serve_dir_override_decides_location(self):
        override = os.path.join(self.s.root, "override")
        env = {"CODE_FACTORY_SERVE_DIR": override}
        self.assertEqual(self.start(env=env).returncode, 0)
        self.assertTrue(os.path.isfile(os.path.join(override, f"{self.port}.pid")))
        self.assertTrue(os.path.isfile(os.path.join(override, f"{self.port}.log")))
        self.assertFalse(os.path.exists(os.path.join(self.s.env["XDG_STATE_HOME"], "code-factory")))
        self.assertEqual(self.serve("stop", str(self.port), env=env).returncode, 0)

    def test_uncreatable_state_dir_fails_without_starting_server(self):
        blocker = os.path.join(self.s.root, "blocker")
        with open(blocker, "w") as f:
            f.write("file")
        env = {"XDG_STATE_HOME": blocker}
        done = self.start(env=env)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("cannot create state dir", done.stderr)
        with socket.socket() as sock:
            self.assertNotEqual(sock.connect_ex(("127.0.0.1", self.port)), 0)
        self.assertEqual(os.listdir(self.s.env["TMPDIR"]), [])


def alive(pid):
    try:
        os.killpg(pid, 0)
    except ProcessLookupError:
        return False
    return True


def gone(pid, wait=10):
    deadline = time.monotonic() + wait
    while time.monotonic() < deadline:
        if not alive(pid):
            return True
        time.sleep(0.05)
    return not alive(pid)


class ServeProcessTest(ServeCase):
    def state_file(self, suffix):
        return os.path.join(self.s.env["XDG_STATE_HOME"], "code-factory", "serve", f"{self.port}.{suffix}")

    def kill_group(self, pid):
        try:
            os.killpg(pid, signal.SIGKILL)
        except ProcessLookupError:
            pass

    def test_script_cmd_resolves_to_the_py_and_the_sh_is_gone(self):
        self.assertEqual(plugin.script_cmd("serve")[1], os.path.join(PLUGIN_ROOT, "scripts", "serve.py"))
        self.assertFalse(os.path.exists(os.path.join(PLUGIN_ROOT, "scripts", "serve.sh")))

    def test_stop_kills_the_whole_group_not_only_the_leader(self):
        marker = os.path.join(self.s.root, "child.pid")
        command = (f"sleep 300 & echo $! > {marker}; "
                   f"exec {sys.executable} -m http.server {self.port} --bind 127.0.0.1")
        self.ports.append(self.port)
        started = self.serve("start", self.s.code, str(self.port), command, "30")
        self.assertEqual(started.returncode, 0, started.stderr)
        with open(self.state_file("pid")) as f:
            leader = int(f.read())
        with open(marker) as f:
            child = int(f.read())
        self.addCleanup(self.kill_group, leader)
        self.assertEqual(os.getpgid(child), leader)
        stopped = self.serve("stop", str(self.port))
        self.assertEqual(stopped.returncode, 0, stopped.stderr)
        self.assertTrue(gone(leader), "the group outlived stop")

    def test_command_that_exits_at_once_fails_within_the_wait(self):
        began = time.monotonic()
        done = self.serve("start", self.s.code, str(self.port), "exit 3", "30")
        self.assertEqual(done.returncode, 1)
        self.assertLess(time.monotonic() - began, 10)
        self.assertIn("exited before listening", done.stderr)
        self.assertFalse(os.path.exists(self.state_file("pid")))

    def test_log_tail_counts_only_newlines_as_line_breaks(self):
        command = ('for i in $(seq 1 30); do echo "line $i"; done; '
                   'printf "step\\r%.0s" $(seq 1 25); echo; exit 3')
        done = self.serve("start", self.s.code, str(self.port), command, "30")
        self.assertEqual(done.returncode, 1)
        self.assertIn("line 12\n", done.stderr)
        self.assertNotIn("line 11\n", done.stderr)

    def test_captured_pipes_close_while_the_server_keeps_running(self):
        self.ports.append(self.port)
        command = f"{sys.executable} -m http.server {self.port} --bind 127.0.0.1"
        proc = subprocess.Popen(
            [sys.executable, os.path.join(PLUGIN_ROOT, "scripts/serve.py"), "start", self.s.code,
             str(self.port), command, "30"],
            cwd=self.s.code, env=self.s.env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            _, err = proc.communicate(timeout=20)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
            self.fail("start kept the caller's pipes open after the script exited")
        self.assertEqual(proc.returncode, 0, err)
        self.assertEqual(self.serve("status", str(self.port)).stdout.strip(), "running")


class ServePortTest(ServeCase):
    BAD_PORTS = ["../x", "a/b", "", "abc", "+80", "-1", " 80", "80 ", "80\n", "0", "65536", "080", "\u0663\u0663"]

    def serve_dir(self):
        return os.path.join(self.s.env["XDG_STATE_HOME"], "code-factory", "serve")

    def run_sub(self, sub, port):
        if sub == "start":
            return self.serve("start", self.s.code, port, "exit 0", "5")
        return self.serve(sub, port)

    def test_bad_port_exits_2_naming_it_for_every_subcommand(self):
        for sub in ("start", "stop", "status"):
            for port in self.BAD_PORTS:
                with self.subTest(sub=sub, port=port):
                    done = self.run_sub(sub, port)
                    self.assertEqual(done.returncode, 2, done.stderr)
                    self.assertIn(repr(port), done.stderr)
                    self.assertEqual(done.stdout, "")

    def test_traversal_port_touches_nothing_outside_the_state_dir(self):
        outside = os.path.join(os.path.dirname(self.serve_dir()), "x.pid")
        os.makedirs(os.path.dirname(outside), exist_ok=True)
        victim = subprocess.Popen(["sleep", "300"], start_new_session=True)
        self.addCleanup(victim.wait)
        self.addCleanup(self.kill_victim, victim)
        with open(outside, "w") as f:
            f.write("%d\n" % victim.pid)
        self.assertEqual(self.run_sub("stop", "../x").returncode, 2)
        self.assertEqual(self.run_sub("status", "../x").returncode, 2)
        self.assertIsNone(victim.poll())
        with open(outside) as f:
            self.assertEqual(f.read().strip(), str(victim.pid))
        os.remove(outside)
        self.assertEqual(self.run_sub("start", "../x").returncode, 2)
        parent = os.path.dirname(self.serve_dir())
        self.assertEqual([n for n in os.listdir(parent) if n != "serve"], [])
        self.assertEqual(os.listdir(self.serve_dir()), [])

    def kill_victim(self, victim):
        try:
            os.killpg(victim.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass

    def test_range_ends_are_accepted_and_just_past_them_are_not(self):
        for port, code in (("1", 0), ("65535", 0), ("0", 2), ("65536", 2)):
            with self.subTest(port=port):
                done = self.serve("status", port)
                self.assertEqual(done.returncode, code, done.stderr)
                if code == 0:
                    self.assertEqual(done.stdout.strip(), "stopped")

    def test_start_argument_count_is_checked_before_the_port(self):
        for args in (["../x"], ["../x", "../x"], []):
            with self.subTest(args=args):
                done = self.serve("start", *args)
                self.assertEqual(done.returncode, 2)
                self.assertIn("usage: serve.py start <dir> <port> <command> [timeout]", done.stderr)
                self.assertNotIn("invalid port", done.stderr)


if __name__ == "__main__":
    unittest.main()

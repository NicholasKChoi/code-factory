import os
import socket
import subprocess
import sys
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase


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
            ["bash", os.path.join(PLUGIN_ROOT, "scripts/serve.sh"), *args],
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


if __name__ == "__main__":
    unittest.main()

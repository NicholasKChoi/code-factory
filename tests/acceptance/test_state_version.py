"""`state-version.sh` marks a migration required only when `required: yes` is in its first five lines."""
import os
import shutil
import subprocess
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase, slow_shim

HEAD5 = '[[ $1 == -5 && $# -eq 2 ]]'


class StateVersionCase(ScratchCase):
    def setUp(self):
        super().setUp()
        self.plugin = os.path.join(self.s.root, "plugin")
        self.migrations = os.path.join(self.plugin, "migrations")
        os.makedirs(os.path.join(self.plugin, "scripts"))
        os.makedirs(self.migrations)
        shutil.copy(os.path.join(PLUGIN_ROOT, "scripts", "state-version.sh"), os.path.join(self.plugin, "scripts"))
        self.state = os.path.join(self.s.root, "state-dir")
        os.makedirs(self.state)
        with open(os.path.join(self.state, "REPO.md"), "w") as f:
            f.write("stateVersion: 0\n")

    def migration(self, name, text):
        path = os.path.join(self.migrations, name)
        with open(path, "w") as f:
            f.write(text)
        return os.path.realpath(path)

    def pending(self, path_env=None):
        env = dict(self.s.env)
        if path_env:
            env["PATH"] = path_env
        done = subprocess.run(["bash", os.path.join(self.plugin, "scripts", "state-version.sh"), self.state],
                              env=env, capture_output=True, text=True, timeout=TIMEOUT)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        return done.stdout.splitlines()[1:]


class KindTest(StateVersionCase):
    def test_marker_in_the_first_five_lines_is_required_and_a_later_one_optional(self):
        top = self.migration("001-a.md", "required: yes\n\nDo it.\n")
        fifth = self.migration("002-b.md", "x\nx\nx\nx\nrequired: yes\n")
        sixth = self.migration("003-c.md", "x\nx\nx\nx\nx\nrequired: yes\n")
        none = self.migration("004-d.md", "required: no\n")
        self.assertEqual(self.pending(), [f"{top} required", f"{fifth} required",
                                          f"{sixth} optional", f"{none} optional"])

    def test_a_head_that_keeps_writing_after_the_marker_does_not_hide_it(self):
        top = self.migration("001-a.md", "required: yes\n\nDo it.\n")
        other = self.migration("002-b.md", "required: no\n")
        path = slow_shim(os.path.join(self.s.root, "shim"), "head", HEAD5)
        self.assertEqual(self.pending(path), [f"{top} required", f"{other} optional"])


if __name__ == "__main__":
    unittest.main()

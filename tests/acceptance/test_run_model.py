"""State-machine model of scripts/run (tests/acceptance/models/run.json).

A state is the `commands.shellSetup` line the scratch state dir's REPO.md holds, or no REPO.md at all.
An input is the argument list the script gets and the directory the caller runs in; a run changes
nothing. The setup scripts write a marker to stdout and stderr so a leak of the setup's output shows.
"""
import os
import re
import unittest

from fixture import PLUGIN_ROOT
from modelcheck import ModelCase

SCRIPTS = os.path.join(PLUGIN_ROOT, "scripts")
NOISE = "echo noise; echo err >&2; "
SETUPS = {
    "no-setup": '""',
    "exports": '"%sexport CF_PROBE=1"' % NOISE,
    "comment": '"export CF_PROBE=2"   # say "hi"',
    "failing": '"%sfalse"' % NOISE,
    "pipe-fails": '"echo noise; false | true"',
}
SETUP_LINE = re.compile(r"(?m)^  shellSetup:.*$")
PROBE = 'echo "probe=${CF_PROBE-unset}"'


class RunModel(ModelCase):
    MODEL = "run"
    with_state = True

    def _fresh_scratch(self):
        super()._fresh_scratch()
        self.cwd = None
        run = self.s.run
        self.s.run = lambda path, *args, **kw: run(path, *args, **{**kw, "cwd": self.cwd})

    @property
    def repo_md(self):
        return os.path.join(self.s.factory, "REPO.md")

    def set_setup(self, name):
        with open(self.repo_md) as f:
            text = f.read()
        with open(self.repo_md, "w") as f:
            f.write(SETUP_LINE.sub(lambda _: "  shellSetup: " + SETUPS[name], text))

    def has_setup(self, name):
        if not os.path.exists(self.repo_md):
            return False
        with open(self.repo_md) as f:
            return ("  shellSetup: " + SETUPS[name]) in f.read().splitlines()

    def state_no_setup(self): self.set_setup("no-setup")
    def state_exports(self): self.set_setup("exports")
    def state_comment(self): self.set_setup("comment")
    def state_failing(self): self.set_setup("failing")
    def state_pipe_fails(self): self.set_setup("pipe-fails")
    def state_no_repo_md(self): os.remove(self.repo_md)

    def is_no_setup(self): return self.has_setup("no-setup")
    def is_exports(self): return self.has_setup("exports")
    def is_comment(self): return self.has_setup("comment")
    def is_failing(self): return self.has_setup("failing")
    def is_pipe_fails(self): return self.has_setup("pipe-fails")
    def is_no_repo_md(self): return not os.path.exists(self.repo_md)

    def input_no_args(self): return [], {}
    def input_one_arg(self): return [self.s.code], {}
    def input_missing_dir(self): return [os.path.join(self.s.root, "absent"), "echo ran"], {}
    def input_print_probe(self): return [self.s.code, PROBE], {}
    def input_streams_exit_zero(self): return [self.s.code, "echo out; echo err >&2"], {}
    def input_exit_three(self): return [self.s.code, "exit 3"], {}
    def input_several_args(self): return [self.s.code, "echo", "'a", "", "b'"], {}
    def input_sigpipe(self): return [self.s.code, 'yes | head -1 >/dev/null; echo "${PIPESTATUS[0]}"'], {}

    def input_print_dir(self):
        self.cwd = self.s.root
        return [self.s.code, "pwd"], {}

    def input_dir_outside_repo(self):
        outside = os.path.join(self.s.root, "outside")
        os.mkdir(outside)
        return [outside, "echo ran"], {"env": {"GIT_CEILING_DIRECTORIES": self.s.root}}


class ModelOriginTest(unittest.TestCase):
    def test_the_live_sh_is_gone_and_the_py_exists(self):
        self.assertFalse(os.path.exists(os.path.join(SCRIPTS, "run.sh")))
        self.assertTrue(os.path.isfile(os.path.join(SCRIPTS, "run-command.py")))


if __name__ == "__main__":
    unittest.main()

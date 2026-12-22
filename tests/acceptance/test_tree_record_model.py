"""State-machine model of scripts/tree-record (tests/acceptance/models/tree-record.json).

Each state is what sits at `self.target`, the directory the script records.
"""
import os
import subprocess
import unittest

from fixture import TIMEOUT
from modelcheck import ModelCase


class TreeRecordModel(ModelCase):
    MODEL = "tree-record"
    with_state = False

    @property
    def target(self):
        return os.path.join(self.s.root, "target")

    def probe(self, *args):
        return subprocess.run(["git", "-C", self.target, *args], env=self.s.env, capture_output=True,
                              text=True, timeout=TIMEOUT)

    def state_clean(self):
        self.s.git("clone", "-q", self.s.origin, self.target, cwd=self.s.root)

    def state_tracked_edit(self):
        self.state_clean()
        with open(os.path.join(self.target, "README.md"), "w") as f:
            f.write("edited\n")

    def state_untracked_file(self):
        self.state_clean()
        with open(os.path.join(self.target, "new.txt"), "w") as f:
            f.write("new\n")

    def state_no_commits(self):
        self.s.git("init", "-q", self.target, cwd=self.s.root)

    def state_plain_dir(self):
        os.mkdir(self.target)

    def state_missing_dir(self):
        pass

    def is_clean(self):
        head = self.probe("rev-parse", "--verify", "HEAD")
        status = self.probe("status", "--porcelain", "--untracked-files=all")
        return head.returncode == 0 and status.returncode == 0 and status.stdout == ""

    def is_tracked_edit(self):
        return self.probe("status", "--porcelain", "--untracked-files=all").stdout == " M README.md\n"

    def is_untracked_file(self):
        return self.probe("status", "--porcelain", "--untracked-files=all").stdout == "?? new.txt\n"

    def is_no_commits(self):
        return (self.probe("rev-parse", "--is-inside-work-tree").returncode == 0
                and self.probe("rev-parse", "--verify", "HEAD").returncode != 0)

    def is_plain_dir(self):
        return os.path.isdir(self.target) and self.probe("rev-parse", "--is-inside-work-tree").returncode != 0

    def is_missing_dir(self):
        return not os.path.exists(self.target)

    def input_record(self):
        return [self.target], {"env": {"LC_ALL": "C"}}

    def input_no_arg(self):
        return [], {}

    def input_empty_arg(self):
        return [""], {}


if __name__ == "__main__":
    unittest.main()

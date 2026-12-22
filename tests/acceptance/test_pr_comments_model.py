"""State-machine model of scripts/pr-comments (tests/acceptance/models/pr-comments.json).

A fake `gh` first on PATH prints each call's arguments on one stdout line, so stdout shows which calls
were made and in what order. A state is the fake's mode file: absent for gh-ok, `2` for gh-fails-second
(the call that fails, counted from 1).
"""
import os
import stat
import unittest

from modelcheck import ModelCase

FAKE_GH = r'''#!/usr/bin/env bash
d=$(dirname "$0")/../gh-state
n=$(( $(cat "$d/count" 2>/dev/null || echo 0) + 1 ))
echo "$n" > "$d/count"
if [ "$n" = "$(cat "$d/fail-at" 2>/dev/null)" ]; then echo "gh: boom" >&2; exit 7; fi
printf '%s\n' "$*"
'''


class PrCommentsModel(ModelCase):
    MODEL = "pr-comments"
    with_state = False

    @property
    def mode(self):
        return os.path.join(self.s.root, "gh-state", "fail-at")

    def state_gh_ok(self):
        os.mkdir(os.path.join(self.s.root, "gh-state"))
        path = os.path.join(self.s.root, "bin", "gh")
        with open(path, "w") as f:
            f.write(FAKE_GH)
        os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR)

    def state_gh_fails_second(self):
        self.state_gh_ok()
        with open(self.mode, "w") as f:
            f.write("2\n")

    def is_gh_ok(self):
        return os.path.isdir(os.path.dirname(self.mode)) and not os.path.exists(self.mode)

    def is_gh_fails_second(self):
        if not os.path.exists(self.mode):
            return False
        with open(self.mode) as f:
            return f.read() == "2\n"

    def input_no_args(self):
        return [], {}

    def input_repo_only(self):
        return ["github.com/owner/name"], {}

    def input_one_pr(self):
        return ["github.com/owner/name", "11"], {}

    def input_two_prs(self):
        return ["github.com/owner/name", "11", "12"], {}


if __name__ == "__main__":
    unittest.main()

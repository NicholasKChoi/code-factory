"""State-machine model of scripts/push (tests/acceptance/models/push.json).

A state is the checkout's world: its origin URL and what the HTTPS retry would do. A `git` shim on PATH
answers every `git push` from `FAKE_GIT_FIRST` (the first attempt, set by the input) or the world's
`second` file (the retry, told apart by its `pushInsteadOf` option) with a fixed stderr line and exit
status, so the model does not rest on git's own wording; every other git call runs the real git.
"""
import os
import shutil
import stat
import unittest

from modelcheck import ModelCase

GIT_SHIM = """#!/usr/bin/env python3
import os, sys, time
argv = sys.argv[1:]
if "push" not in argv:
    os.execv(%r, ["git"] + argv)
retry = any("pushInsteadOf" in a for a in argv)
mode = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "second")).read().strip() \\
    if retry else os.environ["FAKE_GIT_FIRST"]
print("fake git: " + " ".join(argv[2:]), file=sys.stderr, flush=True)
if mode == "hang":
    time.sleep(60)
status = int(mode)
if status == 1:
    print("error: failed to push some refs", file=sys.stderr)
elif status:
    print("fatal: fake git failed (status %%d)" %% status, file=sys.stderr)
sys.exit(status)
"""
HTTPS = "https://example.test/owner/repo.git"
WORLDS = {
    "scp-retry-ok": ("git@example.test:owner/repo.git", "0"),
    "scp-retry-rejected": ("git@example.test:owner/repo", "1"),
    "ssh-url-retry-down": ("ssh://git@example.test:2222/owner/repo.git", "128"),
    "no-https-form": (None, "0"),
}


class PushModel(ModelCase):
    MODEL = "push"
    with_state = False

    @property
    def bin(self):
        return os.path.join(self.s.root, "bin")

    def build(self, state):
        url, second = WORLDS[state]
        self.s.git("checkout", "-q", "-b", "topic")
        self.s.commit(self.s.code, "topic.txt", "one\n", "work")
        shim = os.path.join(self.bin, "git")
        with open(shim, "w") as f:
            f.write(GIT_SHIM % shutil.which("git"))
        os.chmod(shim, os.stat(shim).st_mode | stat.S_IXUSR)
        with open(os.path.join(self.bin, "second"), "w") as f:
            f.write(second)
        if url:
            self.s.git("remote", "set-url", "origin", url)

    def holds(self, state):
        url, second = WORLDS[state]
        with open(os.path.join(self.bin, "second")) as f:
            if f.read() != second:
                return False
        return self.s.git("config", "remote.origin.url") == (url or self.s.origin)

    def push(self, first, timeout=None, args=("-q", "topic")):
        env = {"FAKE_GIT_FIRST": first}
        if timeout:
            env["CODE_FACTORY_PUSH_TIMEOUT"] = timeout
        return [self.s.code, *args], {"env": env}

    def failing(self, env, *argv):
        return list(argv), {"env": {"FAKE_GIT_FIRST": "0", **env}}

    def state_scp_retry_ok(self):
        self.build("scp-retry-ok")

    def state_scp_retry_rejected(self):
        self.build("scp-retry-rejected")

    def state_ssh_url_retry_down(self):
        self.build("ssh-url-retry-down")

    def state_no_https_form(self):
        self.build("no-https-form")

    def is_scp_retry_ok(self):
        return self.holds("scp-retry-ok")

    def is_scp_retry_rejected(self):
        return self.holds("scp-retry-rejected")

    def is_ssh_url_retry_down(self):
        return self.holds("ssh-url-retry-down")

    def is_no_https_form(self):
        return self.holds("no-https-form")

    def input_push_ok(self):
        return self.push("0")

    def input_push_rejected(self):
        return self.push("1")

    def input_push_transport_fail(self):
        return self.push("128")

    def input_push_hang(self):
        return self.push("hang", "1")

    def input_push_killed(self):
        return self.push("137")

    def input_no_args(self):
        return self.failing({})

    def input_empty_dir(self):
        return self.failing({}, "")

    def input_missing_dir(self):
        return self.failing({}, os.path.join(self.s.root, "nowhere"), "topic")

    def input_zero_timeout(self):
        return self.failing({"CODE_FACTORY_PUSH_TIMEOUT": "0"}, self.s.code, "topic")

    def input_word_timeout(self):
        return self.failing({"CODE_FACTORY_PUSH_TIMEOUT": "soon"}, self.s.code, "topic")

    def input_newline_timeout(self):
        return self.failing({"CODE_FACTORY_PUSH_TIMEOUT": "5\n"}, self.s.code, "topic")

    def input_bad_timeout_missing_dir(self):
        return self.failing({"CODE_FACTORY_PUSH_TIMEOUT": "-3"}, os.path.join(self.s.root, "nowhere"), "topic")


if __name__ == "__main__":
    unittest.main()

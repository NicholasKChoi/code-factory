import json
import os
import subprocess
import sys
import unittest

from fixture import PLUGIN_ROOT, ScratchCase

SCRIPT = os.path.join(PLUGIN_ROOT, "scripts", "agent-phase.sh")
LOCK = os.path.join(PLUGIN_ROOT, "scripts", "lock.py")
OWNER = "drive-test-1"
PREFIX = "drive-loop pass 3 of 20"


def payload(**tool_input):
    return json.dumps({"tool_name": "Agent", "tool_input": tool_input})


class PhaseCase(ScratchCase):
    def lock(self, *args, owner=OWNER):
        return subprocess.run([sys.executable, LOCK, *args], env={**self.s.env, "CODE_FACTORY_LOCK_OWNER": owner},
                              capture_output=True, text=True, timeout=60)

    def setUp(self):
        super().setUp()
        self.assertEqual(self.lock("acquire", self.s.project, "drive-loop").returncode, 0)
        self.lock("phase", self.s.project, "before")

    def hook(self, stdin, **env):
        env = {"CODE_FACTORY_LOCK_OWNER": OWNER, "CODE_FACTORY_DRIVE_PROJECT": self.s.project,
               "CODE_FACTORY_DRIVE_PHASE": PREFIX, **env}
        done = subprocess.run(["bash", SCRIPT], input=stdin, env={**self.s.env, **env}, capture_output=True,
                              text=True, timeout=60)
        self.assertEqual((done.returncode, done.stdout), (0, ""), done.stderr)

    def phase(self):
        done = self.lock("status", self.s.project)
        return json.loads(done.stdout.splitlines()[0])["phase"]


class PhaseTest(PhaseCase):
    def test_phases(self):
        rows = [
            ("agent and description", payload(subagent_type="code-factory:implementer",
                                              description="Implement ENG-253", prompt="p"),
             PREFIX + ": implementer - Implement ENG-253"),
            ("no description", payload(subagent_type="review"), PREFIX + ": review"),
            ("blank description", payload(subagent_type="review", description="  "), PREFIX + ": review"),
            ("no agent", payload(description="Explore the code"), PREFIX + ": agent - Explore the code"),
            ("whitespace collapsed", payload(subagent_type="docs", description="a\n\tb   c"),
             PREFIX + ": docs - a b c"),
            ("long text cut", payload(subagent_type="docs", description="x" * 300),
             PREFIX + ": " + ("docs - " + "x" * 300)[:120]),
        ]
        for name, stdin, want in rows:
            with self.subTest(name):
                self.hook(stdin)
                self.assertEqual(self.phase(), want)

    def test_nothing_recorded(self):
        rows = [
            ("no project", payload(subagent_type="review"), {"CODE_FACTORY_DRIVE_PROJECT": ""}),
            ("no prefix", payload(subagent_type="review"), {"CODE_FACTORY_DRIVE_PHASE": ""}),
            ("not json", "not json", {}),
            ("no tool_input", json.dumps({"tool_name": "Agent"}), {}),
            ("tool_input not an object", json.dumps({"tool_input": "x"}), {}),
            ("another owner's lock", payload(subagent_type="review"), {"CODE_FACTORY_LOCK_OWNER": "someone"}),
        ]
        for name, stdin, env in rows:
            with self.subTest(name):
                self.hook(stdin, **env)
                self.assertEqual(self.phase(), "before")


if __name__ == "__main__":
    unittest.main()

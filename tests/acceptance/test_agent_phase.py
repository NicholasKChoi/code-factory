import json
import os
import shutil
import subprocess
import sys
import unittest

from fixture import PLUGIN_ROOT, ScratchCase

SCRIPT = os.path.join(PLUGIN_ROOT, "scripts", "agent-phase.py")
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

    def hook(self, stdin, script=SCRIPT, **env):
        env = {"CODE_FACTORY_LOCK_OWNER": OWNER, "CODE_FACTORY_DRIVE_PROJECT": self.s.project,
               "CODE_FACTORY_DRIVE_PHASE": PREFIX, **env}
        done = subprocess.run([sys.executable, script], input=stdin if isinstance(stdin, bytes) else stdin.encode(), env={**self.s.env, **env},
                              capture_output=True, timeout=60)
        self.assertEqual((done.returncode, done.stdout, done.stderr), (0, b"", b""))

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
            ("whitespace collapsed before the cut", payload(subagent_type="docs", description="a    " * 100),
             PREFIX + ": " + ("docs - " + " ".join(["a"] * 100))[:120]),
            ("nul dropped", payload(subagent_type="review", description="a\u0000b"), PREFIX + ": review - ab"),
            ("nul dropped after the cut", payload(subagent_type="docs", description="\u0000" * 10 + "x" * 300),
             PREFIX + ": docs - " + "x" * 103),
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
            ("no lock owner at all", payload(subagent_type="review"),
             {"CODE_FACTORY_LOCK_OWNER": "", "CLAUDE_CODE_SESSION_ID": ""}),
            ("nesting past the recursion limit", "[" * 100000, {}),
            ("a description stdout cannot print", payload(subagent_type="review", description="\udc80"),
             {"PYTHONIOENCODING": "utf-8:strict"}),
        ]
        for name, stdin, env in rows:
            with self.subTest(name):
                self.hook(stdin, **env)
                self.assertEqual(self.phase(), "before")

    def test_a_plugin_root_without_a_lock_script_exits_quietly(self):
        plugin = os.path.join(self.s.root, "plugin")
        os.makedirs(plugin)
        for name in ("agent-phase.py", "plugin.py"):
            shutil.copy(os.path.join(PLUGIN_ROOT, "scripts", name), plugin)
        self.hook(payload(subagent_type="review"), script=os.path.join(plugin, "agent-phase.py"))

    def test_the_lock_is_called_only_with_a_project_and_a_prefix(self):
        plugin = os.path.join(self.s.root, "plugin")
        os.makedirs(plugin)
        for name in ("agent-phase.py", "plugin.py"):
            shutil.copy(os.path.join(PLUGIN_ROOT, "scripts", name), plugin)
        with open(os.path.join(plugin, "lock.py"), "w") as f:
            f.write("import json, os, sys\n"
                    "open(sys.argv[0] + '.calls', 'a').write(json.dumps([sys.argv[1:], "
                    "os.environ.get('CODE_FACTORY_LOCK_OWNER')]) + '\\n')\n")
        script = os.path.join(plugin, "agent-phase.py")
        rows = [
            ("both set", {}, [[["phase", self.s.project, PREFIX + ": review"], OWNER]]),
            ("project of only whitespace", {"CODE_FACTORY_DRIVE_PROJECT": " "},
             [[["phase", " ", PREFIX + ": review"], OWNER]]),
            ("prefix of only whitespace", {"CODE_FACTORY_DRIVE_PHASE": " "},
             [[["phase", self.s.project, " : review"], OWNER]]),
            ("no project", {"CODE_FACTORY_DRIVE_PROJECT": ""}, []),
            ("no prefix", {"CODE_FACTORY_DRIVE_PHASE": ""}, []),
        ]
        for name, env, want in rows:
            with self.subTest(name):
                self.hook(payload(subagent_type="review"), script=script, **env)
                try:
                    with open(script.replace("agent-phase", "lock") + ".calls") as f:
                        got = [json.loads(line) for line in f]
                    os.remove(script.replace("agent-phase", "lock") + ".calls")
                except FileNotFoundError:
                    got = []
                self.assertEqual(got, want)

    def test_the_owner_reaches_the_lock(self):
        self.hook(payload(subagent_type="review"))
        self.assertEqual(self.phase(), PREFIX + ": review")


if __name__ == "__main__":
    unittest.main()

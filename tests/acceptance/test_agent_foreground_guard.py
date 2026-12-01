import json
import os
import subprocess
import unittest

from fixture import PLUGIN_ROOT, ScratchCase

SCRIPT = "scripts/agent-foreground-guard.sh"
AGENTS = ("implementer", "code-factory:implementer", "review", "code-factory:ticket", "general-purpose",
          "Explore")


def payload(agent="implementer", **flag):
    return json.dumps({"tool_name": "Agent", "tool_input": {"subagent_type": agent, "prompt": "p", **flag}})


class GuardCase(ScratchCase):
    with_state = False

    def guard(self, stdin):
        return subprocess.run(["bash", os.path.join(PLUGIN_ROOT, SCRIPT)], input=stdin, env=self.s.env,
                              cwd=self.s.code, capture_output=True, text=True, timeout=60)

    def assert_allowed(self, done):
        self.assertEqual((done.returncode, done.stdout), (0, ""), done.stderr)

    def assert_denied(self, done):
        self.assertEqual(done.returncode, 0, done.stderr)
        out = json.loads(done.stdout)["hookSpecificOutput"]
        self.assertEqual((out["hookEventName"], out["permissionDecision"]), ("PreToolUse", "deny"))
        return out["permissionDecisionReason"]


class DecisionTest(GuardCase):
    def test_background_and_unset_flag_are_denied_and_false_is_allowed(self):
        rows = {
            "true": (payload(run_in_background=True), True),
            "absent": (payload(), True),
            "null": (payload(run_in_background=None), True),
            "string false": (payload(run_in_background="false"), True),
            "false": (payload(run_in_background=False), False),
        }
        for name, (stdin, denied) in rows.items():
            with self.subTest(name):
                done = self.guard(stdin)
                if denied:
                    self.assertIn("run_in_background false", self.assert_denied(done))
                else:
                    self.assert_allowed(done)

    def test_decision_does_not_depend_on_subagent_type(self):
        for agent in AGENTS:
            for flag in ({"run_in_background": True}, {}):
                with self.subTest(agent=agent, flag=flag):
                    self.assert_denied(self.guard(payload(agent, **flag)))
            with self.subTest(agent=agent, flag=False):
                self.assert_allowed(self.guard(payload(agent, run_in_background=False)))

    def test_payload_without_subagent_type_is_still_denied(self):
        stdin = json.dumps({"tool_input": {"prompt": "p", "run_in_background": True}})
        self.assert_denied(self.guard(stdin))


class FailOpenTest(GuardCase):
    def test_bad_input_allows_the_launch(self):
        rows = {
            "empty stdin": "",
            "not json": "not json",
            "json array": "[]",
            "no tool_input": json.dumps({"tool_name": "Agent"}),
            "tool_input not an object": json.dumps({"tool_input": "x"}),
        }
        for name, stdin in rows.items():
            with self.subTest(name):
                self.assert_allowed(self.guard(stdin))


if __name__ == "__main__":
    unittest.main()

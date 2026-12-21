import json
import os
import subprocess
import time
import unittest

from fixture import PLUGIN_ROOT, ScratchCase
from test_pass_context import CAP, OLD_MARKER, sub_agent, top

SCRIPT = "scripts/agent-cap-guard.sh"
START_OF_UNIT = ("implementer", "review", "acceptance-test", "spec-gate", "designer", "planner", "docs",
                 "debugger")
ALWAYS_ALLOWED = ("ticket", "suite", "tech-lead", "babysitter", "rebase", "research", "discovery", "retro",
                  "general-purpose", "code-factory-x:implementer", "implementers", "Implementer")


def payload(agent):
    return json.dumps({"tool_name": "Agent", "tool_input": {"subagent_type": agent, "prompt": "p"}})


class GuardCase(ScratchCase):
    with_state = False

    def stream(self, *lines):
        path = os.path.join(self.s.root, "drive.out")
        with open(path, "w") as f:
            f.write("".join(line + "\n" for line in lines))
        with open(path + ".cap", "w") as f:
            f.write(OLD_MARKER)
        return path

    def marker(self, path):
        with open(path + ".cap") as f:
            return f.read()

    def guard(self, stdin, stream=None, cap=CAP, usage_cap=None):
        env = {}
        if usage_cap is not None:
            env["CODE_FACTORY_DRIVE_USAGE_CAP"] = usage_cap
        if stream is not None:
            env["CODE_FACTORY_DRIVE_STREAM"] = stream
        if cap is not None:
            env["CODE_FACTORY_DRIVE_CONTEXT_CAP"] = cap
        merged = {**self.s.env, **env}
        return subprocess.run(["bash", os.path.join(PLUGIN_ROOT, SCRIPT)], input=stdin, env=merged,
                              cwd=self.s.code, capture_output=True, text=True, timeout=60)

    def assert_allowed(self, done):
        self.assertEqual((done.returncode, done.stdout), (0, ""), done.stderr)

    def assert_denied(self, done):
        self.assertEqual(done.returncode, 0, done.stderr)
        out = json.loads(done.stdout)["hookSpecificOutput"]
        self.assertEqual((out["hookEventName"], out["permissionDecision"]), ("PreToolUse", "deny"))
        return out["permissionDecisionReason"]


class DecisionTest(GuardCase):
    def test_start_of_unit_agents_are_denied_over_the_cap(self):
        for agent in START_OF_UNIT:
            for name in (agent, "code-factory:" + agent):
                with self.subTest(name):
                    path = self.stream(top(130000))
                    reason = self.assert_denied(self.guard(payload(name), path))
                    self.assertIn("context cap", reason)
                    self.assertIn("cap: context 130000 of 120000", reason)
                    self.assertEqual(self.marker(path), "130000 120000\n")

    def test_other_agents_are_allowed_over_the_cap(self):
        path = self.stream(top(130000))
        for agent in ALWAYS_ALLOWED + tuple("code-factory:" + a for a in ALWAYS_ALLOWED[:8]):
            with self.subTest(agent):
                self.assert_allowed(self.guard(payload(agent), path))
        self.assertEqual(self.marker(path), OLD_MARKER)

    def test_context_at_the_cap_is_denied_and_below_is_allowed(self):
        self.assert_denied(self.guard(payload("implementer"), self.stream(top(120000))))
        self.assert_allowed(self.guard(payload("implementer"), self.stream(top(119999))))

    def test_cap_off_allows_every_agent(self):
        path = self.stream(top(130000))
        rows = {"cap 0": (path, "0"), "cap unset": (path, None), "stream unset": (None, CAP)}
        for name, (stream, cap) in rows.items():
            with self.subTest(name):
                self.assert_allowed(self.guard(payload("implementer"), stream, cap))
        self.assertEqual(self.marker(path), OLD_MARKER)

    def test_sub_agent_events_do_not_count(self):
        path = self.stream(top(50000), sub_agent(300000))
        self.assert_allowed(self.guard(payload("implementer"), path))


def usage(utilization):
    return json.dumps({"type": "rate_limit_event", "rate_limit_info": {"unifiedWindows": {
        "five_hour": {"utilization": utilization, "resetsAt": int(time.time()) + 3600}}}})


class UsageTest(GuardCase):
    def test_start_of_unit_agents_are_denied_at_the_usage_cap(self):
        path = self.stream(top(50000), usage(0.92))
        for agent in START_OF_UNIT:
            with self.subTest(agent):
                reason = self.assert_denied(self.guard(payload(agent), path))
                self.assertIn("usage cap", reason)
                self.assertIn("usage: five_hour 92% of 90%", reason)
        self.assertEqual(self.marker(path), OLD_MARKER)

    def test_other_agents_are_allowed_at_the_usage_cap(self):
        path = self.stream(usage(0.99))
        for agent in ALWAYS_ALLOWED:
            with self.subTest(agent):
                self.assert_allowed(self.guard(payload(agent), path))

    def test_below_the_cap_or_off_is_allowed(self):
        rows = {"below": (0.89, None), "cap raised": (0.92, "0.95"), "off": (1, "off"), "bad cap": (1, "x")}
        for name, (utilization, cap) in rows.items():
            with self.subTest(name):
                self.assert_allowed(self.guard(payload("implementer"), self.stream(usage(utilization)),
                                               usage_cap=cap))


class FailOpenTest(GuardCase):
    def test_bad_input_allows_the_launch(self):
        path = self.stream(top(130000))
        rows = {
            "empty stdin": "",
            "not json": "not json",
            "json array": "[]",
            "no tool_input": json.dumps({"tool_name": "Agent"}),
            "tool_input not an object": json.dumps({"tool_input": "x"}),
            "no subagent_type": json.dumps({"tool_input": {"prompt": "p"}}),
        }
        for name, stdin in rows.items():
            with self.subTest(name):
                self.assert_allowed(self.guard(stdin, path))

    def test_unreadable_stream_allows_the_launch(self):
        self.assert_allowed(self.guard(payload("implementer"), os.path.join(self.s.root, "missing.out")))

    def test_invalid_cap_allows_the_launch(self):
        path = self.stream(top(130000))
        for cap in ("abc", "-1", "1.5"):
            with self.subTest(cap):
                self.assert_allowed(self.guard(payload("implementer"), path, cap))


if __name__ == "__main__":
    unittest.main()

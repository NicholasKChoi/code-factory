"""State-machine model of scripts/agent-cap-guard (tests/acceptance/models/agent-cap-guard.json).

A state is the world around one stream path: the stream file's events (or that it is missing) and the
`.cap` marker beside it. Builders and predicates come from the WORLDS table, so each predicate compares the
whole stream file and marker. An input is a stdin payload plus the env the hook runs under.
"""
import json
import os
import unittest

from fixture import PLUGIN_ROOT
from modelcheck import ModelCase
from test_agent_cap_guard import START_OF_UNIT, payload, usage
from test_pass_context import CAP, OLD_MARKER, top

STREAM = "drive.out"
MARKED = "130000 " + CAP + "\n"
MISSING = "missing"

# state id -> (stream lines or MISSING, marker text or MISSING)
WORLDS = {
    "quiet": ([top(50000)], OLD_MARKER),
    "usage-over": ([top(50000), usage(0.92)], OLD_MARKER),
    "context-over": ([top(130000)], OLD_MARKER),
    "context-marked": ([top(130000)], MARKED),
    "both-over": ([top(130000), usage(0.92)], OLD_MARKER),
    "both-marked": ([top(130000), usage(0.92)], MARKED),
    "missing": (MISSING, MISSING),
}
# input id suffix -> a subagent_type outside the start-of-unit set
OUTSIDE = {"ticket": "ticket", "suite": "suite", "tech-lead": "tech-lead", "general-purpose": "general-purpose",
           "plural": "implementers", "capitalized": "Implementer", "other-prefix": "code-factory-x:implementer"}
RAW = {
    "empty-stdin": "",
    "not-json": "not json",
    "json-array": "[]",
    "no-tool-input": json.dumps({"tool_name": "Agent"}),
    "tool-input-not-object": json.dumps({"tool_input": "x"}),
    "no-subagent-type": json.dumps({"tool_input": {"prompt": "p"}}),
    "subagent-type-number": json.dumps({"tool_input": {"subagent_type": 5}}),
    "subagent-type-list": json.dumps({"tool_input": {"subagent_type": ["implementer"]}}),
}
# input id -> overrides of the implementer launch's env: a stream (None unset), usage cap, context cap
ENVS = {
    "stream-empty": {"stream": ""},
    "stream-unset": {"stream": None},
    "usage-cap-invalid": {"usage": "x"},
    "usage-cap-off": {"usage": "off"},
    "usage-cap-raised": {"usage": "0.95"},
    "context-cap-unset": {"cap": None},
    "context-cap-invalid": {"cap": "abc"},
}


def method(kind, ident):
    return f"{kind}_{ident.replace('-', '_')}"


class World:
    @property
    def stream_path(self):
        return os.path.join(self.s.root, STREAM)

    def put(self, path, content):
        if content != MISSING:
            with open(path, "w") as f:
                f.write(content if isinstance(content, str) else "".join(line + "\n" for line in content))

    def holds(self, path, expected):
        if expected == MISSING:
            return not os.path.lexists(path)
        if not os.path.isfile(path):
            return False
        with open(path) as f:
            return f.read() == (expected if isinstance(expected, str) else "".join(l + "\n" for l in expected))

    def launch(self, stdin, stream="set", usage=None, cap=CAP):
        env = {}
        if stream is not None:
            env["CODE_FACTORY_DRIVE_STREAM"] = self.stream_path if stream == "set" else stream
        if usage is not None:
            env["CODE_FACTORY_DRIVE_USAGE_CAP"] = usage
        if cap is not None:
            env["CODE_FACTORY_DRIVE_CONTEXT_CAP"] = cap
        return [], {"env": env, "stdin": stdin}


def builder(world):
    def build(self):
        self.put(self.stream_path, world[0])
        self.put(self.stream_path + ".cap", world[1])
    return build


def predicate(world):
    def check(self):
        return self.holds(self.stream_path, world[0]) and self.holds(self.stream_path + ".cap", world[1])
    return check


def agent_input(name, **env):
    return lambda self: self.launch(payload(name), **env)


for _state, _world in WORLDS.items():
    setattr(World, method("state", _state), builder(_world))
    setattr(World, method("is", _state), predicate(_world))
for _agent in START_OF_UNIT:
    setattr(World, method("input", "agent-" + _agent), agent_input(_agent))
    setattr(World, method("input", "prefixed-" + _agent), agent_input("code-factory:" + _agent))
for _id, _agent in OUTSIDE.items():
    setattr(World, method("input", "outside-" + _id), agent_input(_agent))
for _name, _stdin in RAW.items():
    setattr(World, method("input", _name), lambda self, s=_stdin: self.launch(s))
for _name, _env in ENVS.items():
    setattr(World, method("input", _name), agent_input("implementer", **_env))


class AgentCapGuardModel(World, ModelCase):
    MODEL = "agent-cap-guard"
    with_state = False


class ModelOriginTest(unittest.TestCase):
    def test_the_live_agent_cap_guard_sh_is_gone(self):
        self.assertFalse(os.path.exists(os.path.join(PLUGIN_ROOT, "scripts", "agent-cap-guard.sh")))


if __name__ == "__main__":
    unittest.main()

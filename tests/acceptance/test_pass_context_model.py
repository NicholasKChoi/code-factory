"""State-machine model of scripts/pass-context (tests/acceptance/models/pass-context.json).

A state is the world around one stream path: what the stream file holds (or that it is missing or a
directory) and what sits at the marker path next to it. Builders and predicates are generated from the
WORLDS table, so each predicate compares the whole file and the marker, not only what the builder wrote.
"""
import json
import os
import unittest

from fixture import PLUGIN_ROOT
from modelcheck import ModelCase
from test_pass_context import CAP, OLD_MARKER, sub_agent, top

STREAM = "drive.out"
MARKED = "{} " + CAP + "\n"
MISSING, DIRECTORY = "missing", "directory"
INIT = json.dumps({"type": "system", "subtype": "init"})
USER = json.dumps({"type": "user", "message": {"usage": {"input_tokens": 9}}})
BOOLEANS = json.dumps({"type": "assistant", "parent_tool_use_id": None, "message": {"usage": {
    "input_tokens": True, "cache_creation_input_tokens": False, "cache_read_input_tokens": 7}}})
NO_USAGE = json.dumps({"type": "assistant", "parent_tool_use_id": None, "message": {"content": []}})

# state id -> (stream lines or MISSING or DIRECTORY, marker: text, DIRECTORY, or MISSING)
WORLDS = {
    "under": ([top(119999)], OLD_MARKER),
    "at-cap": ([top(120000)], OLD_MARKER),
    "at-cap-marked": ([top(120000)], MARKED.format(120000)),
    "above": ([top(130000)], OLD_MARKER),
    "above-marked": ([top(130000)], MARKED.format(130000)),
    "marker-dir": ([top(130000)], DIRECTORY),
    "missing": (MISSING, MISSING),
    "unreadable": (DIRECTORY, MISSING),
    "last-wins": ([top(200000), top(50000), sub_agent(300000)], OLD_MARKER),
    "skipped-lines": ([top(100000), sub_agent(130000), USER, "not json"], OLD_MARKER),
    "no-event": ([INIT, sub_agent(500000)], OLD_MARKER),
    "no-usage": ([top(130000), NO_USAGE], OLD_MARKER),
    "bool-usage": ([top(130000), BOOLEANS], OLD_MARKER),
}
BAD_CAPS = {"negative": "-1", "text": "abc", "decimal": "1.5", "newline": CAP + "\n",
            "non-ascii": "١٢٠٠٠٠"}


def method(kind, ident):
    return f"{kind}_{ident.replace('-', '_')}"


class World:
    @property
    def stream_path(self):
        return os.path.join(self.s.root, STREAM)

    def put(self, path, content):
        if content == DIRECTORY:
            os.mkdir(path)
        elif content != MISSING:
            with open(path, "w") as f:
                f.write(content if isinstance(content, str) else "".join(line + "\n" for line in content))

    def holds(self, path, expected):
        if expected == MISSING:
            return not os.path.lexists(path)
        if expected == DIRECTORY:
            return os.path.isdir(path)
        if not os.path.isfile(path):
            return False
        with open(path) as f:
            return f.read() == (expected if isinstance(expected, str) else "".join(l + "\n" for l in expected))

    def argv_env(self, argv, stream="set", cap=CAP):
        env = {}
        if stream is not None:
            env["CODE_FACTORY_DRIVE_STREAM"] = self.stream_path if stream == "set" else stream
        if cap is not None:
            env["CODE_FACTORY_DRIVE_CONTEXT_CAP"] = cap
        return argv, {"env": env}


def builder(world):
    def build(self):
        self.put(self.stream_path, world[0])
        self.put(self.stream_path + ".cap", world[1])
    return build


def predicate(world):
    def check(self):
        return self.holds(self.stream_path, world[0]) and self.holds(self.stream_path + ".cap", world[1])
    return check


def argv_input(argv, **kwargs):
    return lambda self: self.argv_env(list(argv), **kwargs)


for _state, _world in WORLDS.items():
    setattr(World, method("state", _state), builder(_world))
    setattr(World, method("is", _state), predicate(_world))

_INPUTS = {
    "check": (("check", "gate"), {}),
    "stream-unset": (("check", "gate"), {"stream": None}),
    "stream-empty": (("check", "gate"), {"stream": ""}),
    "cap-unset": (("check", "gate"), {"cap": None}),
    "cap-empty": (("check", "gate"), {"cap": ""}),
    "cap-0": (("check", "gate"), {"cap": "0"}),
    "cap-00": (("check", "gate"), {"cap": "00"}),
    "cap-text-stream-empty": (("check", "gate"), {"cap": "abc", "stream": ""}),
    "no-args": ((), {}),
    "wrong-verb": (("status", "gate"), {}),
    "no-unit": (("check",), {}),
    "unknown-unit": (("check", "discovery"), {}),
    "extra-arg": (("check", "gate", "gate"), {}),
}
for _name, (_argv, _kwargs) in _INPUTS.items():
    setattr(World, method("input", _name), argv_input(_argv, **_kwargs))
for _name, _cap in BAD_CAPS.items():
    setattr(World, method("input", "cap-" + _name), argv_input(("check", "gate"), cap=_cap))


class PassContextModel(World, ModelCase):
    MODEL = "pass-context"
    with_state = False


class ModelOriginTest(unittest.TestCase):
    def test_the_live_pass_context_sh_is_gone(self):
        self.assertFalse(os.path.exists(os.path.join(PLUGIN_ROOT, "scripts", "pass-context.sh")))


if __name__ == "__main__":
    unittest.main()

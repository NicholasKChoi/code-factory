"""State-machine model of scripts/agent-phase (tests/acceptance/models/agent-phase.json).

A state is the manager lock of the project: absent, held by another owner, held by the hook's owner with
the phase `before`, or held by the hook's owner with the phase one recorded input leaves. The lock is
written as JSON directly, so a builder never runs either impl, and the phase is read from the file.
In every state the hook's owner also holds a lock on the code repo, the directory the hook runs in, with
the phase `before`: an empty project directory resolves to that directory, so a call made with one
changes that lock and leaves its state.
A world with any other file in the state dir, or a phase no state names, classifies as no state.
"""
import glob
import hashlib
import json
import os
import time
import unittest

from modelcheck import ModelCase

OWNER = "loop-1"
PREFIX = "drive-loop pass 3 of 20"
UPDATED = "2026-01-01T00:00:00+0000"
RECORDED = {
    PREFIX + ": review": "rec-review",
    PREFIX + ": implementer - Implement it": "rec-implementer",
    PREFIX + ": agent": "rec-agent",
    PREFIX + ": agent - Explore the code": "rec-agent-explore",
    PREFIX + ": docs - a b c": "rec-collapsed",
    PREFIX + ": " + ("docs - " + "x" * 300)[:120]: "rec-cut",
}


def lock_path(state, directory):
    key = hashlib.sha1(os.path.realpath(directory).encode()).hexdigest()[:16]
    return os.path.join(state, "manager-%s.json" % key)


def payload(**tool_input):
    return json.dumps({"tool_name": "Agent", "tool_input": tool_input})


class RecordedStates:
    """`state_<id>` and `is_<id>` for each state a recorded phase leaves."""

    def state_recorded(self, state):
        phase = next(p for p, name in RECORDED.items() if name == state)
        self.build(OWNER, phase)


for _state in RECORDED.values():
    setattr(RecordedStates, "state_" + _state.replace("-", "_"),
            lambda self, state=_state: self.state_recorded(state))
    setattr(RecordedStates, "is_" + _state.replace("-", "_"),
            lambda self, state=_state: self.classify() == state)


class AgentPhaseModel(RecordedStates, ModelCase):
    MODEL = "agent-phase"
    with_state = False

    @property
    def state(self):
        return os.path.join(self.s.root, "state", "code-factory")

    def lock_file(self, directory=None):
        return lock_path(self.state, directory or self.s.project)

    def write_lock(self, directory, owner, phase):
        epoch = int(time.time())
        project = os.path.realpath(directory)
        lock = dict(project=project, slug=os.path.basename(project), repo=self.s.code, owner=owner,
                    kind="drive", session=owner, mode="drive", phase=phase, started=UPDATED, updated=UPDATED,
                    renewedEpoch=epoch, updatedEpoch=epoch)
        with open(self.lock_file(directory), "w") as f:
            json.dump(lock, f)

    def build(self, owner=None, phase="before"):
        os.makedirs(self.s.project)
        os.makedirs(self.state, exist_ok=True)
        self.write_lock(self.s.code, OWNER, "before")
        if owner:
            self.write_lock(self.s.project, owner, phase)

    def classify(self):
        known = {self.lock_file(), self.lock_file(self.s.code), os.path.join(self.state, "manager.mutex")}
        if not set(glob.glob(os.path.join(self.state, "*"))) <= known:
            return None
        try:
            with open(self.lock_file(self.s.code)) as f:
                code_lock = json.load(f)
        except FileNotFoundError:
            return None
        if (code_lock["owner"], code_lock["phase"]) != (OWNER, "before"):
            return None
        try:
            with open(self.lock_file()) as f:
                lock = json.load(f)
        except FileNotFoundError:
            return "free"
        if lock["owner"] == "bob":
            return "held-other" if lock["phase"] == "before" else None
        if lock["owner"] != OWNER:
            return None
        return "held-self" if lock["phase"] == "before" else RECORDED.get(lock["phase"])

    def state_free(self):
        self.build()

    def state_held_other(self):
        self.build("bob")

    def state_held_self(self):
        self.build(OWNER)

    def is_free(self):
        return self.classify() == "free"

    def is_held_other(self):
        return self.classify() == "held-other"

    def is_held_self(self):
        return self.classify() == "held-self"

    def hook(self, stdin, **env):
        env = {"CODE_FACTORY_LOCK_OWNER": OWNER, "CODE_FACTORY_DRIVE_PROJECT": self.s.project,
               "CODE_FACTORY_DRIVE_PHASE": PREFIX, **env}
        return [], {"env": env, "stdin": stdin}

    def input_agent_prefixed_description(self):
        return self.hook(payload(subagent_type="code-factory:implementer", description="Implement it", prompt="p"))

    def input_agent_only(self):
        return self.hook(payload(subagent_type="review"))

    def input_agent_prefixed(self):
        return self.hook(payload(subagent_type="code-factory:review"))

    def input_agent_missing(self):
        return self.hook(payload(description="Explore the code"))

    def input_agent_not_string(self):
        return self.hook(payload(subagent_type=5))

    def input_agent_blank(self):
        return self.hook(payload(subagent_type="  "))

    def input_description_blank(self):
        return self.hook(payload(subagent_type="review", description="  "))

    def input_description_not_string(self):
        return self.hook(payload(subagent_type="review", description=5))

    def input_whitespace_collapsed(self):
        return self.hook(payload(subagent_type="docs", description="a\n\tb   c"))

    def input_text_cut(self):
        return self.hook(payload(subagent_type="docs", description="x" * 300))

    def input_project_empty(self):
        return self.hook(payload(subagent_type="review"), CODE_FACTORY_DRIVE_PROJECT="")

    def input_prefix_empty(self):
        return self.hook(payload(subagent_type="review"), CODE_FACTORY_DRIVE_PHASE="")

    def input_owner_empty(self):
        return self.hook(payload(subagent_type="review"), CODE_FACTORY_LOCK_OWNER="")

    def input_owner_other(self):
        return self.hook(payload(subagent_type="review"), CODE_FACTORY_LOCK_OWNER="carol")

    def input_empty_stdin(self):
        return self.hook("")

    def input_not_json(self):
        return self.hook("not json")

    def input_deep_nesting(self):
        return self.hook("[" * 100000)

    def input_json_array(self):
        return self.hook("[]")

    def input_no_tool_input(self):
        return self.hook(json.dumps({"tool_name": "Agent"}))

    def input_tool_input_not_object(self):
        return self.hook(json.dumps({"tool_input": "x"}))



if __name__ == "__main__":
    unittest.main()

"""State-machine model of scripts/agent-foreground-guard (tests/acceptance/models/agent-foreground-guard.json).

The hook keeps no state, so the one state is trivially the world it runs in; each input is a stdin payload.
"""
import json
import unittest

from modelcheck import ModelCase


def agent(**flag):
    return json.dumps({"tool_name": "Agent", "tool_input": {"subagent_type": "implementer", "prompt": "p", **flag}})


class AgentForegroundGuardModel(ModelCase):
    MODEL = "agent-foreground-guard"
    with_state = False

    def state_hook(self):
        pass

    def is_hook(self):
        return True

    def input_flag_false(self):
        return [], {"stdin": agent(run_in_background=False)}

    def input_flag_true(self):
        return [], {"stdin": agent(run_in_background=True)}

    def input_flag_absent(self):
        return [], {"stdin": agent()}

    def input_flag_null(self):
        return [], {"stdin": agent(run_in_background=None)}

    def input_flag_string_false(self):
        return [], {"stdin": agent(run_in_background="false")}

    def input_empty_stdin(self):
        return [], {"stdin": ""}

    def input_not_json(self):
        return [], {"stdin": "not json"}

    def input_json_array(self):
        return [], {"stdin": "[]"}

    def input_no_tool_input(self):
        return [], {"stdin": json.dumps({"tool_name": "Agent"})}

    def input_tool_input_not_object(self):
        return [], {"stdin": json.dumps({"tool_input": "x"})}


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""A Claude Code PreToolUse hook command for the `Agent` tool: denies a launch that is not explicitly
a foreground launch. drive-loop.sh registers it for every pass session, because `claude -p` ends the
session when the pass ends its turn and kills an agent still running in the background about 10
minutes later, losing its work.
Usage: agent-foreground-guard.py   (the hook JSON on stdin)
Stdin: the hook payload; only tool_input.run_in_background is read. A launch is allowed only when it
  is the boolean false. true, absent, null, or any other value is denied, since an Agent call that
  leaves the flag unset can still start in the background.
Applies to every subagent_type, unlike agent-cap-guard.py: a background agent of any type outlives
  the pass.
Stdout: on a denied launch, one JSON line, a PreToolUse decision with permissionDecision deny whose
  reason tells the model to relaunch the same agent with run_in_background false, agents that may
  run in parallel together in one message. Otherwise nothing.
Exit: always 0. Empty or non-JSON stdin, or a payload without a tool_input object, allows the
  launch, so a broken hook never blocks a pass.
"""
import json
import sys

REASON = ("A drive pass launches every agent in the foreground: `claude -p` kills an agent still "
          "running in the background when the pass ends. Launch the same agent again with "
          "run_in_background false, and launch agents that may run in parallel together in one message.")


def main():
    try:
        tool_input = json.load(sys.stdin)["tool_input"]
    except (ValueError, KeyError, TypeError, UnicodeDecodeError):
        return
    if not isinstance(tool_input, dict) or tool_input.get("run_in_background") is False:
        return
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                             "permissionDecisionReason": REASON}}))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)

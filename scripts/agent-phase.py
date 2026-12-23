#!/usr/bin/env python3
"""A Claude Code PreToolUse hook command for the `Agent` tool: records the agent a drive-loop pass is
launching as the manager lock's phase, so `lock.py status` (and the managers listing) shows what a
pass is doing without the manager calling `lock.py phase` itself. drive-loop.sh registers it for
every session it starts.
Usage: agent-phase.py   (the hook JSON on stdin)
Stdin: the hook payload; only tool_input.subagent_type and tool_input.description are read.
Env: CODE_FACTORY_DRIVE_PROJECT (the project dir), CODE_FACTORY_DRIVE_PHASE (the phase prefix, e.g.
  `drive-loop pass 6 of 20`), and CODE_FACTORY_LOCK_OWNER, which lock.py reads as the holder.
Phase: `<prefix>: <agent>` plus ` - <description>` when the description is a non-empty string;
  <agent> is subagent_type without a `code-factory:` prefix, `agent` when it is missing or not a
  string. Runs of whitespace become one space, and the text after the prefix is cut to 120
  characters.
Stdout: nothing. Exit: always 0, so the hook never blocks or changes a launch. It does nothing when
  either env var is empty or stdin is not the hook JSON, and ignores a `lock.py phase` failure (a
  lock this owner does not hold).
"""
import json
import os
import subprocess
import sys

import plugin


def phase_text():
    tool_input = json.load(sys.stdin)["tool_input"]
    name = tool_input.get("subagent_type")
    name = name.removeprefix("code-factory:") if isinstance(name, str) and name.strip() else "agent"
    text = name
    description = tool_input.get("description")
    if isinstance(description, str) and description.strip():
        text += " - " + description
    text = " ".join(text.split())[:120]
    text = text.replace("\0", "")
    # Text the stdout encoding rejects (a lone surrogate) records no phase.
    text.encode(sys.stdout.encoding or "utf-8", sys.stdout.errors or "strict")
    return text


def main():
    project = os.environ.get("CODE_FACTORY_DRIVE_PROJECT", "")
    prefix = os.environ.get("CODE_FACTORY_DRIVE_PHASE", "")
    if not project or not prefix:
        return
    what = phase_text()
    subprocess.run(plugin.script_cmd("lock", "phase", project, "%s: %s" % (prefix, what)),
                   stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


if __name__ == "__main__":
    # Any failure, a payload that is not the hook JSON included, ends the script quietly: a hook never blocks a launch.
    try:
        main()
    except Exception:
        pass
    sys.exit(0)

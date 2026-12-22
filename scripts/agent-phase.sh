#!/usr/bin/env bash
# A Claude Code PreToolUse hook command for the `Agent` tool: records the agent a drive-loop pass is
# launching as the manager lock's phase, so `lock.py status` (and the managers listing) shows what a
# pass is doing without the manager calling `lock.py phase` itself. drive-loop.sh registers it for
# every session it starts.
# Usage: agent-phase.sh   (the hook JSON on stdin)
# Stdin: the hook payload; only tool_input.subagent_type and tool_input.description are read.
# Env: CODE_FACTORY_DRIVE_PROJECT (the project dir), CODE_FACTORY_DRIVE_PHASE (the phase prefix, e.g.
#   `drive-loop pass 6 of 20`), and CODE_FACTORY_LOCK_OWNER, which lock.py reads as the holder.
# Phase: `<prefix>: <agent>` plus ` - <description>` when the description is a non-empty string;
#   <agent> is subagent_type without a `code-factory:` prefix, `agent` when it is missing or not a
#   string. Runs of whitespace become one space, and the text after the prefix is cut to 120
#   characters.
# Stdout: nothing. Exit: always 0, so the hook never blocks or changes a launch. It does nothing when
#   either env var is empty or stdin is not the hook JSON, and ignores a `lock.py phase` failure (a
#   lock this owner does not hold).
set -uo pipefail

here=$(dirname "${BASH_SOURCE[0]}")
project=${CODE_FACTORY_DRIVE_PROJECT:-}
prefix=${CODE_FACTORY_DRIVE_PHASE:-}
[[ -n $project && -n $prefix ]] || exit 0

what=$(python3 -c '
import json, sys
try:
    tool_input = json.load(sys.stdin)["tool_input"]
except (ValueError, KeyError, TypeError):
    sys.exit(1)
if not isinstance(tool_input, dict):
    sys.exit(1)
name = tool_input.get("subagent_type")
name = name.removeprefix("code-factory:") if isinstance(name, str) and name.strip() else "agent"
text = name
description = tool_input.get("description")
if isinstance(description, str) and description.strip():
    text += " - " + description
print(" ".join(text.split())[:120])
' 2>/dev/null) || exit 0

python3 "$here/lock.py" phase "$project" "$prefix: $what" >/dev/null 2>&1 || true
exit 0

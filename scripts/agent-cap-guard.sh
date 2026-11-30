#!/usr/bin/env bash
# A Claude Code PreToolUse hook command for the `Agent` tool: denies the launch of an agent that starts
# a new unit of work once the drive-loop pass's context is over its cap. drive-loop.sh registers it
# for every pass session, so an over-cap launch of an agent it denies (below) does not rest on the
# manager remembering the Context cap checkpoints.
# Usage: agent-cap-guard.sh   (the hook JSON on stdin)
# Stdin: the hook payload; only tool_input.subagent_type is read.
# Agents denied over the cap, with or without the `code-factory:` prefix: implementer, review,
#   acceptance-test, spec-gate, designer, planner, docs, debugger. The rule that picks them: every
#   launch of the agent, when denied and the pass ended, leaves state a later pass resumes (a graph
#   row's status, an RCA's investigating or waiting Status, an answered board item deleted only after
#   its routing, the milestone step record). The hook sees only subagent_type, so it denies wherever
#   the launch falls, including a point where the manager makes no check (between an agent's return
#   and its routing). Every other subagent_type is allowed, so a Batch gate that began under the cap
#   finishes.
#   Deliberately not enforced: ticket launches (the debug CONFIRMED launch routes a debugger return
#   after the RCA Status is `confirmed`, and a pass ended there strands that RCA, so ticket rests on
#   the manager's `check ticket-stage`), the `batch-gate` and `babysit` first launches (suite,
#   tech-lead, babysitter), and anything a skill launches.
# The measurement is `pass-context.sh check gate`, with this process's env (CODE_FACTORY_DRIVE_STREAM,
#   CODE_FACTORY_DRIVE_CONTEXT_CAP); its over result also writes the stream's `.cap` marker.
# Stdout: on over, one JSON line, a PreToolUse decision with permissionDecision deny whose reason
#   tells the manager to launch nothing more, log `cap: context <tokens> of <cap>`, and end with the
#   terminal condition context cap. Otherwise nothing.
# Exit: always 0. Anything but an over result (ok, off, a pass-context.sh error, unparseable stdin, a
#   missing field) allows the launch, so a broken hook never blocks a pass.
set -uo pipefail

here=$(dirname "${BASH_SOURCE[0]}")

agent=$(python3 -c '
import json, sys
try:
    name = json.load(sys.stdin)["tool_input"]["subagent_type"]
except (ValueError, KeyError, TypeError):
    sys.exit(0)
if isinstance(name, str):
    print(name.removeprefix("code-factory:"))
' 2>/dev/null) || exit 0

case $agent in
  implementer | review | acceptance-test | spec-gate | designer | planner | docs | debugger) ;;
  *) exit 0 ;;
esac

out=$(bash "$here/pass-context.sh" check gate 2>/dev/null) && exit 0
[[ $out == over\ * ]] || exit 0
read -r _ tokens cap <<< "$out"

python3 -c '
import json, sys
tokens, cap = sys.argv[1:3]
reason = ("The pass context is %s tokens, over the cap of %s. Launch nothing more: log `cap: context "
          "%s of %s`, then end through the Final summary with the terminal condition context cap, "
          "every row keeping its current status for the next pass to resume."
          % (tokens, cap, tokens, cap))
print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                         "permissionDecisionReason": reason}}))
' "$tokens" "$cap"
exit 0

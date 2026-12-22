#!/usr/bin/env bash
# A Claude Code PreToolUse hook command for the `Agent` tool: denies the launch of an agent that starts
# a new unit of work once the drive-loop pass's plan usage is at its usage cap or its context is over
# its context cap. drive-loop.sh registers it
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
# Usage first: `usage-cap.py <CODE_FACTORY_DRIVE_STREAM>` (its cap from CODE_FACTORY_DRIVE_USAGE_CAP,
#   default 0.9; skipped when the stream env is empty). Its over result denies with a reason that tells
#   the manager to launch nothing more, log `usage: <window> <pct>% of <cap>%`, and end with the
#   terminal condition usage cap; drive-loop.sh then waits for the window's reset before the next pass.
# Then context: `pass-context.py check gate`, with this process's env (CODE_FACTORY_DRIVE_STREAM,
#   CODE_FACTORY_DRIVE_CONTEXT_CAP); its over result also writes the stream's `.cap` marker, and denies
#   with a reason that tells the manager to launch nothing more, log `cap: context <tokens> of <cap>`,
#   and end with the terminal condition context cap.
# Stdout: on a denial, one JSON line, a PreToolUse decision with permissionDecision deny and the reason
#   above. Otherwise nothing.
# Exit: always 0. Anything but an over result (ok, off, a usage-cap.py or pass-context.py error,
#   unparseable stdin, a missing field) allows the launch, so a broken hook never blocks a pass.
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

deny() {
  python3 -c '
import json, sys
print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                         "permissionDecisionReason": sys.argv[1]}}))
' "$1"
  exit 0
}

if [[ -n ${CODE_FACTORY_DRIVE_STREAM:-} ]]; then
  usage=$(python3 "$here/usage-cap.py" "$CODE_FACTORY_DRIVE_STREAM" 2>/dev/null)
  if [[ $? == 1 && $usage == over\ * ]]; then
    read -r _ window pct _ cap_pct <<< "$usage"
    deny "Plan usage is at ${pct}% of the ${window} window, at or over the drive's usage cap of ${cap_pct}%. Launch nothing more: log \`usage: ${window} ${pct}% of ${cap_pct}%\`, then end through the Final summary with the terminal condition usage cap, every row keeping its current status for the next pass to resume after the window resets."
  fi
fi

out=$(python3 "$here/pass-context.py" check gate 2>/dev/null) && exit 0
[[ $out == over\ * ]] || exit 0
read -r _ tokens cap <<< "$out"
deny "The pass context is $tokens tokens, over the cap of $cap. Launch nothing more: log \`cap: context $tokens of $cap\`, then end through the Final summary with the terminal condition context cap, every row keeping its current status for the next pass to resume."


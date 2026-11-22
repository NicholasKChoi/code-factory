#!/usr/bin/env bash
# Runs manager passes (`drive once`: the next stage of whichever pipeline has work, stopping at its
# terminal stages) as fresh headless sessions until a pass changes nothing, one loop per project at a time.
# Each pass reads its state from the files, so no conversation carries over.
# Usage: drive-loop.sh [--from-answer] [--lean] <PROJECT_DIR>
#   --from-answer  started by the question bot: wait CODE_FACTORY_DRIVE_DEBOUNCE seconds (default
#                  60) so answers sent together share a pass; if a loop is already running, ask it
#                  for one more pass instead.
#   --lean         run each pass as `drive once lean` (manage.md, Lean: only low-risk tickets, only
#                  steps on sonnet or haiku), and take its forced picks from `next.sh lean`.
# Env: CODE_FACTORY_DRIVE_MODEL (default sonnet), CODE_FACTORY_DRIVE_MAX (default 20 passes),
#      CODE_FACTORY_DRIVE_RETRY_WAIT (default 60 seconds before retrying a failed pass),
#      CODE_FACTORY_DRIVE_LIMIT_WAIT (default 21600: longest wait for a usage-limit reset),
#      CLAUDE_BIN (default claude). Each pass is logged to <PROJECT_DIR>/reports/drive-<time>.md
#      with its cost and the running total of pass costs (USD, 4 decimal places at most); the log
#      ends with the loop total.
# When code-factory is not an installed plugin, each pass loads this script's own plugin with
# --plugin-dir. Each pass runs with --strict-mcp-config (no MCP servers) and with every other enabled
# plugin disabled through --settings, so their tool lists are not re-read on every call. A failed pass (CLI error, error result, or manage command not loaded) never counts as
# a pass that changed nothing: it is retried once, and the loop stops with exit 1 on a second failure
# in a row, or at once when the plugin did not load. Each pass runs with CODE_FACTORY_DRIVE_PASS=1,
# so its own lock release leaves the loop's lock in place. Before each pass the loop runs
# next.sh; a pass that changes nothing while next.sh reported a `forced: yes` pick skipped visible
# work, so it is rerun once, and a second such pass stops the loop with exit 1. A pass whose stream
# shows an agent launched in the background with no completion notification by its result event gets
# an `issue:` line in the log; when the pass succeeded it also counts as a pass that changed something,
# so the next pass runs at once (within the pass cap). An answer queued after the last pass
# (while the loop was ending) starts the loop again. A `pick: wait` from next.sh (nothing can move
# until the owner answers) ends the loop before the pass, with no claude session started.
# A live yield request (`lock.sh yield-requested`: an interactive `lock.sh acquire --wait` is waiting
# for this loop's lock) ends the loop before its next pass, or before its first, with exit 0; the
# running pass and any retry or usage-limit sleep finish first, and the loop does not restart for a
# queued answer, which stays queued for the next start.
set -euo pipefail

from_answer=false
lean=""
while [[ ${1:-} == --* ]]; do
  case $1 in
    --from-answer) from_answer=true ;;
    --lean) lean=lean ;;
    *) echo "drive-loop.sh: unknown option: $1" >&2; exit 2 ;;
  esac
  shift
done
project=$(realpath "${1:?usage: drive-loop.sh [--from-answer] [--lean] <PROJECT_DIR>}")
[[ -f $project/TASK-GRAPH.md ]] || { echo "not a project dir: $project" >&2; exit 1; }
slug=$(basename "$project")
repo=$(bash "$(dirname "${BASH_SOURCE[0]}")/code-repo.sh" "$project")
plugin_root=$(realpath "$(dirname "${BASH_SOURCE[0]}")/..")
model=${CODE_FACTORY_DRIVE_MODEL:-sonnet}
max=${CODE_FACTORY_DRIVE_MAX:-20}
retry_wait=${CODE_FACTORY_DRIVE_RETRY_WAIT:-60}
limit_cap=${CODE_FACTORY_DRIVE_LIMIT_WAIT:-21600}
claude=${CLAUDE_BIN:-claude}

state=${XDG_STATE_HOME:-$HOME/.local/state}/code-factory
mkdir -p "$state"
key=$(printf '%s' "$project" | sha1sum | cut -c1-16)
lock=$state/drive-$key.lock
rerun=$state/drive-$key.rerun   # set by a --from-answer start that found the loop running
stream=$state/drive-$key.out    # the current pass's stream-json output

exec 9> "$lock"
if ! flock -n 9; then
  if $from_answer; then
    touch "$rerun"
    echo "loop already running for $slug; queued one more pass"
    exit 0
  fi
  echo "loop already running for $slug" >&2
  exit 1
fi
# The manager lock (lock.sh) also excludes interactive /code-factory:manage sessions. Every pass
# inherits CODE_FACTORY_LOCK_OWNER, so it re-enters this loop's lock instead of conflicting with it.
# The lock is a lease: a background renewer keeps it alive while the loop runs.
CODE_FACTORY_LOCK_OWNER="drive-$(hostname)-$$-$(date +%s)"
export CODE_FACTORY_LOCK_OWNER
lock_sh=$plugin_root/scripts/lock.sh
if ! held=$(bash "$lock_sh" acquire "$project" drive-loop); then
  if $from_answer; then
    echo "a manager is already running for $slug; it routes the answer before it ends: ${held#HELD }"
    exit 0
  fi
  echo "a manager is already running for $slug: ${held#HELD }" >&2
  exit 1
fi
( exec 9>&- >/dev/null 2>&1   # hold neither the loop's flock nor its stdout and stderr past the loop
  while sleep 20; do bash "$lock_sh" renew "$CODE_FACTORY_LOCK_OWNER" || true; done ) &
renewer=$!
trap 'kill "$renewer" 2>/dev/null; bash "$lock_sh" release "$project" >/dev/null' EXIT
phase() { bash "$lock_sh" phase "$project" "$1" >/dev/null || true; }
$from_answer && phase "waiting ${CODE_FACTORY_DRIVE_DEBOUNCE:-60}s for more answers"
$from_answer && sleep "${CODE_FACTORY_DRIVE_DEBOUNCE:-60}"

mkdir -p "$project/reports"
log=$project/reports/drive-$(date +%Y%m%d-%H%M).md
# A pass changed something when the graph, the board, the milestone step record, the backlog, a
# ticket, an RCA, a saved stale PR body, or the discovery schedule moved.
fingerprint() {
  {
    cat "$project/TASK-GRAPH.md" "$project/QUESTIONS.md" "$(dirname "$(dirname "$project")")/BACKLOG.md" \
      "$(dirname "$(dirname "$project")")/discovery.json" "$project"/reports/*-rca.md \
      "$project"/reports/pr-*-stale-body-*.md "$project"/tickets/*.md 2>/dev/null
    python3 -c 'import json, sys; print(json.dumps(json.load(open(sys.argv[1])).get("milestone")))' \
      "$project/checkpoint.json" 2>/dev/null
  } | sha1sum || true
}

cd "$repo"
# An installed, enabled code-factory (any scope visible from the repo) serves the command itself.
# A pass needs no MCP server and no other plugin. Their tool lists and injected skills would be
# re-read on every model call, so each pass runs with --strict-mcp-config and every other enabled
# plugin disabled through --settings.
plugins=$("$claude" plugin list --json 2>/dev/null | python3 -c '
import json, sys
ps = [p for p in json.load(sys.stdin) if p.get("enabled") and p.get("id")]
print("installed" if any(p["id"].startswith("code-factory@") for p in ps) else "dir")
print(json.dumps({"enabledPlugins": {p["id"]: False for p in ps
                                     if not p["id"].startswith("code-factory@")}}))
' 2>/dev/null) || plugins=""
plugin_args=(--plugin-dir "$plugin_root")
[[ $(sed -n 1p <<< "$plugins") == installed ]] && plugin_args=()
printf '# drive loop: %s (model %s, plugin %s)\n\n' "$slug" "$model" \
  "${plugin_args[1]:-installed}" >> "$log"
plugin_args+=(--strict-mcp-config)
other_plugins=$(sed -n 2p <<< "$plugins")
if [[ -n $other_plugins && $other_plugins != '{"enabledPlugins": {}}' ]]; then
  plugin_args+=(--settings "$other_plugins")
fi

# Prints "<status> <cost> <summary>" for one pass's stream: status is ok, error, or noplugin; cost is
# the result's total_cost_usd when that is a finite number, else "-".
summarize() {
  python3 - "$1" "$2" <<'EOF'
import json, math, sys
path, rc = sys.argv[1], int(sys.argv[2])
init = result = None
for line in open(path, errors="replace"):
    try:
        r = json.loads(line)
    except ValueError:
        continue
    if not isinstance(r, dict):
        continue
    if r.get("type") == "system" and r.get("subtype") == "init":
        init = r
    elif r.get("type") == "result":
        result = r
if init is not None and "code-factory:manage" not in init.get("slash_commands", []):
    status, why = "noplugin", "code-factory:manage not loaded"
elif result is None:
    status, why = "error", "no result (exit %d)" % rc
elif rc != 0 or result.get("is_error"):
    status, why = "error", "%s (exit %d)" % (result.get("subtype"), rc)
else:
    status, why = "ok", ""
r = result or {}
cost = r.get("total_cost_usd")
if isinstance(cost, bool) or not isinstance(cost, (int, float)) or not math.isfinite(cost):
    cost = "-"
head = (r.get("result") or "").strip().splitlines()
print("%s %s session=%s cost=%s turns=%s%s | %s" % (
    status, cost, r.get("session_id"), cost, r.get("num_turns"),
    " error=" + why if why else "", head[0][:120] if head else ""))
EOF
}

# Prints "<count> <descriptions>" for one pass's stream: count is how many agents the manager launched
# in the background whose completion notification had not arrived by the last result event, matched
# to the launch by tool_use_id; descriptions are their launch descriptions, comma-separated. A stream
# without a result event prints 0.
unfinished_agents() {
  python3 - "$1" <<'EOF'
import json, re, sys

NOTE = re.compile(r"<task-notification>.*?</task-notification>", re.S)
NOTE_ID = re.compile(r"<tool-use-id>\s*([^<\s]+)\s*</tool-use-id>")

def texts(node):
    if isinstance(node, str):
        yield node
    elif isinstance(node, list):
        for item in node:
            yield from texts(item)
    elif isinstance(node, dict):
        for value in node.values():
            yield from texts(value)

launched, done, at_result = {}, set(), None
for line in open(sys.argv[1], errors="replace"):
    try:
        r = json.loads(line)
    except ValueError:
        continue
    if not isinstance(r, dict):
        continue
    kind = r.get("type")
    message = r.get("message")
    top = r.get("parent_tool_use_id") is None and isinstance(message, dict)
    if kind == "assistant" and top and isinstance(message.get("content"), list):
        for block in message["content"]:
            if (isinstance(block, dict) and block.get("type") == "tool_use"
                    and block.get("name") in ("Agent", "Task") and isinstance(block.get("id"), str)
                    and isinstance(block.get("input"), dict) and block["input"].get("run_in_background") is True):
                launched[block["id"]] = str(block["input"].get("description") or "")
    elif kind == "user" and top:
        for text in texts(message.get("content")):
            for note in NOTE.findall(text):
                done.update(NOTE_ID.findall(note))
    elif kind == "system" and r.get("subtype") == "task_notification" and isinstance(r.get("tool_use_id"), str):
        done.add(r["tool_use_id"])
    elif kind == "result":
        at_result = [d for i, d in launched.items() if i not in done]
if not at_result:
    print(0)
else:
    print(len(at_result), ", ".join(" ".join(d.split())[:80] or "(no description)" for d in at_result))
EOF
}

# Prints the exact sum of the running total and one pass's cost ("-" adds nothing), then the sum
# rounded to 4 decimal places without trailing zeros.
add_cost() {
  python3 - "$1" "$2" <<'EOF'
import sys
from decimal import Decimal
total = Decimal(sys.argv[1])
if sys.argv[2] != "-":
    total += Decimal(sys.argv[2])
shown = format(total.quantize(Decimal("0.0001")), "f").rstrip("0").rstrip(".")
print(total, shown or "0")
EOF
}

# Epoch seconds when a pass that hit the plan usage limit can resume; fails when the pass did not
# hit it. An unparseable reset time means an hour from now.
limit_reset() {
  local when now t
  grep -qiE "hit your [^\"]*limit" "$1" || return 1
  when=$(grep -oiE 'resets [^"(\\]*' "$1" | tail -1 | sed -E 's/^resets //I; s/[[:space:]]+$//') || true
  now=$(date +%s)
  if [[ -z $when ]] || ! t=$(date -d "$when" +%s 2>/dev/null); then t=$(( now + 3600 )); fi
  (( t > now )) || t=$(( t + 86400 ))
  echo "$t"
}

status=0
total=0
shown=0
failed=0
limit_waits=0
skipped=0
yielded=0
for ((n = 1; n <= max; n++)); do
  # Before the rerun marker is cleared, so a queued answer survives a yield.
  if bash "$lock_sh" yield-requested "$project"; then
    printf '%s stopped before pass %d: an interactive session is waiting for the manager lock\n' \
      "$(date +%H:%M)" "$n" >> "$log"
    yielded=1
    break
  fi
  rm -f "$rerun"   # this pass sees every answer recorded so far
  before=$(fingerprint)
  pick=$(bash "$plugin_root/scripts/next.sh" "$project" ${lean:+"$lean"} 2>/dev/null) || pick=""
  forced=no
  [[ $pick == *"forced: yes"* ]] && forced=yes
  pick_line=$(sed -n 's/^pick: //p' <<< "$pick")
  if [[ $pick_line == wait ]]; then
    printf '%s pass %d not run: next.sh pick wait (%s)\n' "$(date +%H:%M)" "$n" \
      "$(sed -n 's/^why: //p' <<< "$pick")" >> "$log"
    break
  fi
  phase "drive-loop pass $n of $max starting"
  rc=0
  CODE_FACTORY_DRIVE_PASS=1 "$claude" -p "/code-factory:manage $slug drive once${lean:+ $lean}" --model "$model" "${plugin_args[@]}" \
    --output-format stream-json --verbose > "$stream" 2>&1 || rc=$?
  read -r result cost line < <(summarize "$stream" "$rc")
  read -r total shown < <(add_cost "$total" "$cost")
  changed=yes
  [[ $(fingerprint) == "$before" ]] && changed=no
  read -r unfinished agents < <(unfinished_agents "$stream") || unfinished=0
  # Before the skip branch below, so a killed agent's pass is rerun rather than counted as skipped.
  [[ $unfinished != 0 && $result == ok ]] && changed=yes
  printf '%s pass %d: %s changed=%s total=%s %s\n' "$(date +%H:%M)" "$n" "$result" "$changed" "$shown" "$line" >> "$log"
  if [[ $unfinished != 0 ]]; then
    printf '%s issue: %s background agent(s) still running when pass %d ended: %s\n' \
      "$(date +%H:%M)" "$unfinished" "$n" "$agents" >> "$log"
  fi
  # A usage-limit pass is not a failure: wait for the reset (capped) and redo it, at most 3 times
  # in a row, without counting it toward the pass cap.
  if [[ $result != ok ]] && (( limit_waits < 3 )) && reset=$(limit_reset "$stream"); then
    limit_waits=$((limit_waits + 1))
    wait_s=$(( reset - $(date +%s) + 120 ))
    (( wait_s <= limit_cap )) || wait_s=$limit_cap
    resume=$(date -d "@$(( $(date +%s) + wait_s ))" +%H:%M)
    printf '%s pass %d hit the usage limit; paused until %s\n' "$(date +%H:%M)" "$n" "$resume" >> "$log"
    phase "drive-loop paused for the usage limit until $resume"
    touch "$rerun"
    sleep "$wait_s"
    n=$((n - 1))
    continue
  fi
  if [[ $result != ok ]]; then
    touch "$rerun"   # answers this pass should have handled still need a pass
    failed=$((failed + 1))
    if [[ $result == noplugin || $failed -ge 2 ]]; then
      printf '%s stopped: pass failed (%s); answers are still waiting\n' "$(date +%H:%M)" "$result" >> "$log"
      status=1
      break
    fi
    phase "drive-loop pass $n failed; retrying in ${retry_wait}s"
    sleep "$retry_wait"
    continue
  fi
  failed=0
  limit_waits=0
  if [[ $changed == no && $forced == yes ]]; then
    skipped=$((skipped + 1))
    if (( skipped >= 2 )); then
      printf '%s stopped: two passes in a row changed nothing despite next.sh pick %s\n' \
        "$(date +%H:%M)" "$pick_line" >> "$log"
      status=1
      break
    fi
    printf '%s pass %d skipped next.sh pick %s; running it again\n' "$(date +%H:%M)" "$n" "$pick_line" >> "$log"
    continue
  fi
  skipped=0
  if [[ $changed == no ]]; then
    [[ -f $rerun ]] && continue
    break
  fi
done
(( n > max )) && printf '%s stopped at the %d-pass cap\n' "$(date +%H:%M)" "$max" >> "$log"
printf '%s total cost: %s\n' "$(date +%H:%M)" "$shown" >> "$log"
printf '%s ended\n' "$(date +%H:%M)" >> "$log"
echo "$log"
if (( status == 0 && n <= max && !yielded )); then
  # An answer that arrived after the last pass looked found the loop still running and only queued
  # a pass. Drop both locks first, then check, so a later answer starts its own loop instead.
  kill "$renewer" 2>/dev/null || true
  bash "$lock_sh" release "$project" >/dev/null
  trap - EXIT
  exec 9>&-
  if [[ -f $rerun ]]; then
    echo "an answer arrived as the loop ended; starting again"
    exec bash "${BASH_SOURCE[0]}" ${lean:+--lean} "$project"
  fi
fi
exit "$status"

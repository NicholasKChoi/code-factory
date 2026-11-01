#!/usr/bin/env bash
# Runs manager passes as fresh headless sessions until a pass changes nothing, one loop per project
# at a time. Each pass reads its state from the files, so no conversation carries over.
# Usage: drive-loop.sh [--from-answer] <PROJECT_DIR>
#   --from-answer  started by the question bot: wait CODE_FACTORY_DRIVE_DEBOUNCE seconds (default
#                  60) so answers sent together share a pass; if a loop is already running, ask it
#                  for one more pass instead.
# Env: CODE_FACTORY_DRIVE_MODEL (default sonnet), CODE_FACTORY_DRIVE_MAX (default 20 passes),
#      CLAUDE_BIN (default claude). Each pass is logged to <PROJECT_DIR>/reports/drive-<time>.md.
set -euo pipefail

from_answer=false
if [[ ${1:-} == --from-answer ]]; then
  from_answer=true
  shift
fi
project=$(realpath "${1:?usage: drive-loop.sh [--from-answer] <PROJECT_DIR>}")
[[ -f $project/TASK-GRAPH.md ]] || { echo "not a project dir: $project" >&2; exit 1; }
slug=$(basename "$project")
repo=$(dirname "$(git -C "$project" rev-parse --path-format=absolute --git-common-dir)")
model=${CODE_FACTORY_DRIVE_MODEL:-sonnet}
max=${CODE_FACTORY_DRIVE_MAX:-20}
claude=${CLAUDE_BIN:-claude}

state=${XDG_STATE_HOME:-$HOME/.local/state}/code-factory
mkdir -p "$state"
key=$(printf '%s' "$project" | sha1sum | cut -c1-16)
lock=$state/drive-$key.lock
rerun=$state/drive-$key.rerun   # set by a --from-answer start that found the loop running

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
$from_answer && sleep "${CODE_FACTORY_DRIVE_DEBOUNCE:-60}"

mkdir -p "$project/reports"
log=$project/reports/drive-$(date +%Y%m%d-%H%M).md
printf '# drive loop: %s (model %s)\n\n' "$slug" "$model" >> "$log"
fingerprint() { cat "$project/TASK-GRAPH.md" "$project/QUESTIONS.md" 2>/dev/null | sha1sum || true; }

cd "$repo"
for ((n = 1; n <= max; n++)); do
  rm -f "$rerun"   # this pass sees every answer recorded so far
  before=$(fingerprint)
  out=$("$claude" -p "/code-factory:manage $slug run" --model "$model" --output-format json) || true
  line=$(python3 -c '
import json, sys
try:
    r = json.loads(sys.argv[1])
except ValueError:
    print("result=unparsable"); sys.exit()
head = (r.get("result") or "").strip().splitlines()
print("session=%s cost=%s turns=%s error=%s | %s" % (
    r.get("session_id"), r.get("total_cost_usd"), r.get("num_turns"), r.get("is_error"),
    head[0][:120] if head else ""))
' "$out")
  changed=yes
  [[ $(fingerprint) == "$before" ]] && changed=no
  printf '%s pass %d: changed=%s %s\n' "$(date +%H:%M)" "$n" "$changed" "$line" >> "$log"
  if [[ $changed == no ]]; then
    [[ -f $rerun ]] && continue
    break
  fi
done
(( n > max )) && printf '%s stopped at the %d-pass cap\n' "$(date +%H:%M)" "$max" >> "$log"
printf '%s ended\n' "$(date +%H:%M)" >> "$log"
echo "$log"

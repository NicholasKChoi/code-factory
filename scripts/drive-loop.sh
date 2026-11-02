#!/usr/bin/env bash
# Runs manager passes as fresh headless sessions until a pass changes nothing, one loop per project
# at a time. Each pass reads its state from the files, so no conversation carries over.
# Usage: drive-loop.sh [--from-answer] <PROJECT_DIR>
#   --from-answer  started by the question bot: wait CODE_FACTORY_DRIVE_DEBOUNCE seconds (default
#                  60) so answers sent together share a pass; if a loop is already running, ask it
#                  for one more pass instead.
# Env: CODE_FACTORY_DRIVE_MODEL (default sonnet), CODE_FACTORY_DRIVE_MAX (default 20 passes),
#      CODE_FACTORY_DRIVE_RETRY_WAIT (default 60 seconds before retrying a failed pass),
#      CLAUDE_BIN (default claude). Each pass is logged to <PROJECT_DIR>/reports/drive-<time>.md.
# When code-factory is not an installed plugin, each pass loads this script's own plugin with
# --plugin-dir. A failed pass (CLI error, error result, or manage command not loaded) never counts as
# a pass that changed nothing: it is retried once, and the loop stops with exit 1 on a second failure
# in a row, or at once when the plugin did not load.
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
plugin_root=$(realpath "$(dirname "${BASH_SOURCE[0]}")/..")
model=${CODE_FACTORY_DRIVE_MODEL:-sonnet}
max=${CODE_FACTORY_DRIVE_MAX:-20}
retry_wait=${CODE_FACTORY_DRIVE_RETRY_WAIT:-60}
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
$from_answer && sleep "${CODE_FACTORY_DRIVE_DEBOUNCE:-60}"

mkdir -p "$project/reports"
log=$project/reports/drive-$(date +%Y%m%d-%H%M).md
fingerprint() { cat "$project/TASK-GRAPH.md" "$project/QUESTIONS.md" 2>/dev/null | sha1sum || true; }

cd "$repo"
# An installed, enabled code-factory (any scope visible from the repo) serves the command itself.
plugin_args=(--plugin-dir "$plugin_root")
if "$claude" plugin list --json 2>/dev/null | python3 -c '
import json, sys
sys.exit(0 if any(p.get("id", "").startswith("code-factory@") and p.get("enabled")
                  for p in json.load(sys.stdin)) else 1)
' 2>/dev/null; then
  plugin_args=()
fi
printf '# drive loop: %s (model %s, plugin %s)\n\n' "$slug" "$model" \
  "${plugin_args[1]:-installed}" >> "$log"

# Prints "<status> <summary>" for one pass's stream: status is ok, error, or noplugin.
summarize() {
  python3 - "$1" "$2" <<'EOF'
import json, sys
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
head = (r.get("result") or "").strip().splitlines()
print("%s session=%s cost=%s turns=%s%s | %s" % (
    status, r.get("session_id"), r.get("total_cost_usd"), r.get("num_turns"),
    " error=" + why if why else "", head[0][:120] if head else ""))
EOF
}

status=0
failed=0
for ((n = 1; n <= max; n++)); do
  rm -f "$rerun"   # this pass sees every answer recorded so far
  before=$(fingerprint)
  rc=0
  "$claude" -p "/code-factory:manage $slug run" --model "$model" "${plugin_args[@]}" \
    --output-format stream-json --verbose > "$stream" 2>&1 || rc=$?
  read -r result line < <(summarize "$stream" "$rc")
  changed=yes
  [[ $(fingerprint) == "$before" ]] && changed=no
  printf '%s pass %d: %s changed=%s %s\n' "$(date +%H:%M)" "$n" "$result" "$changed" "$line" >> "$log"
  if [[ $result != ok ]]; then
    touch "$rerun"   # answers this pass should have handled still need a pass
    failed=$((failed + 1))
    if [[ $result == noplugin || $failed -ge 2 ]]; then
      printf '%s stopped: pass failed (%s); answers are still waiting\n' "$(date +%H:%M)" "$result" >> "$log"
      status=1
      break
    fi
    sleep "$retry_wait"
    continue
  fi
  failed=0
  if [[ $changed == no ]]; then
    [[ -f $rerun ]] && continue
    break
  fi
done
(( n > max )) && printf '%s stopped at the %d-pass cap\n' "$(date +%H:%M)" "$max" >> "$log"
printf '%s ended\n' "$(date +%H:%M)" >> "$log"
echo "$log"
exit "$status"

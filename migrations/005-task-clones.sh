#!/usr/bin/env bash
# required: yes
# Task worktrees under the state dir's worktreeRoot become standalone clones (checkout.sh convert).
# Usage: 005-task-clones.sh <state-dir>
# When the owner allowed the plugin's scripts at init (a graph.sh or lock.sh rule in the code repo's
# .claude/settings.local.json), allow runs first to add the checkout rules, with --with-run when a
# run.sh rule is there too; if it fails, a `cleanup:` line gives the command it ran. allow runs before
# convert because a `normal-shell:` handoff reruns only convert. Exits with convert's code: 3 means
# a sandbox mounts a worktree's .git file read-only and the printed command must run from a normal
# shell. Each script call runs <name>.py with python3 when that file exists, else <name>.sh with bash.
set -uo pipefail
if (( $# != 1 )); then
  echo "usage: 005-task-clones.sh <state-dir>" >&2
  exit 2
fi
scripts=$(cd "$(dirname "${BASH_SOURCE[0]}")/../scripts" && pwd)
resolve() {
  if [[ -f $scripts/$1.py ]]; then cmd=(python3 "$scripts/$1.py"); else cmd=(bash "$scripts/$1.sh"); fi
}

opt_in=""
resolve code-repo
if code=$("${cmd[@]}" "$1" 2>/dev/null); then
  opt_in=$(python3 - "$code/.claude/settings.local.json" <<'PY' 2>/dev/null
import json, re, sys
try:
    with open(sys.argv[1]) as f:
        allow = json.load(f)["permissions"]["allow"]
except Exception:
    sys.exit(0)
rules = [r for r in allow if isinstance(r, str)] if isinstance(allow, list) else []
if any(re.fullmatch(r"Bash\(bash .*/scripts/(graph|lock)\.sh \*\)", r) for r in rules):
    run = any(re.fullmatch(r"Bash\(bash .*/scripts/run\.sh \*\)", r) for r in rules)
    print("run" if run else "yes")
PY
  )
fi

if [[ -n $opt_in ]]; then
  args=()
  [[ $opt_in == run ]] && args=(--with-run)
  resolve allow
  if ! "${cmd[@]}" "${args[@]}" "$code"; then
    echo "cleanup: ${cmd[0]} '${cmd[1]}' ${args[*]:+${args[*]} }'$code'"
  fi
fi

resolve checkout
exec "${cmd[@]}" convert "$1"

#!/usr/bin/env bash
# required: yes
# Task worktrees under the state dir's worktreeRoot become standalone clones (checkout.sh convert).
# Usage: 005-task-clones.sh <state-dir>
# When the owner allowed the plugin's scripts at init (a graph.sh or lock.sh rule in the code repo's
# .claude/settings.local.json), allow.sh runs first to add the checkout.sh rule, with --with-run when a
# run.sh rule is there too; if it fails, a `cleanup:` line gives the command. allow.sh runs before
# convert because a `normal-shell:` handoff reruns only convert. Exits with convert's code: 3 means
# a sandbox mounts a worktree's .git file read-only and the printed command must run from a normal
# shell.
set -uo pipefail
if (( $# != 1 )); then
  echo "usage: 005-task-clones.sh <state-dir>" >&2
  exit 2
fi
scripts=$(cd "$(dirname "${BASH_SOURCE[0]}")/../scripts" && pwd)

opt_in=""
if code=$(bash "$scripts/code-repo.sh" "$1" 2>/dev/null); then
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
  if ! bash "$scripts/allow.sh" "${args[@]}" "$code"; then
    echo "cleanup: bash '$scripts/allow.sh' ${args[*]:+${args[*]} }'$code'"
  fi
fi

exec bash "$scripts/checkout.sh" convert "$1"

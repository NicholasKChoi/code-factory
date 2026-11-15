#!/usr/bin/env bash
# Merges code-factory's permission allow rules into <repo>/.claude/settings.local.json, so spawned
# agents' routine calls never stop for the owner's approval in the manager session.
# Usage: allow.sh [--with-run] [repo-dir]
#   Always allowed: the plugin's bookkeeping scripts (graph, locate, ci-wait, pr-comments, lock,
#   checkout, ticket-lint, serve stop and status) and Read/Write/Edit inside the factory state dir.
#   --with-run also allows run.sh and serve.sh start, which run any command string they are given:
#   that is broad, so it is opt-in.
# Existing settings are kept; rules already present are not duplicated. Prints the rules it added.
set -euo pipefail

with_run=false
if [[ ${1:-} == --with-run ]]; then with_run=true; shift; fi
scripts=$(cd "$(dirname "$0")" && pwd)
repo=${1:-.}
cd "$repo"
root=$(dirname "$(git rev-parse --path-format=absolute --git-common-dir)")
factory=$(bash "$scripts/locate.sh")

rules=(
  "Bash(bash $scripts/graph.sh *)"
  "Bash(bash $scripts/locate.sh)"
  "Bash(bash $scripts/ci-wait.sh *)"
  "Bash(bash $scripts/pr-comments.sh *)"
  "Bash(bash $scripts/serve.sh stop *)"
  "Bash(bash $scripts/serve.sh status *)"
  "Bash(bash $scripts/lock.sh *)"
  "Bash(bash $scripts/checkout.sh *)"
  "Bash(python3 $scripts/ticket-lint.py *)"
  "Read(/$factory/**)"
  "Write(/$factory/**)"
  "Edit(/$factory/**)"
)
if $with_run; then
  rules+=("Bash(bash $scripts/run.sh *)" "Bash(bash $scripts/serve.sh start *)")
fi

mkdir -p "$root/.claude"
python3 - "$root/.claude/settings.local.json" "${rules[@]}" <<'PY'
import json, os, sys
path, rules = sys.argv[1], sys.argv[2:]
data = {}
if os.path.exists(path) and os.path.getsize(path):
    data = json.load(open(path))
allow = data.setdefault("permissions", {}).setdefault("allow", [])
added = [r for r in rules if r not in allow]
allow.extend(added)
tmp = path + ".tmp"
with open(tmp, "w") as f:
    json.dump(data, f, indent=2)
    f.write("\n")
os.replace(tmp, path)
print(f"{path}: added {len(added)} rule(s)")
for r in added:
    print("  " + r)
PY

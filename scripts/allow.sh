#!/usr/bin/env bash
# Merges code-factory's permission allow rules into <repo>/.claude/settings.local.json (or, with
# --user, ~/.claude/settings.json), so spawned agents' routine calls and headless drive passes never
# stop for the owner's approval.
# Usage: allow.sh [--with-run] [--with-prs] [--with-merge] [--user] [repo-dir]
#   Always allowed: the plugin's bookkeeping scripts (graph, locate, ci-wait, checks-evidence,
#   merge-message, stale-body, pr-comments, lock, checkout, ticket-lint, control, serve stop and
#   status, next, fold-knowledge, discovery, simplify-proof, tree-record, batch-risk, question-bot start, pull-main,
#   pass-context, code-repo, drive-cost, and the auto-upgrade's read-only state-version and upgrade-plan) and
#   Read/Write/Edit inside the factory state dir.
#   --with-run also allows run.sh and serve.sh start, which run any command string they are given:
#   that is broad, so it is opt-in.
#   --with-prs allows pr.sh, which the tech-lead gate uses to open draft PRs and set their bodies, push.sh,
#   which pushes branches and passes any argument to `git push` (so it can force-push or delete), and
#   rebase.sh, which rebases and force-pushes the open PR branches of a stack, or one standalone PR
#   branch that fell behind the base.
#   --with-merge allows merge.sh, which readies and merges PRs for Auto-merge (REPO.md autoMerge);
#   without it a headless pass is denied and every green PR waits on the owner.
#   --user writes the user-level settings, which apply in every repo, instead of the repo's own
#   untracked settings.local.json. The state-dir rules still name this repo's state dir.
# Flags come before repo-dir, in any order. Existing settings are kept; rules already present are
# not duplicated. Prints the rules it added.
set -euo pipefail

with_run=false with_prs=false with_merge=false user=false
while [[ ${1:-} == --* ]]; do
  case $1 in
    --with-run) with_run=true ;;
    --with-prs) with_prs=true ;;
    --with-merge) with_merge=true ;;
    --user) user=true ;;
    *) echo "allow.sh: unknown flag $1" >&2; exit 2 ;;
  esac
  shift
done
scripts=$(cd "$(dirname "$0")" && pwd)
repo=${1:-.}
cd "$repo"
root=$(dirname "$(git rev-parse --path-format=absolute --git-common-dir)")
factory=$(bash "$scripts/locate.sh")

rules=(
  "Bash(bash $scripts/graph.sh *)"
  "Bash(bash $scripts/locate.sh)"
  "Bash(bash $scripts/ci-wait.sh *)"
  "Bash(bash $scripts/checks-evidence.sh *)"
  "Bash(bash $scripts/merge-message.sh *)"
  "Bash(bash $scripts/stale-body.sh *)"
  "Bash(bash $scripts/pr-comments.sh *)"
  "Bash(bash $scripts/serve.sh stop *)"
  "Bash(bash $scripts/serve.sh status *)"
  "Bash(bash $scripts/lock.sh *)"
  "Bash(bash $scripts/checkout.sh *)"
  "Bash(bash $scripts/state-version.sh *)"
  "Bash(bash $scripts/upgrade-plan.sh *)"
  "Bash(bash $scripts/next.sh *)"
  "Bash(bash $scripts/fold-knowledge.sh *)"
  "Bash(bash $scripts/discovery.sh *)"
  "Bash(bash $scripts/simplify-proof.sh *)"
  "Bash(bash $scripts/tree-record.sh *)"
  "Bash(bash $scripts/batch-risk.sh *)"
  "Bash(bash $scripts/question-bot.sh start *)"
  "Bash(bash $scripts/pull-main.sh *)"
  "Bash(bash $scripts/pass-context.sh *)"
  "Bash(bash $scripts/code-repo.sh *)"
  "Bash(python3 $scripts/ticket-lint.py *)"
  "Bash(python3 $scripts/control.py *)"
  "Bash(python3 $scripts/drive-cost.py *)"
  "Read(/$factory/**)"
  "Write(/$factory/**)"
  "Edit(/$factory/**)"
)
if $with_run; then
  rules+=("Bash(bash $scripts/run.sh *)" "Bash(bash $scripts/serve.sh start *)")
fi
if $with_prs; then
  rules+=("Bash(bash $scripts/pr.sh *)" "Bash(bash $scripts/push.sh *)" "Bash(bash $scripts/rebase.sh *)")
fi
if $with_merge; then rules+=("Bash(bash $scripts/merge.sh *)"); fi

if $user; then settings=$HOME/.claude/settings.json; else settings=$root/.claude/settings.local.json; fi
mkdir -p "$(dirname "$settings")"
python3 - "$settings" "${rules[@]}" <<'PY'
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

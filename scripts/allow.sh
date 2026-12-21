#!/usr/bin/env bash
# Merges code-factory's permission allow rules into <repo>/.claude/settings.local.json (or, with
# --user, ~/.claude/settings.json), so spawned agents' routine calls and headless drive passes never
# stop for the owner's approval.
# Usage: allow.sh [--with-run] [--with-prs] [--with-merge] [--with-network] [--user] [--print] [repo-dir]
#   The base group, always allowed, is the `rules=(...)` array below: the plugin's bookkeeping scripts
#   and Read/Write/Edit inside the factory state dir. `--print` lists it.
#   --with-run also allows run.sh and serve.sh start, which run any command string they are given:
#   that is broad, so it is opt-in.
#   --with-prs allows pr.sh, which the tech-lead gate uses to open draft PRs and set their bodies, push.sh,
#   which pushes branches and passes any argument to `git push` (so it can force-push or delete), and
#   rebase.sh, which rebases and force-pushes the open PR branches of a stack, or one standalone or
#   milestone PR branch that fell behind the base, and rebases.py, the manager's Rebases step that
#   runs rebase.sh.
#   --with-merge allows merge.sh, which readies and merges PRs for Auto-merge and merges the base
#     into a checks-failed PR's branch (REPO.md autoMerge);
#   without it a headless pass is denied and every green PR waits on the owner.
#   --with-network adds the hosts in network_hosts (the model API, GitHub, the OAuth refresh host,
#   the Datadog log intake hosts, claude.ai and the connector proxy) to sandbox.network.allowedDomains,
#   so a drive loop started from a session whose Bash tool runs in the OS sandbox can reach them from
#   its passes. Every sandboxed command gains them, so it is opt-in. It exits 1 and writes nothing
#   when sandbox, sandbox.network, or sandbox.network.allowedDomains holds a value of the wrong type.
#   --user writes the user-level settings, which apply in every repo, instead of the repo's own
#   untracked settings.local.json. The state-dir rules still name this repo's state dir.
#   --print prints every rule the run would grant, one per line, whether or not a settings file holds
#   it, and writes nothing: no settings file, no directory, no `added` line. --with-network adds no rule
#   and --user changes no output, so neither affects it.
# Flags come before repo-dir, in any order. Existing settings are kept; rules already present are
# not duplicated. Prints `<settings>: added N rule(s)` and the rules it added, then, with
# --with-network, `<settings>: added N domain(s) to sandbox.network.allowedDomains` and the domains.
set -euo pipefail

with_run=false with_prs=false with_merge=false with_network=false user=false print=false
while [[ ${1:-} == --* ]]; do
  case $1 in
    --with-run) with_run=true ;;
    --with-prs) with_prs=true ;;
    --with-merge) with_merge=true ;;
    --with-network) with_network=true ;;
    --user) user=true ;;
    --print) print=true ;;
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
  "Bash(bash $scripts/design-ahead.sh *)"
  "Bash(bash $scripts/fold-knowledge.sh *)"
  "Bash(bash $scripts/discovery.sh *)"
  "Bash(bash $scripts/decided.sh *)"
  "Bash(bash $scripts/simplify-proof.sh *)"
  "Bash(bash $scripts/tree-record.sh *)"
  "Bash(bash $scripts/mutation-items.sh *)"
  "Bash(bash $scripts/batch-risk.sh *)"
  "Bash(bash $scripts/question-bot.sh start *)"
  "Bash(bash $scripts/pull-main.sh *)"
  "Bash(bash $scripts/pass-context.sh *)"
  "Bash(bash $scripts/code-repo.sh *)"
  "Bash(bash $scripts/babysit-start.sh *)"
  "Bash(bash $scripts/retro-gather.sh *)"
  "Bash(python3 $scripts/ticket-lint.py *)"
  "Bash(python3 $scripts/ticket-deps.py *)"
  "Bash(python3 $scripts/control.py *)"
  "Bash(python3 $scripts/drive-cost.py *)"
  "Bash(python3 $scripts/verdict.py *)"
  "Bash(python3 $scripts/run-pass.py *)"
  "Bash(python3 $scripts/driver-handoff.py *)"
  "Bash(python3 $scripts/link.py *)"
  "Bash(python3 $scripts/babysit.py *)"
  "Bash(python3 $scripts/open-pr.py *)"
  "Bash(python3 $scripts/batch.py *)"
  "Bash(python3 $scripts/gate.py *)"
  "Bash(python3 $scripts/backlog.py *)"
  "Bash(python3 $scripts/reconcile.py *)"
  "Bash(python3 $scripts/rework.py *)"
  "Bash(python3 $scripts/model.py *)"
  "Bash(python3 $scripts/gate-skip.py *)"
  "Bash(python3 $scripts/runlog.py *)"
  "Read(/$factory/**)"
  "Write(/$factory/**)"
  "Edit(/$factory/**)"
)
if $with_run; then
  rules+=("Bash(bash $scripts/run.sh *)" "Bash(bash $scripts/serve.sh start *)")
fi
if $with_prs; then
  rules+=("Bash(bash $scripts/pr.sh *)" "Bash(bash $scripts/push.sh *)" "Bash(bash $scripts/rebase.sh *)"
    "Bash(python3 $scripts/rebases.py *)")
fi
if $with_merge; then rules+=("Bash(bash $scripts/merge.sh *)"); fi
if $print; then
  printf '%s\n' "${rules[@]}"
  exit 0
fi
network_hosts=(
  api.anthropic.com
  api.github.com
  github.com
  platform.claude.com
  http-intake.logs.us5.datadoghq.com
  browser-intake-us5-datadoghq.com
  claude.ai
  mcp-proxy.anthropic.com
)
domains=""
if $with_network; then domains=${network_hosts[*]}; fi

if $user; then settings=$HOME/.claude/settings.json; else settings=$root/.claude/settings.local.json; fi
mkdir -p "$(dirname "$settings")"
ALLOW_DOMAINS=$domains python3 - "$settings" "${rules[@]}" <<'PY'
import json, os, sys
path, rules = sys.argv[1], sys.argv[2:]
domains = os.environ["ALLOW_DOMAINS"].split()
data = {}
if os.path.exists(path) and os.path.getsize(path):
    data = json.load(open(path))
if domains:
    node, name = data, ""
    for key, kind in (("sandbox", dict), ("network", dict), ("allowedDomains", list)):
        name += ("." if name else "") + key
        if key not in node:
            break
        node = node[key]
        if not isinstance(node, kind):
            sys.exit(f"allow.sh: {path}: {name} is {json.dumps(node)[:40]}, not a JSON "
                     f"{'object' if kind is dict else 'array'}; nothing written")
allow = data.setdefault("permissions", {}).setdefault("allow", [])
added = [r for r in rules if r not in allow]
allow.extend(added)
allowed_domains = []
if domains:
    allowed_domains = (data.setdefault("sandbox", {}).setdefault("network", {})
                       .setdefault("allowedDomains", []))
new_domains = [d for d in domains if d not in allowed_domains]
allowed_domains.extend(new_domains)
tmp = path + ".tmp"
with open(tmp, "w") as f:
    json.dump(data, f, indent=2)
    f.write("\n")
os.replace(tmp, path)
print(f"{path}: added {len(added)} rule(s)")
for r in added:
    print("  " + r)
if domains:
    print(f"{path}: added {len(new_domains)} domain(s) to sandbox.network.allowedDomains")
    for d in new_domains:
        print("  " + d)
PY

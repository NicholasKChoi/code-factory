#!/usr/bin/env bash
# Prints the factory state directory for the git repo containing the current directory.
# Resolution: $CODE_FACTORY_DIR, then "stateDir" in <repo>/.claude/code-factory.json,
# then <repo>/.claude/code-factory. A legacy <repo-parent>/<repo-name>-factory state dir is still found
# when it exists and the in-repo one does not; /code-factory:init offers to move it.
set -euo pipefail

common_dir=$(git rev-parse --path-format=absolute --git-common-dir)
repo_root=$(dirname "$common_dir")

if [[ -n "${CODE_FACTORY_DIR:-}" ]]; then
  dir=$CODE_FACTORY_DIR
elif [[ -f "$repo_root/.claude/code-factory.json" ]]; then
  dir=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1])).get("stateDir",""))' \
    "$repo_root/.claude/code-factory.json")
  [[ -n "$dir" && "$dir" != /* ]] && dir="$repo_root/$dir"
fi

if [[ -z "${dir:-}" ]]; then
  dir="$repo_root/.claude/code-factory"
  legacy="$(dirname "$repo_root")/$(basename "$repo_root")-factory"
  [[ ! -e "$dir/.git" && -e "$legacy/.git" ]] && dir=$legacy
fi

printf '%s\n' "$dir"

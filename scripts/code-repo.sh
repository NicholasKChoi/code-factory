#!/usr/bin/env bash
# Prints the code repo's main checkout for a path in the code repo, one of its worktrees, or its
# factory state dir. The state dir is a separate clone, so its own git dir does not lead back to the
# code repo; init-state.sh records the code repo in the clone's config as code-factory.repo.
# Usage: code-repo.sh [path]   (default: the current directory)
set -euo pipefail
path=${1:-$PWD}
repo=$(git -C "$path" config --get code-factory.repo 2>/dev/null || true)
if [[ -z $repo ]]; then
  repo=$(dirname "$(git -C "$path" rev-parse --path-format=absolute --git-common-dir)")
fi
printf '%s\n' "$repo"

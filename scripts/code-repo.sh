#!/usr/bin/env bash
# Prints the code repo's main checkout for a path in the code repo, one of its worktrees, its factory
# state dir, or a task or scratch checkout. The state dir and the checkouts are separate clones, so
# their own git dir does not lead back to the code repo; init-state.sh and checkout.sh record the code
# repo in the clone's config as code-factory.repo.
# Usage: code-repo.sh [path]   (default: the current directory)
set -euo pipefail
path=${1:-$PWD}
repo=$(git -C "$path" config --get code-factory.repo 2>/dev/null || true)
if [[ -z $repo ]]; then
  repo=$(dirname "$(git -C "$path" rev-parse --path-format=absolute --git-common-dir)")
fi
printf '%s\n' "$repo"

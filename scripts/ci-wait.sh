#!/usr/bin/env bash
# Blocks until a PR's checks settle, without a model in the loop. Run it as a background command.
# Usage: ci-wait.sh <host/owner/repo> <pr> [interval-seconds]
# Exit 0: all checks passed. Anything else: a check failed, there are no checks, or gh errored;
# the manager launches the babysitter to classify it.
set -uo pipefail

repo=$1
pr=$2
interval=${3:-60}

gh pr checks "$pr" --repo "$repo" --watch --fail-fast --interval "$interval"

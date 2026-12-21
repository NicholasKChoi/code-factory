#!/usr/bin/env bash
# Runs the acceptance tests locally, one unittest process per test module, several at once.
# Usage: test-parallel.sh [-j <jobs>] [<module> ...]
#   -j      how many modules run at once; default: the CPU count (nproc).
#   module  a test module name as ci-shard.py prints it (test_lock, not test_lock.py); default: every
#           tests/acceptance/test_*.py, largest file first, so the long modules start early.
# Runs each module as CI does (`PYTHONPATH=tests/acceptance python3 -m unittest <module>` from the repo
# root, scripts/ci-shard.py and .github/workflows/ci.yml), with its output in a log of its own.
# Output: one line per module as it ends, `ok <module> <seconds>s` or `FAIL <module> <seconds>s`; then,
# for each failed module, its whole log between `=== <module> ===` lines; then
# `<passed>/<total> modules passed in <seconds>s`.
# Exits: 0 every module passed; 1 any module failed; 2 usage error. Logs are removed on exit.
set -euo pipefail

usage="usage: test-parallel.sh [-j <jobs>] [<module> ...]"
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
jobs=$(nproc)
while getopts ":j:" opt; do
  case $opt in
    j) jobs=$OPTARG ;;
    *) echo "$usage" >&2; exit 2 ;;
  esac
done
shift $((OPTIND - 1))
if ! [[ $jobs =~ ^[1-9][0-9]*$ ]]; then
  echo "test-parallel.sh: -j needs a positive integer, got '$jobs'" >&2
  exit 2
fi

if [ $# -gt 0 ]; then
  modules=("$@")
else
  mapfile -t modules < <(cd "$root/tests/acceptance" && ls -S test_*.py | sed 's/\.py$//')
fi
for m in "${modules[@]}"; do
  if [ ! -f "$root/tests/acceptance/$m.py" ]; then
    echo "test-parallel.sh: no module tests/acceptance/$m.py" >&2
    exit 2
  fi
done

logs=$(mktemp -d "${TMPDIR:-/tmp}/cf-test-parallel.XXXXXX")
trap 'rm -rf "$logs"' EXIT

run_one() {
  local m=$1 start=$SECONDS
  if (cd "$root" && PYTHONPATH=tests/acceptance python3 -m unittest "$m") >"$logs/$m.log" 2>&1; then
    echo "ok $m $((SECONDS - start))s"
  else
    : >"$logs/$m.failed"
    echo "FAIL $m $((SECONDS - start))s"
  fi
}
export -f run_one
export root logs

start=$SECONDS
printf '%s\n' "${modules[@]}" | xargs -P "$jobs" -I{} bash -c 'run_one "$1"' _ {}

failed=0
for m in "${modules[@]}"; do
  if [ -e "$logs/$m.failed" ]; then
    failed=$((failed + 1))
    echo "=== $m ==="
    cat "$logs/$m.log"
    echo "=== $m ==="
  fi
done
echo "$(( ${#modules[@]} - failed ))/${#modules[@]} modules passed in $((SECONDS - start))s"
[ "$failed" -eq 0 ]

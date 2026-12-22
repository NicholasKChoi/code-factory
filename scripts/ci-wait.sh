#!/usr/bin/env bash
# Blocks until a PR's checks settle, without a model in the loop. Run it as a background command.
# Usage: ci-wait.sh <host/owner/repo> <pr> [interval-seconds] --factory <factory-dir> [--bound <seconds>]
#   [interval-seconds]  poll interval, default 60
#   --factory           the state dir whose REPO.md autoMerge.requiredChecks names the checks that must
#                       be present (read by required-checks.py); required
#   --bound             end the whole run after this many seconds; without it there is no ceiling
# The options come after the positionals, in either order; the first argument starting with `--` ends
# the positionals.
# With no required names, it runs one `gh pr checks --watch --fail-fast`, which passes on whatever
# checks exist. With required names, after that watch passes (or reports no checks on the head), it
# polls `gh pr checks --json name,workflow,bucket` every interval. A name matches each entry whose
# `name` or `workflow` equals it whole; the name is satisfied when it has at least one entry and every
# one is `pass`; any `fail`, `cancel`, or `skipping` entry fails the run; no entry or a `pending` one
# keeps polling.
# Exit 0: the watch passed and every required name is satisfied.
# Exit 1: a required check failed, was cancelled or skipped, or its --json read failed (stderr names it);
#   the watch's own exit 1 (a check failed) also passes through as 1.
# Exit 2: usage error; no gh call.
# Exit 5: required-checks.py could not read autoMerge.requiredChecks (its stderr says why); no gh call.
# Exit 124: --bound reached; stderr names each required name still absent or pending.
# Any other non-zero: the watch's exit (a check failed, there are no checks, or gh errored); the
# manager launches the babysitter to classify it.
set -uo pipefail

CONFIG=5

usage() {
  echo "usage: ci-wait.sh <host/owner/repo> <pr> [interval-seconds] --factory <factory-dir> [--bound <seconds>]" >&2
  exit 2
}

pos=()
while (($#)) && [[ $1 != --* ]]; do
  pos+=("$1")
  shift
done
((${#pos[@]} == 2 || ${#pos[@]} == 3)) || usage
repo=${pos[0]} pr=${pos[1]} interval=${pos[2]:-60}
factory="" bound=""
while (($#)); do
  (($# >= 2)) || usage
  case $1 in
    --factory) [[ -z $factory ]] || usage; factory=$2 ;;
    --bound) [[ -z $bound ]] || usage; bound=$2 ;;
    *) usage ;;
  esac
  shift 2
done
[[ -n $repo && -n $pr && -n $factory ]] || usage
[[ $interval =~ ^[1-9][0-9]*$ ]] || usage
[[ -z $bound || $bound =~ ^[1-9][0-9]*$ ]] || usage

if ! listed=$(python3 "$(dirname "${BASH_SOURCE[0]}")/required-checks.py" "$factory"); then
  exit "$CONFIG"
fi
names=()
[[ -z $listed ]] || mapfile -t names <<<"$listed"

waiting=("${names[@]}")
# at_bound can run inside a gh call whose stderr is redirected, so it writes to the script's own stderr.
exec 3>&2
at_bound() {
  if ((${#names[@]})); then
    local list
    list=$(printf '%s, ' "${waiting[@]}")
    echo "ci-wait.sh: bound ${bound}s reached; required checks absent or pending: ${list%, }" >&3
  else
    echo "ci-wait.sh: bound ${bound}s reached; checks still pending" >&3
  fi
  exit 124
}

bounded_gh() {
  if [[ -z $bound ]]; then
    gh "$@"
    return
  fi
  local left=$((bound - SECONDS))
  ((left > 0)) || at_bound
  timeout "$left" gh "$@"
  local code=$?
  ((code != 124)) || at_bound
  return "$code"
}

errs=$(mktemp)
out=$(mktemp)
trap 'rm -f "$errs" "$out"' EXIT

bounded_gh pr checks "$pr" --repo "$repo" --watch --fail-fast --interval "$interval" 2>"$errs"
code=$?
cat "$errs" >&2
if ((code != 0)); then
  if ! ((${#names[@]})) || ! grep -q "no checks reported" "$errs"; then
    exit "$code"
  fi
fi
((${#names[@]})) || exit 0

while :; do
  bounded_gh pr checks "$pr" --repo "$repo" --json name,workflow,bucket >"$out" 2>"$errs"
  # Prints the names still absent or pending, one per line; exit 1 when one failed or gh printed no list.
  left=$(python3 - "$out" "$errs" "${names[@]}" <<'PY'
import json, sys

out, errs, names = sys.argv[1], sys.argv[2], sys.argv[3:]
text = open(out).read()
if not text.strip() and "no checks reported" in open(errs).read():
    entries = []
else:
    try:
        entries = json.loads(text)
    except ValueError:
        entries = None
if not isinstance(entries, list) or not all(isinstance(e, dict) for e in entries):
    sys.stderr.write(open(errs).read())
    print("ci-wait.sh: gh pr checks --json printed no list of checks", file=sys.stderr)
    sys.exit(1)
failed, waiting = [], []
for name in names:
    buckets = [e.get("bucket") for e in entries if name in (e.get("name"), e.get("workflow"))]
    bad = sorted({b for b in buckets if b in ("fail", "cancel", "skipping")})
    if bad:
        failed.append(f"{name} ({', '.join(bad)})")
    elif not buckets or any(b != "pass" for b in buckets):
        waiting.append(name)
if failed:
    print("ci-wait.sh: required check failed: " + "; ".join(failed), file=sys.stderr)
    sys.exit(1)
for name in waiting:
    print(name)
PY
  ) || exit 1
  [[ -n $left ]] || exit 0
  mapfile -t waiting <<<"$left"
  pause=$interval
  if [[ -n $bound ]]; then
    ((bound - SECONDS > 0)) || at_bound
    ((pause < bound - SECONDS)) || pause=$((bound - SECONDS))
  fi
  sleep "$pause"
done

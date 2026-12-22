#!/usr/bin/env bash
# One manager per project: a lock both interactive /code-factory:manage sessions and drive-loop.sh
# take, which also records the manager's current phase for the status display.
#
#   lock.sh acquire <PROJECT_DIR> <mode> [--force]
#       Prints "ACQUIRED" (exit 0), or "HELD <holder summary>" (exit 3) when another live manager
#       holds it. --force takes it over from a live holder (only when the owner says so).
#       Re-acquiring a lock you already hold just updates the mode.
#   lock.sh acquire <PROJECT_DIR> <mode> --wait [timeout-seconds]
#       acquire that, from an interactive session (CODE_FACTORY_DRIVE_PASS not 1) refused by a live
#       drive-loop holder (the "HELD drive ..." line), waits for the loop to hand the lock over.
#       Against any other holder, or under a drive pass, it is plain acquire: "HELD ..." (exit 3)
#       at once. Each attempt is a separate `lock.sh acquire` run; nothing is held between them.
#       While waiting it keeps a yield request (below) fresh, so the loop ends before its next pass.
#       Exits: "ACQUIRED" (exit 0); on timeout, the last "HELD <holder summary>" line (exit 3);
#       any other acquire exit stops the wait at once with that code and acquire's error output;
#       bad arguments, or --wait with --force, print a usage line (exit 2). Stderr: one line on
#       the first refusal naming the holder, then one every 60 seconds with the time waited.
#       The timeout is whole seconds (default 3600); at the deadline one last attempt is made.
#       The sleep between attempts is the smallest of $CODE_FACTORY_LOCK_POLL (positive integer
#       seconds, default 5), the time left, and half of $CODE_FACTORY_LOCK_LEASE.
#   lock.sh yield-requested <PROJECT_DIR>
#       Exit 0 when a live yield request exists for the project, 3 when none does; neither prints
#       anything. Exit 2, with a usage line or error on stderr, on bad arguments or a
#       $CODE_FACTORY_LOCK_LEASE that is not a positive integer. The request is
#       drive-<hash>.yield beside the lock files; it is
#       live while its mtime is less than $CODE_FACTORY_LOCK_LEASE seconds old, so a waiter killed
#       without cleanup stops counting within a lease. A waiter removes it when it exits. Two
#       waiters on one project share the file: the first to exit removes it until the other's
#       next attempt writes it again.
#   lock.sh phase <PROJECT_DIR> <text>   Records the current phase. Exit 3 if you do not hold it.
#   lock.sh release <PROJECT_DIR>        Drops the lock if you hold it (or its lease ran out).
#   lock.sh status [<PROJECT_DIR>]       Prints one JSON line per live lock (all projects, or one).
#   lock.sh renew <owner>                Extends the lease on every lock <owner> holds.
#   lock.sh end <owner>                  Drops every lock <owner> holds.
#
# Design lane: `lock.sh acquire|phase|release|status --lane design <PROJECT_DIR> ...` works the same on
# a second lock per project, held by a `design-ahead` session (pipelines/milestone.md, Design ahead)
# beside the manager lock: the two never refuse each other, and two design-lane holders refuse each
# other as two managers do. Its file is manager-<hash>-design.json and its JSON has "lane": "design"
# (a manager lock has no "lane" key). Acquiring it is interactive-only: under a drive owner
# ($CODE_FACTORY_LOCK_OWNER) or CODE_FACTORY_DRIVE_PASS=1 it prints an error (exit 2), and --wait with
# --lane prints the --wait usage line (exit 2). A lane other than `design`, or --lane before another
# subcommand, prints a usage line (exit 2). `status <PROJECT_DIR>` prints only the manager lock and
# `status --lane design <PROJECT_DIR>` only the lane lock; `status` with no project prints both kinds
# for every project, and renew and end cover both.
#
# The holder is an owner ID, not a process: $CODE_FACTORY_LOCK_OWNER (drive-loop.sh sets its own, so
# every pass shares the loop's lock), else $CLAUDE_CODE_SESSION_ID. A lock is a lease: it is live
# while its owner renewed it in the last $CODE_FACTORY_LOCK_LEASE seconds (default 60). The plugin's
# hooks module renews this session's locks every 10 seconds and ends them when the session ends;
# drive-loop.sh renews its own. No process check is involved, so a sandboxed Bash call (its own PID
# namespace) and the session outside it agree on every lock. A lapsed lease that nobody took over
# comes back on the owner's next renew or phase (a machine that slept).
# A drive-loop pass (CODE_FACTORY_DRIVE_PASS=1) works under the loop's lock; its release leaves it to
# the loop.
# Lock files: ${XDG_STATE_HOME:-~/.local/state}/code-factory/manager-<hash of PROJECT_DIR>.json
# (hash: the first 16 hex digits of the SHA-1 of the project's real path, as drive-loop.sh keys its
# drive-<hash>.* files).
set -euo pipefail

state=${XDG_STATE_HOME:-$HOME/.local/state}/code-factory
mkdir -p "$state"

owner=${CODE_FACTORY_LOCK_OWNER:-${CLAUDE_CODE_SESSION_ID:-}}
kind=interactive
[[ -n ${CODE_FACTORY_LOCK_OWNER:-} ]] && kind=drive

cmd=${1:-}
shift || true

lane=""
if [[ ${1:-} == --lane ]]; then
  lane=${2:-}
  if [[ $lane != design ]] || [[ ! $cmd =~ ^(acquire|phase|release|status)$ ]]; then
    echo "usage: lock.sh acquire|phase|release|status --lane design <PROJECT_DIR> ..." >&2
    exit 2
  fi
  shift 2
fi

positive_int() {
  local v=${!1:-$2}
  if ! [[ $v =~ ^[0-9]+$ ]] || (( 10#$v < 1 )); then
    echo "lock.sh: $1 must be a positive integer, got '${!1:-}'" >&2
    exit 2
  fi
  echo $(( 10#$v ))
}

yield_file() {
  echo "$state/drive-$(printf '%s' "$(realpath "$1")" | sha1sum | cut -c1-16).yield"
}

if [[ $cmd == yield-requested ]]; then
  if [[ $# -ne 1 || -z $1 ]]; then
    echo "usage: lock.sh yield-requested <PROJECT_DIR>" >&2
    exit 2
  fi
  lease=$(positive_int CODE_FACTORY_LOCK_LEASE 60)
  file=$(yield_file "$1")
  mtime=$(stat -c %Y "$file" 2>/dev/null) || exit 3
  (( $(date +%s) - mtime < lease )) || exit 3
  exit 0
fi

waiting=false
if [[ $cmd == acquire ]]; then
  for arg in "$@"; do
    [[ $arg != --wait ]] || waiting=true
  done
fi

if $waiting; then
  wait_usage() {
    echo "usage: lock.sh acquire <PROJECT_DIR> <mode> --wait [timeout-seconds]" >&2
    exit 2
  }
  [[ -z $lane ]] || wait_usage
  [[ $# -ge 3 && $# -le 4 && -n $1 && -n $2 && $2 != --* && $3 == --wait ]] || wait_usage
  timeout=${4:-3600}
  [[ $timeout =~ ^[0-9]+$ ]] || wait_usage
  timeout=$((10#$timeout))
  poll=$(positive_int CODE_FACTORY_LOCK_POLL 5)
  lease=$(positive_int CODE_FACTORY_LOCK_LEASE 60)
  # Milliseconds from GNU date: bash 4 has no EPOCHREALTIME, and a whole-second clock can end the
  # wait almost a second early.
  now_ms() { echo $(( $(date +%s%N) / 1000000 )); }
  start=$(now_ms)
  deadline=$(( start + timeout * 1000 ))
  note_at=0
  yield=""
  sleeper=""
  while :; do
    if out=$(bash "${BASH_SOURCE[0]}" acquire "$1" "$2"); then
      printf '%s\n' "$out"
      exit 0
    else
      rc=$?
    fi
    (( rc == 3 )) || exit "$rc"
    if [[ ${CODE_FACTORY_DRIVE_PASS:-} == 1 || $out != "HELD drive "* ]]; then
      printf '%s\n' "$out"
      exit 3
    fi
    if [[ -z $yield ]]; then
      yield=$(yield_file "$1")
      trap 'rm -f "$yield"; [[ -z $sleeper ]] || kill "$sleeper" 2>/dev/null || true' EXIT
      trap 'exit 129' HUP
      trap 'exit 130' INT
      trap 'exit 143' TERM
    fi
    touch "$yield"
    now=$(now_ms)
    if (( note_at == 0 )); then
      echo "lock.sh: waiting up to ${timeout}s for the manager lock; asked the drive loop to stop" \
        "after its current pass: ${out#HELD }" >&2
      note_at=$(( now + 60000 ))
    elif (( now >= note_at )); then
      echo "lock.sh: still waiting for the manager lock after $(( (now - start) / 1000 ))s:" \
        "${out#HELD }" >&2
      note_at=$(( note_at + 60000 ))
    fi
    left=$(( deadline - now ))
    if (( left <= 0 )); then
      printf '%s\n' "$out"
      exit 3
    fi
    nap=$(( poll * 1000 ))
    (( left >= nap )) || nap=$left
    (( lease * 500 >= nap )) || nap=$(( lease * 500 ))
    # In the background so a TERM trap runs at once rather than after the sleep.
    sleep "$(( nap / 1000 )).$(printf '%03d' $(( nap % 1000 )))" &
    sleeper=$!
    wait "$sleeper"
    sleeper=""
  done
fi

if [[ -n $lane && $cmd == acquire && ( $kind == drive || ${CODE_FACTORY_DRIVE_PASS:-} == 1 ) ]]; then
  echo "lock.sh: the design lane is interactive-only; a drive cannot take it" >&2
  exit 2
fi

repo=""
if [[ $cmd == acquire && -n ${1:-} ]]; then
  repo=$(python3 "$(dirname "${BASH_SOURCE[0]}")/code-repo.py" "$1")
fi

exec 8> "$state/manager.mutex"   # serializes check-then-write across callers
flock 8

python3 - "$cmd" "$state" "$owner" "$kind" "${CLAUDE_CODE_SESSION_ID:-}" "$repo" "$lane" "$@" <<'PY'
import hashlib, json, os, sys, time

cmd, state, owner, kind, session, repo, lane, *args = sys.argv[1:]
now = time.strftime("%Y-%m-%dT%H:%M:%S%z")
epoch = int(time.time())
LEASE = int(os.environ.get("CODE_FACTORY_LOCK_LEASE", "60"))
PASS = os.environ.get("CODE_FACTORY_DRIVE_PASS") == "1"

def path_for(project):
    project = os.path.realpath(project)
    key = hashlib.sha1(project.encode()).hexdigest()[:16] + ("-" + lane if lane else "")
    return project, os.path.join(state, "manager-%s.json" % key)

def all_paths():
    return [os.path.join(state, n) for n in sorted(os.listdir(state))
            if n.startswith("manager-") and n.endswith(".json")]

def load(path):
    try:
        with open(path) as f:
            lock = json.load(f)
    except (OSError, ValueError):
        return None
    return lock if isinstance(lock, dict) and lock.get("owner") else None   # ignores pre-lease locks

def live(lock):
    return lock is not None and epoch - lock.get("renewedEpoch", 0) < LEASE

def mine(lock):
    return lock is not None and lock["owner"] == owner

def save(path, lock, phase_update=True):
    lock["renewedEpoch"] = epoch
    if phase_update:
        lock["updatedEpoch"] = epoch
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(lock, f)
    os.replace(tmp, path)

def summary(lock):
    return "%s manager (owner %s), mode %s, phase %r, updated %s" % (
        lock.get("kind"), lock["owner"], lock.get("mode"), lock.get("phase"), lock.get("updated"))

def need(n, usage, who=False):
    if len(args) < n:
        print("usage: lock.sh " + usage, file=sys.stderr)
        sys.exit(2)
    if who and not owner:
        print("lock.sh: no owner: CLAUDE_CODE_SESSION_ID is unset; run it from a Claude Code session",
              file=sys.stderr)
        sys.exit(2)

def lapsed_warning(lock):
    if kind == "interactive" and not live(lock):
        print("lock.sh: warning: this lock's lease lapsed (not renewed for %ds). The code-factory hooks "
              "module renews it; check that the plugin's hooks are loaded."
              % (epoch - lock.get("renewedEpoch", 0)), file=sys.stderr)

if cmd == "acquire":
    need(2, "acquire <PROJECT_DIR> <mode> [--force]", who=True)
    project, path = path_for(args[0])
    lock = load(path)
    if live(lock) and not mine(lock) and "--force" not in args[2:]:
        print("HELD " + summary(lock))
        sys.exit(3)
    if mine(lock):
        lapsed_warning(lock)
        lock.update(mode=args[1], updated=now)
    else:
        lock = dict(project=project, slug=os.path.basename(project), repo=repo,
                    owner=owner, kind=kind, session=session,
                    mode=args[1], phase="starting", started=now, updated=now)
        if lane:
            lock["lane"] = lane
    save(path, lock)
    print("ACQUIRED")
elif cmd == "phase":
    need(2, "phase <PROJECT_DIR> <text>", who=True)
    _, path = path_for(args[0])
    lock = load(path)
    if not mine(lock):
        print("NOT HELD" + (": " + summary(lock) if live(lock) else ""))
        sys.exit(3)
    lapsed_warning(lock)
    lock.update(phase=" ".join(args[1:]), updated=now)
    if session:
        lock["session"] = session
    save(path, lock)
elif cmd == "release":
    need(1, "release <PROJECT_DIR>", who=True)
    _, path = path_for(args[0])
    lock = load(path)
    if PASS and mine(lock):
        print("RELEASED (kept by the drive loop)")
        sys.exit(0)
    if os.path.exists(path) and (lock is None or mine(lock) or not live(lock)):
        os.remove(path)
    print("RELEASED")
elif cmd in ("renew", "end"):
    need(1, cmd + " <owner>")
    for path in all_paths():
        lock = load(path)
        if lock is None or lock["owner"] != args[0]:
            continue
        if cmd == "end":
            os.remove(path)
        else:
            save(path, lock, phase_update=False)
elif cmd == "status":
    for path in [path_for(args[0])[1]] if args else all_paths():
        lock = load(path)
        if live(lock):
            print(json.dumps(lock))
else:
    print("usage: lock.sh acquire|phase|release|status|renew|end|yield-requested ...", file=sys.stderr)
    sys.exit(2)
PY

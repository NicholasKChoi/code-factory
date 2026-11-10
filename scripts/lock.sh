#!/usr/bin/env bash
# One manager per project: a lock both interactive /code-factory:manage sessions and drive-loop.sh
# take, which also records the manager's current phase for the status display.
#
#   lock.sh acquire <PROJECT_DIR> <mode> [--force]
#       Prints "ACQUIRED" (exit 0), or "HELD <holder summary>" (exit 3) when another live manager
#       holds it. --force takes it over from a live holder (only when the owner says so).
#       Re-acquiring a lock you already hold just updates the mode.
#   lock.sh phase <PROJECT_DIR> <text>   Records the current phase. Exit 3 if you do not hold it.
#   lock.sh release <PROJECT_DIR>        Drops the lock if you hold it (or its holder is dead).
#   lock.sh status [<PROJECT_DIR>]       Prints one JSON line per live lock (all projects, or one);
#                                        removes locks whose holder died.
#
# The holder is a process: $CODE_FACTORY_LOCK_PID (drive-loop.sh exports its own PID so every pass
# shares the loop's lock), else $CLAUDE_PID (the Claude Code session running the Bash call), else
# the parent shell. A lock is live while that PID runs with the same start time, so a crashed or
# closed session never blocks the next one. An interactive lock not updated for
# $CODE_FACTORY_LOCK_STALE seconds (default 10800) is also stale: an interrupted session left open.
# A drive-loop pass (CODE_FACTORY_DRIVE_PASS=1) works under the loop's lock: acquire and phase
# update it without checking the holder's start time (a sandboxed pass may not see the loop's
# process), and release leaves it to the loop.
# Lock files: ${XDG_STATE_HOME:-~/.local/state}/code-factory/manager-<hash of PROJECT_DIR>.json
set -euo pipefail

state=${XDG_STATE_HOME:-$HOME/.local/state}/code-factory
mkdir -p "$state"

holder=${CODE_FACTORY_LOCK_PID:-${CLAUDE_PID:-$PPID}}
kind=interactive
[[ -n ${CODE_FACTORY_LOCK_PID:-} ]] && kind=drive

cmd=${1:-}
shift || true

repo=""
if [[ $cmd == acquire && -n ${1:-} ]]; then
  repo=$(dirname "$(git -C "$1" rev-parse --path-format=absolute --git-common-dir)")
fi

exec 8> "$state/manager.mutex"   # serializes check-then-write across callers
flock 8

python3 - "$cmd" "$state" "$holder" "$kind" "${CLAUDE_CODE_SESSION_ID:-}" "$repo" "$@" <<'PY'
import hashlib, json, os, sys, time

cmd, state, holder, kind, session, repo, *args = sys.argv[1:]
holder = int(holder)
now = time.strftime("%Y-%m-%dT%H:%M:%S%z")

def start_time(pid):
    try:
        with open(f"/proc/{pid}/stat") as f:
            return f.read().rsplit(")", 1)[1].split()[19]
    except OSError:
        return None

def path_for(project):
    project = os.path.realpath(project)
    return project, os.path.join(state, "manager-%s.json" % hashlib.sha1(project.encode()).hexdigest()[:16])

def load(path):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None

STALE = int(os.environ.get("CODE_FACTORY_LOCK_STALE", "10800"))

PASS = os.environ.get("CODE_FACTORY_DRIVE_PASS") == "1"

def loop_lock(lock):
    return PASS and lock is not None and lock.get("kind") == "drive" and lock["pid"] == holder

def live(lock):
    if loop_lock(lock):
        return True
    if lock is None or start_time(lock["pid"]) != lock.get("pidStart"):
        return False
    return lock.get("kind") != "interactive" or time.time() - lock.get("updatedEpoch", 0) < STALE

def mine(lock):
    if loop_lock(lock):
        return True
    return lock is not None and lock["pid"] == holder and lock.get("pidStart") == start_time(holder)

def save(path, lock):
    lock["updatedEpoch"] = int(time.time())
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(lock, f)
    os.replace(tmp, path)

def summary(lock):
    return "%s manager pid %d (session %s), mode %s, phase %r, updated %s" % (
        lock.get("kind"), lock["pid"], lock.get("session") or "-", lock.get("mode"),
        lock.get("phase"), lock.get("updated"))

def need(n, usage):
    if len(args) < n:
        print("usage: lock.sh " + usage, file=sys.stderr)
        sys.exit(2)

if cmd == "acquire":
    need(2, "acquire <PROJECT_DIR> <mode> [--force]")
    project, path = path_for(args[0])
    lock = load(path)
    if live(lock) and not mine(lock) and "--force" not in args[2:]:
        print("HELD " + summary(lock))
        sys.exit(3)
    if PASS and lock is None:
        print("ACQUIRED")   # the loop dropped its lock; never write one with the wrong start time
        sys.exit(0)
    if mine(lock):
        lock.update(mode=args[1], updated=now)
    else:
        lock = dict(project=project, slug=os.path.basename(project),
                    repo=repo,
                    pid=holder, pidStart=start_time(holder), kind=kind, session=session,
                    mode=args[1], phase="starting", started=now, updated=now)
    save(path, lock)
    print("ACQUIRED")
elif cmd == "phase":
    need(2, "phase <PROJECT_DIR> <text>")
    _, path = path_for(args[0])
    lock = load(path)
    if not mine(lock):
        print("NOT HELD" + (": " + summary(lock) if live(lock) else ""))
        sys.exit(3)
    lock.update(phase=" ".join(args[1:]), updated=now)
    if session:
        lock["session"] = session
    save(path, lock)
elif cmd == "release":
    need(1, "release <PROJECT_DIR>")
    _, path = path_for(args[0])
    lock = load(path)
    if loop_lock(lock):
        print("RELEASED (kept by the drive loop)")
        sys.exit(0)
    if lock is not None and (mine(lock) or not live(lock)):
        os.remove(path)
    print("RELEASED")
elif cmd == "status":
    paths = [path_for(args[0])[1]] if args else [
        os.path.join(state, n) for n in sorted(os.listdir(state))
        if n.startswith("manager-") and n.endswith(".json")]
    for path in paths:
        lock = load(path)
        if lock is None:
            continue
        if not live(lock):
            os.remove(path)
            continue
        print(json.dumps(lock))
else:
    print("usage: lock.sh acquire|phase|release|status ...", file=sys.stderr)
    sys.exit(2)
PY

#!/usr/bin/env bash
# One manager per project: a lock both interactive /code-factory:manage sessions and drive-loop.sh
# take, which also records the manager's current phase for the status display.
#
#   lock.sh acquire <PROJECT_DIR> <mode> [--force]
#       Prints "ACQUIRED" (exit 0), or "HELD <holder summary>" (exit 3) when another live manager
#       holds it. --force takes it over from a live holder (only when the owner says so).
#       Re-acquiring a lock you already hold just updates the mode.
#   lock.sh phase <PROJECT_DIR> <text>   Records the current phase. Exit 3 if you do not hold it.
#   lock.sh release <PROJECT_DIR>        Drops the lock if you hold it (or its lease ran out).
#   lock.sh status [<PROJECT_DIR>]       Prints one JSON line per live lock (all projects, or one).
#   lock.sh renew <owner>                Extends the lease on every lock <owner> holds.
#   lock.sh end <owner>                  Drops every lock <owner> holds.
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
set -euo pipefail

state=${XDG_STATE_HOME:-$HOME/.local/state}/code-factory
mkdir -p "$state"

owner=${CODE_FACTORY_LOCK_OWNER:-${CLAUDE_CODE_SESSION_ID:-}}
kind=interactive
[[ -n ${CODE_FACTORY_LOCK_OWNER:-} ]] && kind=drive

cmd=${1:-}
shift || true

repo=""
if [[ $cmd == acquire && -n ${1:-} ]]; then
  repo=$(dirname "$(git -C "$1" rev-parse --path-format=absolute --git-common-dir)")
fi

exec 8> "$state/manager.mutex"   # serializes check-then-write across callers
flock 8

python3 - "$cmd" "$state" "$owner" "$kind" "${CLAUDE_CODE_SESSION_ID:-}" "$repo" "$@" <<'PY'
import hashlib, json, os, sys, time

cmd, state, owner, kind, session, repo, *args = sys.argv[1:]
now = time.strftime("%Y-%m-%dT%H:%M:%S%z")
epoch = int(time.time())
LEASE = int(os.environ.get("CODE_FACTORY_LOCK_LEASE", "60"))
PASS = os.environ.get("CODE_FACTORY_DRIVE_PASS") == "1"

def path_for(project):
    project = os.path.realpath(project)
    return project, os.path.join(state, "manager-%s.json" % hashlib.sha1(project.encode()).hexdigest()[:16])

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
    print("usage: lock.sh acquire|phase|release|status|renew|end ...", file=sys.stderr)
    sys.exit(2)
PY

#!/usr/bin/env bash
# Starts, checks, and stops a dev server for an agent, so agents never hand-roll `&`, sleep loops,
# or pkill (each of which stops for the owner's approval or is blocked outright).
#
#   serve.sh start <dir> <port> <command string> [timeout-seconds]
#       Runs the command through run-command.py in its own process group, logs to $STATE/<port>.log,
#       and waits (default 120s) until 127.0.0.1:<port> accepts connections. Prints the URL and the
#       log path. Exits 1, stopping the server and printing the log tail, if it dies or times out.
#   serve.sh stop <port>     Kills the process group started for <port>; confirms the port is free.
#   serve.sh status <port>   Prints running or stopped.
#
# $STATE is ${CODE_FACTORY_SERVE_DIR:-${XDG_STATE_HOME:-$HOME/.local/state}/code-factory/serve}, the
# per-user dir, so sessions with different TMPDIRs see the same servers.
set -euo pipefail

state=${CODE_FACTORY_SERVE_DIR:-${XDG_STATE_HOME:-$HOME/.local/state}/code-factory/serve}
mkdir -p "$state" || { echo "serve.sh: cannot create state dir $state" >&2; exit 1; }
here=$(cd "$(dirname "$0")" && pwd)

listening() { (exec 3<>"/dev/tcp/127.0.0.1/$1") 2>/dev/null; }
alive() { [[ -f "$state/$1.pid" ]] && kill -0 "$(cat "$state/$1.pid")" 2>/dev/null; }

stop() {
  local port=$1 pid
  if [[ -f "$state/$port.pid" ]]; then
    pid=$(cat "$state/$port.pid")
    kill -TERM -- "-$pid" 2>/dev/null || true
    for _ in $(seq 1 20); do kill -0 "$pid" 2>/dev/null || break; sleep 0.5; done
    kill -KILL -- "-$pid" 2>/dev/null || true
    rm -f "$state/$port.pid"
  fi
  for _ in $(seq 1 20); do listening "$port" || { echo "stopped: port $port free"; return 0; }; sleep 0.5; done
  echo "port $port still in use by a process serve.sh did not start" >&2
  return 1
}

case ${1:-} in
  start)
    [[ $# -ge 4 ]] || { echo "usage: serve.sh start <dir> <port> <command> [timeout]" >&2; exit 2; }
    dir=$2 port=$3 cmd=$4 limit=${5:-120}
    if alive "$port"; then echo "already running: http://127.0.0.1:$port (log $state/$port.log)"; exit 0; fi
    if listening "$port"; then echo "port $port already in use by another process" >&2; exit 1; fi
    log="$state/$port.log"
    setsid python3 "$here/run-command.py" "$dir" "$cmd" >"$log" 2>&1 < /dev/null &
    echo $! > "$state/$port.pid"
    for _ in $(seq 1 "$limit"); do
      if listening "$port"; then echo "running: http://127.0.0.1:$port (log $log)"; exit 0; fi
      if ! alive "$port"; then
        echo "server exited before listening on $port; log tail:" >&2; tail -20 "$log" >&2
        rm -f "$state/$port.pid"; exit 1
      fi
      sleep 1
    done
    echo "timed out after ${limit}s waiting for port $port; log tail:" >&2; tail -20 "$log" >&2
    stop "$port" >/dev/null || true
    exit 1
    ;;
  stop)
    [[ $# -eq 2 ]] || { echo "usage: serve.sh stop <port>" >&2; exit 2; }
    stop "$2"
    ;;
  status)
    [[ $# -eq 2 ]] || { echo "usage: serve.sh status <port>" >&2; exit 2; }
    if alive "$2"; then echo running; else echo stopped; fi
    ;;
  *)
    echo "usage: serve.sh start|stop|status ..." >&2; exit 2
    ;;
esac

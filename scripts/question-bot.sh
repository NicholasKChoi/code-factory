#!/usr/bin/env bash
# Runs the Discord question bot (bot/run.py) in the background: one process serves every registered
# board, and a wrapper restarts it if it exits.
# Usage: question-bot.sh start [QUESTIONS.md]   register the board, then start or restart the bot
#        question-bot.sh stop | status
#        question-bot.sh forget <QUESTIONS.md>  stop serving a board
# Settings come from ~/.config/code-factory/discord.env (see README). discord.py is installed into
# ~/.local/share/code-factory/bot-venv on first start, with uv when present.
set -euo pipefail

root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
state=${XDG_STATE_HOME:-$HOME/.local/state}/code-factory
venv=${XDG_DATA_HOME:-$HOME/.local/share}/code-factory/bot-venv
env_file=${CODE_FACTORY_DISCORD_ENV:-$HOME/.config/code-factory/discord.env}
boards=$state/bot-boards   # one absolute QUESTIONS.md path per line
pidfile=$state/bot.pid
sigfile=$state/bot.signature
log=$state/bot.log
mkdir -p "$state"
touch "$boards"

running() { [[ -f $pidfile ]] && kill -0 "$(cat "$pidfile")" 2>/dev/null; }

stop() {
  if running; then
    kill -- "-$(cat "$pidfile")" 2>/dev/null || kill "$(cat "$pidfile")"
  fi
  rm -f "$pidfile" "$sigfile"
}

ensure_venv() {
  local req=$root/bot/requirements.txt stamp=$venv/.requirements
  if [[ -x $venv/bin/python ]] && cmp -s "$req" "$stamp"; then
    return
  fi
  if command -v uv >/dev/null; then
    [[ -x $venv/bin/python ]] || uv venv -q "$venv"
    uv pip install -q --python "$venv/bin/python" -r "$req"
  else
    [[ -x $venv/bin/python ]] || python3 -m venv "$venv"
    "$venv/bin/python" -m pip install -q -r "$req"
  fi
  cp "$req" "$stamp"
}

start() {
  if [[ ! -s $env_file ]]; then
    echo "no settings at $env_file; see the README section on Discord" >&2
    exit 1
  fi
  mapfile -t list < <(while read -r b; do [[ -f $b ]] && echo "$b"; done < "$boards" | sort -u)
  printf '%s\n' "${list[@]}" > "$boards"
  if (( ${#list[@]} == 0 )); then
    echo "no boards registered; pass a QUESTIONS.md path" >&2
    exit 1
  fi
  # Restart when the board set or the plugin version (its path) changed; otherwise leave it running.
  sig=$(printf '%s\n' "$root" "${list[@]}" | sha1sum | cut -c1-16)
  if running && [[ $(cat "$sigfile" 2>/dev/null) == "$sig" ]]; then
    echo "running (pid $(cat "$pidfile")), ${#list[@]} board(s)"
    return
  fi
  stop
  ensure_venv
  setsid bash -c '
    while :; do
      "$0" "$1/bot/run.py" "${@:2}"
      echo "bot exited with $?; restarting in 10s"
      sleep 10
    done' "$venv/bin/python" "$root" "${list[@]}" >> "$log" 2>&1 < /dev/null &
  echo $! > "$pidfile"
  echo "$sig" > "$sigfile"
  echo "started (pid $!), ${#list[@]} board(s); log: $log"
}

case ${1:-} in
  start)
    if [[ -n ${2:-} ]]; then
      b=$(realpath "$2")
      [[ -f $b ]] || { echo "no such board: $b" >&2; exit 1; }
      grep -qxF "$b" "$boards" || echo "$b" >> "$boards"
    fi
    start ;;
  stop) stop; echo "stopped" ;;
  status)
    if running; then echo "running (pid $(cat "$pidfile"))"; else echo "not running"; fi
    cat "$boards" ;;
  forget)
    b=$(realpath "${2:?board path}")
    grep -vxF "$b" "$boards" > "$boards.tmp" || true
    mv "$boards.tmp" "$boards"
    if [[ -s $boards ]]; then start; else stop; echo "stopped (no boards left)"; fi ;;
  *) sed -n '2,8p' "$0" | sed 's/^# \{0,1\}//' >&2; exit 1 ;;
esac

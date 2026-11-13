#!/usr/bin/env bash
# Runs the Discord question bot (bot/run.py) in the background: one process serves every registered
# board, and a wrapper restarts it if it exits.
# Usage: question-bot.sh start [QUESTIONS.md]   register the board, then start or restart the bot
#        question-bot.sh stop | status
#        question-bot.sh forget <QUESTIONS.md>  stop serving a board
# Settings come from ~/.config/code-factory/discord.env (see docs/guide.md). discord.py is installed into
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
botlock=$state/bot.lock   # held by the running bot's wrapper, whatever PID namespace started it
mkdir -p "$state"
touch "$boards"

# The bot runs while its lock is held. The pid file alone can lie: a start from a sandboxed session
# records a PID from that session's namespace.
running() { ! flock -n "$botlock" true; }
# The recorded PID, only when it is this plugin's bot wrapper in this namespace.
bot_pid() {
  local pid
  pid=$(cat "$pidfile" 2>/dev/null) || return 1
  [[ $pid =~ ^[0-9]+$ ]] && tr '\0' ' ' 2>/dev/null < "/proc/$pid/cmdline" | grep -q 'bot/run.py' ||
    return 1
  echo "$pid"
}

stop() {
  local pid i
  if pid=$(bot_pid); then
    kill -- "-$pid" 2>/dev/null || kill "$pid" 2>/dev/null || true
  fi
  for ((i = 0; i < 50; i++)); do running || break; sleep 0.1; done
  if running; then
    echo "the bot runs outside this session's view (log $log); stop it with question-bot.sh stop from a normal shell" >&2
    return 1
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
    echo "no settings at $env_file; see docs/guide.md in the code-factory plugin, Answering questions from Discord" >&2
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
    echo "running (pid $(bot_pid || echo '?')), ${#list[@]} board(s)"
    return
  fi
  stop || exit 1
  ensure_venv
  local from
  from=$(( $(stat -c %s "$log" 2>/dev/null || echo 0) + 1 ))
  setsid bash -c '
    flock -n 7 || exit 0
    trap '\''echo "$(date "+%F %T") bot wrapper stopped by a signal"; exit 0'\'' TERM HUP INT
    while :; do
      "$0" "$1/bot/run.py" "${@:2}"
      rc=$?
      echo "$(date "+%F %T") bot exited with $rc; restarting in 10s"
      sleep 10
    done' "$venv/bin/python" "$root" "${list[@]}" >> "$log" 2>&1 < /dev/null 7> "$botlock" &
  echo $! > "$pidfile"
  echo "$sig" > "$sigfile"
  # Report success only once the bot logs in; a bot that cannot reach Discord fails here.
  local i new
  for ((i = 0; i < ${CODE_FACTORY_BOT_LOGIN_WAIT:-45}; i++)); do
    sleep 1
    new=$(tail -c "+$from" "$log" 2>/dev/null || true)
    if grep -q 'logged in as' <<< "$new"; then
      echo "started (pid $(bot_pid || echo '?')), ${#list[@]} board(s); log: $log"
      if [[ -n ${HTTPS_PROXY:-${https_proxy:-${ALL_PROXY:-${all_proxy:-}}}} ]]; then
        echo "note: it reaches Discord through this session's proxy and loses Discord when the session ends; for a long-lived bot, start it from a normal shell"
      fi
      return
    fi
    grep -q 'bot exited with' <<< "$new" && break
  done
  stop || true
  echo "the bot did not log in to Discord (log: $log):" >&2
  grep -E 'Error|exited' <<< "${new:-}" | tail -3 >&2 || true
  echo "in a sandboxed session the bot reaches Discord only through the HTTPS_PROXY the sandbox sets, and the sandbox must allow discord.com, gateway.discord.gg, *.discord.gg, cdn.discordapp.com; otherwise run question-bot.sh start from a normal shell" >&2
  exit 1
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
    if ! running; then echo "not running"
    elif pid=$(bot_pid); then echo "running (pid $pid)"
    else echo "running (started from another session; log $log)"; fi
    cat "$boards" ;;
  forget)
    b=$(realpath "${2:?board path}")
    grep -vxF "$b" "$boards" > "$boards.tmp" || true
    mv "$boards.tmp" "$boards"
    if [[ -s $boards ]]; then start; else stop; echo "stopped (no boards left)"; fi ;;
  *) sed -n '2,8p' "$0" | sed 's/^# \{0,1\}//' >&2; exit 1 ;;
esac

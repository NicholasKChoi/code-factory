#!/usr/bin/env bash
# Runs the Discord question bot (bot/run.py) in the background: one process serves every registered
# board (or, after start --only, one board), and a wrapper restarts it if it exits.
# Usage: question-bot.sh start [[--respect-manual] [--only] QUESTIONS.md]
#                                               register the board, then start or restart the bot;
#                                               with --respect-manual, when the PROJECT.md beside the
#                                               board sets questionBot: manual, register and start nothing;
#                                               with --only, serve just that board and leave the registry
#                                               alone (refused with exit 1 while the service is installed);
#                                               start --respect-manual leaves a running --only bot alone
#                                               (it registers the board, and prints skipped: for another
#                                               board) until a plain start, forget, stop, or install-service
#                                               ends the --only run, or the bot dies
#        question-bot.sh stop | status
#        question-bot.sh forget <QUESTIONS.md>  stop serving a board
#        question-bot.sh install-service | uninstall-service
#                                               run the bot as a systemd user service (Linux), which
#                                               starts at login (or boot, with linger) and restarts it
#        question-bot.sh run                    the bot in the foreground; what the service runs
# With the service installed and enabled, start restarts it through systemctl instead of starting its
# own copy; with it installed but not enabled, start runs its own copy, and replaces a mismatched own
# copy itself.
# Exit codes of start, and of forget while boards remain: 0 started, already running, or skipped;
# 1 failure; 4 the service is installed but this session cannot reach the systemd user manager, so
# nothing was started or stopped: a normal-shell: line, then the command to run from a shell outside
# Claude Code;
# 5 the service is installed and reachable but not enabled, and the running bot is the service's own
# process (systemd reports the unit's main PID as the PID in bot.pid) and does not match this start
# (board set, plugin path, or committed bot/ code), so start cannot restart it: the running bot, bot.pid, and bot.signature are left as they are (the board registry keeps this call's change), and
# stdout holds a needs-you: line, then the enable command on the next line, to run once from a shell
# outside Claude Code so later starts restart the bot themselves. A unit that is stopped, or whose main
# process is not the recorded bot (it fails on the bot lock another copy holds), does not count.
# When the main PID query fails, start stops nothing and exits 1.
# Settings come from ~/.config/code-factory/discord.env (see docs/guide.md). discord.py is installed into
# ~/.local/share/code-factory/bot-venv on first start, with uv when present.
set -euo pipefail

root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
state=${XDG_STATE_HOME:-$HOME/.local/state}/code-factory
venv=${XDG_DATA_HOME:-$HOME/.local/share}/code-factory/bot-venv
env_file=${CODE_FACTORY_DISCORD_ENV:-$HOME/.config/code-factory/discord.env}
boards=$state/bot-boards   # one absolute QUESTIONS.md path per line
only_board=                # set by start --only: the one board served instead of the registry
unit=code-factory-bot.service
unit_file=${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user/$unit
pidfile=$state/bot.pid
sigfile=$state/bot.signature
onlyfile=$state/bot.only   # the board of the running bot, when start --only started it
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
  [[ $pid =~ ^[0-9]+$ ]] && grep -qaF 'bot/run.py' "/proc/$pid/cmdline" 2>/dev/null || return 1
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
  rm -f "$pidfile" "$sigfile" "$onlyfile"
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

# Prints the board the running bot serves under start --only. A record left by a dead bot is cleared.
only_run() {
  if running && [[ -s $onlyfile ]]; then cat "$onlyfile"; else rm -f "$onlyfile"; return 1; fi
}

# Loads the settings check and the served boards (the registry, or only_board) into list; sets sig.
boards_list() {
  if [[ ! -s $env_file ]]; then
    echo "no settings at $env_file; see docs/guide.md in the code-factory plugin, Answering questions from Discord" >&2
    exit 1
  fi
  if [[ -n $only_board ]]; then
    list=("$only_board")
  else
    mapfile -t list < <(while read -r b; do [[ -f $b ]] && echo "$b"; done < "$boards" | sort -u)
    printf '%s\n' "${list[@]}" > "$boards"
    if (( ${#list[@]} == 0 )); then
      echo "no boards registered; pass a QUESTIONS.md path" >&2
      exit 1
    fi
  fi
  # The bot restarts when the board set, the plugin path, or the committed bot/ tree changed: a pull
  # keeps the path, so the path alone misses new bot code. Empty outside a git checkout.
  local botTree
  botTree=$(git -C "$root" rev-parse -q --verify HEAD:bot 2>/dev/null || true)
  sig=$(printf '%s\n' "$root" "$botTree" "${list[@]}" | sha1sum | cut -c1-16)
}

# True when the systemd user service is installed, systemctl reaches the user manager, and the unit is
# enabled. False inside a unit's own start (systemd sets INVOCATION_ID), which must not restart itself.
service() {
  [[ -z ${INVOCATION_ID:-} && -f $unit_file ]] && command -v systemctl >/dev/null &&
    systemctl --user is-enabled -q "$unit" 2>/dev/null
}

# True when the PROJECT.md at $1 sets questionBot: manual in its front matter.
manual_project() {
  awk 'NR == 1 && $0 != "---" { exit }
       NR > 1 && $0 == "---" { exit }
       /^questionBot:[[:space:]]*manual[[:space:]]*(#.*)?$/ { found = 1; exit }
       END { exit !found }' "$1" 2>/dev/null
}

# Waits for "logged in as" in the log after byte offset $1; fails with the reason when it does not.
await_login() {
  local from=$1 i new
  for ((i = 0; i < ${CODE_FACTORY_BOT_LOGIN_WAIT:-45}; i++)); do
    sleep 1
    new=$(tail -c "+$from" "$log" 2>/dev/null || true)
    if grep -q 'logged in as' <<< "$new"; then
      return 0
    fi
    grep -q 'bot exited with' <<< "$new" && break
  done
  echo "the bot did not log in to Discord (log: $log):" >&2
  grep -E 'Error|exited' <<< "${new:-}" | tail -3 >&2 || true
  return 1
}

# True when the systemd user manager reports the unit's main process as the PID in bot.pid. Exits 1
# when the query fails: the answer decides whether a running bot is stopped.
unit_runs_bot() {
  local main
  main=$(systemctl --user show -p MainPID --value "$unit" 2>/dev/null) && [[ $main =~ ^[0-9]+$ ]] || {
    echo "could not query the main process of $unit, so the running bot was left as it is" >&2
    exit 1
  }
  (( main > 0 )) && [[ $main == "$(cat "$pidfile" 2>/dev/null)" ]]
}

start() {
  boards_list
  if [[ -n $only_board && -z ${INVOCATION_ID:-} && -f $unit_file ]]; then
    echo "start --only cannot serve one board while the service $unit is installed (it serves every registered board); run question-bot.sh uninstall-service first" >&2
    exit 1
  fi
  if running && [[ $(cat "$sigfile" 2>/dev/null) == "$sig" ]]; then
    if [[ -n $only_board ]]; then echo "$only_board" > "$onlyfile"; else rm -f "$onlyfile"; fi
    echo "running (pid $(bot_pid || echo '?')), ${#list[@]} board(s)"
    return
  fi
  local from
  from=$(( $(stat -c %s "$log" 2>/dev/null || echo 0) + 1 ))
  if [[ -z ${INVOCATION_ID:-} && -f $unit_file ]]; then
    # is-enabled fails the same way for a disabled unit and an unreachable manager, so probe first.
    if ! { command -v systemctl >/dev/null && systemctl --user show-environment >/dev/null 2>&1; }; then
      echo "normal-shell: the bot runs as the systemd service $unit, which this session cannot reach; run from a shell outside Claude Code:"
      echo "  systemctl --user restart $unit"
      exit 4
    fi
    if systemctl --user is-enabled -q "$unit" 2>/dev/null; then
      systemctl --user restart "$unit"
      rm -f "$onlyfile"
      await_login "$from" || exit 1
      echo "started by systemd ($unit), ${#list[@]} board(s); log: $log"
      return
    fi
  fi
  if [[ -z ${INVOCATION_ID:-} && -f $unit_file ]] && running && unit_runs_bot; then
    echo "needs-you: a bot is running that does not match this start, and the service $unit is installed but not enabled; enable it once from a shell outside Claude Code so the factory can restart the bot itself:"
    echo "  systemctl --user enable --now $unit"
    exit 5
  fi
  if [[ -n ${INVOCATION_ID:-} && -f $unit_file ]] && running; then
    echo "a bot is running that does not match this start, and this start runs inside the service $unit; to replace the bot run: systemctl --user restart $unit" >&2
    exit 1
  fi
  stop || exit 1
  ensure_venv
  local took
  took=$(mktemp "$state/bot.took.XXXXXX")
  TOOK=$took setsid bash -c '
    flock -n 7 || { echo lost > "$TOOK"; exit 0; }
    echo held > "$TOOK"
    trap '\''echo "$(date "+%F %T") bot wrapper stopped by a signal"; exit 0'\'' TERM HUP INT
    while :; do
      "$0" "$1/bot/run.py" "${@:2}"
      rc=$?
      echo "$(date "+%F %T") bot exited with $rc; restarting in 10s"
      sleep 10
    done' "$venv/bin/python" "$root" "${list[@]}" >> "$log" 2>&1 < /dev/null 7> "$botlock" &
  local wrapper=$! i
  for ((i = 0; i < 100; i++)); do [[ -s $took ]] && break; sleep 0.1; done
  if [[ $(cat "$took") != held ]]; then
    rm -f "$took"
    echo "another bot took the bot lock before this start's wrapper could (log $log); its records were left as they are" >&2
    exit 1
  fi
  rm -f "$took"
  echo "$wrapper" > "$pidfile"
  echo "$sig" > "$sigfile"
  if [[ -n $only_board ]]; then echo "$only_board" > "$onlyfile"; fi
  # Report success only once the bot logs in; a bot that cannot reach Discord fails here.
  if await_login "$from"; then
    echo "started (pid $(bot_pid || echo '?')), ${#list[@]} board(s); log: $log"
    if [[ -n ${HTTPS_PROXY:-${https_proxy:-${ALL_PROXY:-${all_proxy:-}}}} ]]; then
      echo "note: it reaches Discord through this session's proxy and loses Discord when the session ends; for a long-lived bot, start it from a normal shell or install the service (question-bot.sh install-service)"
    fi
    return
  fi
  stop || true
  echo "in a sandboxed session the bot reaches Discord only through the HTTPS_PROXY the sandbox sets, and the sandbox must allow discord.com, gateway.discord.gg, *.discord.gg, cdn.discordapp.com; otherwise run question-bot.sh start from a normal shell" >&2
  exit 1
}

# The bot in the foreground, holding the bot lock, for systemd to supervise and restart.
run_foreground() {
  boards_list
  ensure_venv
  exec 7> "$botlock"
  flock -n 7 || { echo "another bot is running (log $log); stop it first" >&2; exit 1; }
  echo $$ > "$pidfile"
  echo "$sig" > "$sigfile"
  rm -f "$onlyfile"
  exec >> "$log" 2>&1 < /dev/null
  echo "$(date '+%F %T') bot started by systemd"
  exec "$venv/bin/python" "$root/bot/run.py" "${list[@]}"
}

install_service() {
  command -v systemctl >/dev/null && systemctl --user show-environment >/dev/null 2>&1 || {
    echo "no systemd user manager here (systemctl --user fails); on WSL enable systemd in /etc/wsl.conf, or keep using question-bot.sh start" >&2
    exit 1
  }
  boards_list
  command -v claude >/dev/null ||
    echo "warning: claude is not on PATH; the drive loops the bot starts need it, so rerun from a shell where it is" >&2
  ensure_venv
  stop || exit 1
  mkdir -p "$(dirname "$unit_file")"
  cat > "$unit_file" <<UNIT
# Written by code-factory scripts/question-bot.sh install-service; rerun it after moving the plugin.
[Unit]
Description=code-factory Discord question bot
Wants=network-online.target
After=network-online.target

[Service]
Type=simple
# The installing shell's PATH, so the drive loops the bot starts find claude, gh, and the toolchain.
Environment="PATH=$PATH"
ExecStart=/bin/bash $root/scripts/question-bot.sh run
Restart=always
RestartSec=10
# Stop or restart only the bot: the drive loops it starts run for minutes and finish on their own.
KillMode=process

[Install]
WantedBy=default.target
UNIT
  systemctl --user daemon-reload
  systemctl --user enable -q "$unit"
  local from
  from=$(( $(stat -c %s "$log" 2>/dev/null || echo 0) + 1 ))
  systemctl --user restart "$unit"
  await_login "$from" || exit 1
  echo "installed $unit_file; the bot runs now and at every login, serving ${#list[@]} board(s)"
  if [[ $(loginctl show-user "$USER" -p Linger --value 2>/dev/null) != yes ]]; then
    echo "to keep it running while you are logged out (and start it at boot): loginctl enable-linger $USER"
  fi
}

uninstall_service() {
  [[ -f $unit_file ]] || { echo "no $unit at $unit_file; nothing to remove"; return; }
  if command -v systemctl >/dev/null; then
    systemctl --user disable -q --now "$unit" 2>/dev/null || true
  fi
  rm -f "$unit_file"
  command -v systemctl >/dev/null && systemctl --user daemon-reload 2>/dev/null || true
  echo "removed $unit; question-bot.sh start runs the bot in the background again"
}

case ${1:-} in
  start)
    respect_manual=
    only=
    while [[ ${2:-} == --respect-manual || ${2:-} == --only ]]; do
      if [[ $2 == --only ]]; then only=1; else respect_manual=1; fi
      shift
    done
    if [[ ( -n $respect_manual || -n $only ) && -z ${2:-} ]]; then
      echo "usage: question-bot.sh start [--respect-manual] [--only] <QUESTIONS.md>" >&2
      exit 1
    fi
    if [[ -n ${2:-} ]]; then
      b=$(realpath "$2")
      [[ -f $b ]] || { echo "no such board: $b" >&2; exit 1; }
      if [[ -n $respect_manual ]] && manual_project "$(dirname "$b")/PROJECT.md"; then
        echo "skipped: $(dirname "$b")/PROJECT.md sets questionBot: manual, so the owner runs the bot"
        exit 0
      fi
      if [[ -n $only ]]; then only_board=$b
      elif ! grep -qxF "$b" "$boards"; then echo "$b" >> "$boards"; fi
      if [[ -n $respect_manual && -z $only ]] && serving=$(only_run); then
        if [[ $serving == "$b" ]]; then
          echo "running (pid $(bot_pid || echo '?')), 1 board(s)"
        else
          echo "skipped: the bot serves only $serving (start --only); a plain question-bot.sh start or stop ends the --only run, and $b is served from the next start without --only"
        fi
        exit 0
      fi
    fi
    start ;;
  stop)
    if service; then systemctl --user stop "$unit"; echo "stopped ($unit stays enabled; it starts again at login)"
    else stop; echo "stopped"; fi ;;
  run) run_foreground ;;
  install-service) install_service ;;
  uninstall-service) uninstall_service ;;
  status)
    [[ -f $unit_file ]] && echo "service: $unit ($(systemctl --user is-active "$unit" 2>/dev/null || echo unknown))"
    if ! running; then echo "not running"
    elif pid=$(bot_pid); then echo "running (pid $pid)"
    else echo "running (started from another session; log $log)"; fi
    cat "$boards" ;;
  forget)
    b=$(realpath "${2:?board path}")
    grep -vxF "$b" "$boards" > "$boards.tmp" || true
    mv "$boards.tmp" "$boards"
    if [[ -s $boards ]]; then start
    elif service; then systemctl --user stop "$unit"; echo "stopped $unit (no boards left)"
    else stop; echo "stopped (no boards left)"; fi ;;
  *) awk 'NR > 1 { if (!/^#/) exit; sub(/^# ?/, ""); print }' "$0" >&2; exit 1 ;;
esac

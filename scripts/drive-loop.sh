#!/usr/bin/env bash
# Runs manager passes (`drive once`: the next stage of whichever pipeline has work, stopping at its
# terminal stages) until a pass changes nothing, one loop per project at a time. A pass is a fresh
# headless session, or the pass driver (below). Each pass reads its state from the files, so no
# conversation carries over.
# Usage: drive-loop.sh [--from-answer] [--lean] <PROJECT_DIR>
#   --from-answer  started by the question bot: wait CODE_FACTORY_DRIVE_DEBOUNCE seconds (default
#                  60) so answers sent together share a pass; if a loop is already running, ask it
#                  for one more pass instead; if an interactive manager holds the manager lock,
#                  leave a drive request (below) and exit 0.
#   --lean         run each pass as `drive once lean` (manage.md, Lean: only low-risk tickets, only
#                  steps on sonnet or haiku), and take its forced picks from `next.sh lean`.
# Env: CODE_FACTORY_DRIVE_MODEL (default sonnet), CODE_FACTORY_DRIVE_MAX (default 20 passes),
#      CODE_FACTORY_DRIVE_RETRY_WAIT (default 60 seconds before retrying a failed pass),
#      CODE_FACTORY_DRIVE_LIMIT_WAIT (default 21600: longest wait for a usage-limit reset),
#      CODE_FACTORY_DRIVE_CONTEXT_CAP (default 400000 tokens; 0 turns the cap off; any other value
#      below 100000, or a value that is not a decimal integer of at most 18 significant digits,
#      exits 2 before any lock is taken),
#      CODE_FACTORY_DRIVE_USAGE_CAP (default 0.9: the share of a plan usage window a drive may reach;
#      off or 0 turns it off; any other value that usage-cap.py rejects exits 2 before any lock is
#      taken; see Usage cap below),
#      CLAUDE_BIN (default claude). Each pass is logged to <PROJECT_DIR>/reports/drive-<time>.md
#      (<time> is YYYYMMDD-HHMMSS, plus _NN when that name is taken) with its cost, the running total of pass costs (USD, 4 decimal places at most), and
#      `context=<peak|->`, the largest top-level context (input plus cache tokens) in its stream; the
#      log ends with the loop total. Its first line is `HH:MM board: Q<n> <QUESTIONS.md path>` (the
#      board's `next:` id when the loop started), or `HH:MM board: none` when the board has no such line.
# Every session starts in run_claude, without the loop's lock descriptor: with --plugin-dir when
# code-factory is not an installed plugin, --strict-mcp-config with an empty --mcp-config, every
# other enabled plugin disabled and the agent-cap-guard, agent-foreground-guard, and agent-phase
# PreToolUse hooks registered for the Agent tool (each hook command names the guard's .py or .sh as
# plugin.py resolves it at that session's start), all through one --settings value, and
# env CODE_FACTORY_DRIVE_PASS=1, CODE_FACTORY_DRIVE_STREAM (the stream file),
# CODE_FACTORY_DRIVE_CONTEXT_CAP (the cap, 0 when off), CODE_FACTORY_DRIVE_USAGE_CAP (the usage cap,
# `off` when off), CODE_FACTORY_DRIVE_PROJECT (the project dir), CODE_FACTORY_DRIVE_PHASE (`drive-loop
# pass <n> of <max>`, or `drive-loop discovery`: agent-phase.sh's phase prefix), and
# ENABLE_CLAUDEAI_MCP_SERVERS=false. A
# session whose init event still lists a plugin other than code-factory and builtins, or an MCP
# server, gets an `issue:` line. Before each session the loop removes the cap marker <stream>.cap
# (a path there that is not a regular file is left alone, logged as an `issue:`, and not read).
# When the session leaves the marker (pass-context.sh check over the cap), the loop logs a `cap:`
# line; after an ok pass the pass counts as changed, and two such passes in a row that leave the
# state unchanged stop the loop with exit 1. A pass with no marker whose peak reached the cap gets an
# `issue:` line. A failed pass (CLI error, error result, or manage command not loaded) never counts as
# a pass that changed nothing: it is retried once, and the loop stops with exit 1 on a second failure
# in a row, or at once when the plugin did not load or the text of the pass's last result event holds
# ERR_PROXY_TUNNEL (the sandbox proxy refused the model API; the stop line names allow.sh
# --with-network). Each pass runs with CODE_FACTORY_DRIVE_PASS=1,
# so its own lock release leaves the loop's lock in place; the loop never exports it, so its own
# release does release. Before each pass the loop runs CODE_FACTORY_DRIVE_PASS=1 next.sh, which
# then never picks `discover`; a pass that changes nothing while next.sh reported a `forced: yes` pick skipped visible
# work, so it is rerun once, and a second such pass stops the loop with exit 1. A pass whose stream
# shows an agent launched in the background with no completion notification by its result event gets
# an `issue:` line in the log; when the pass succeeded it also counts as a pass that changed something,
# so the next pass runs at once (within the pass cap). An answer queued after the last pass
# (while the loop was ending) starts the loop again: the loop resolves drive-loop (.py or .sh, through
# plugin.py) by its absolute path and execs it with the same --lean flag and project; with neither form
# present it prints a stderr line naming drive-loop, leaves a drive request, and exits 1. A
# `pick: wait` from next.sh (nothing can move until the owner answers), or `pick: drained` from
# next.sh lean, ends the loop before the pass with exit 0 and no claude session started, logged as `pass <n> not run: next.sh pick <pick> (<why>)`.
# Loop-start discovery: after the locks, the debounce, and a yield check, and before pass 1, the
# loop takes a non-blocking flock on <state>/discovery-<fkey>.lock (fkey: the first 16 hex digits of
# the SHA-1 of the factory dir's real path, the project dir's grandparent), created when absent, and
# holds it through `discovery.sh due` and the session it starts; it is released before pass 1. Held
# by another loop: `discovery: skipped (another loop of this repo holds the discovery lock)`. The
# path cannot be opened or locked: `issue: discovery lock unusable (<path>); discovery skipped`.
# `due` exit 1: `discovery: not due`; any exit but 0 or 1: `issue: discovery.sh due exited <rc>;
# discovery skipped`. Exit 0: one `/code-factory:manage <slug> discover` session (also in a --lean
# loop) through run_claude, which inherits neither this flock's descriptor nor the loop's own lock
# descriptor, logged as
# `discovery: <ok|error|noplugin> due=<scanner,...> total=<shown> session=... cost=... turns=...
# context=...[ error=...] | <headline>`, then the pass's extras and cap-peak `issue:` lines with
# `discovery` in place of `pass <n>`; its cap marker is not read. It is not a pass: it counts toward
# no pass cap, retry, or fingerprint, and its cost is in the loop total. An error session goes on to
# pass 1 with no retry; a noplugin one logs `stopped: discovery session failed (noplugin); answers
# are still waiting`, queues a pass for the next start, runs no pass, and exits 1.
# A live yield request (`lock.sh yield-requested`: an interactive `lock.sh acquire --wait` is waiting
# for this loop's lock) ends the loop before its next pass, or before its first, with exit 0; the
# running pass and any retry or usage-limit sleep finish first. The loop does not restart for a
# queued answer; it leaves a drive request instead.
# Plugin check: the loop checks that every plugin script it calls exists, its own file included (the
# literal-path files in plugin_files, and lock and the three guards, either form, in plugin_resolved),
# always under the plugin root's absolute path. Each lock call resolves lock.py or lock.sh at that call.
# At start, before code-repo.sh and any lock, a missing script stops the loop: it writes a log
# holding `stopped: the plugin install is incomplete: <name> is missing from <dir>`, `total cost: 0`,
# and `ended`, prints the log path, prints one stderr line naming the script, and exits 1, with no lock
# taken, no session, and no drive request. After the locks, the debounce, and the log (before the
# yield check and discovery), and again at the top of every pass iteration (so before every session
# and usage probe), a missing script ends the loop like a yield: it logs `plugin-updated: <name> is
# missing from <dir>; ...`, ends with the usual total, releases its locks, and leaves a drive request,
# so the bot starts it again on the updated plugin; exit 0, or 1 when the request write fails. When
# the missing script is lock or plugin.py, the release fails. A plugin-updated end whose release
# fails goes on: with its renewer stopped, it waits CODE_FACTORY_LOCK_LEASE seconds (a positive
# integer, else 60) before it writes the request, so the lease has lapsed by then; an end whose
# release succeeds writes it at once.
# Drive request: the file control.py leaves (<state>/drive-<key>.request, here with source=drive-loop,
# plus lean=yes from a --lean loop), from which the question bot starts the loop again, with --lean
# for lean=yes, once no interactive manager holds or waits for the lock. A request without lean=yes
# is a full drive and wins: a loop without --lean replaces any request atomically, and a --lean loop
# creates one only where none exists (a hard link), leaving one already there as it is. The loop
# writes it only after it has released its flock and, at a yield or plugin-updated stop, the manager
# lock (a plugin-updated stop that cannot release it waits out the lease instead), so no start
# after the write finds this loop's flock or manager lock held. A write that fails prints a stderr
# line naming the request path and exits 1.
# Pass driver: the loop reads `passDriver` once, at start, from the front matter of the factory's
# REPO.md (a trailing `# comment` and surrounding whitespace dropped). With the value `script`, a pass
# of a loop without --lean whose next.sh pick is `run` runs `python3 scripts/run-pass.py <PROJECT_DIR>`
# instead of a session; any other value, a missing field or file, every other pick, every --lean pass,
# and loop-start discovery run sessions. The driver runs from the code repo without the loop's lock
# descriptor, its stdout and stderr in the stream file, with env CODE_FACTORY_DRIVE_PASS=1, the loop's
# CODE_FACTORY_LOCK_OWNER, ENABLE_CLAUDEAI_MCP_SERVERS=false, and CODE_FACTORY_DRIVE_CLAUDE_ARGS, a JSON
# array of the plugin and MCP flags run_claude gives a session, plus its --settings flag when another
# plugin is enabled, holding only the map that disables it, never the hook (only the driver gets it).
# On every driver exit the loop first logs each `agent: ...` line the driver printed as
# `HH:MM agent: ...`, in its order, and adds the driver's `cost:` (`-` when missing or not a number) to
# the total. Exit 10 (needs-manager) then logs `driver: needs-manager (<reason>), cost <usd>; ...` and
# runs the usual `drive once` session as the same pass, which decides the pass as any session does,
# its changed= judged against the fingerprint taken before the driver ran. Any other exit logs a pass
# line `session=driver cost=<usd> turns=- context=-[ error=<reason> (exit <rc>|signal <n>)] |
# <headline>`, `ok` on exit 0, else `error`, changed= from the fingerprint (never the driver's
# `changed:`). The stream checks of a session (context peak, cap marker, extras, unfinished agents)
# do not apply to it. Exit 0 is an ok pass; exit 1 with `reason: usage-limit` takes the usage-limit
# wait, its reset the `limit:` epoch when that is in the future, else an hour from now; any other
# exit is a failed pass.
# Usage cap: no pass starts while a plan usage window is at or over the cap. After next.sh's pick and
# before the pass, the loop runs usage-cap.py on the latest usage reading: the last session's stream,
# or, when that holds no current reading (a driver pass, a loop start, a window that has reset since),
# the usage probe's. The probe is one `claude -p` turn on haiku (--max-turns 1, the sessions' MCP and
# plugin flags, no hook, stream-json into <state>/drive-<key>.usage); its cost is in the loop total,
# and it is not a pass. It runs at most once between two sessions or waits. An over reading logs
# `usage cap before pass <n>: <window> at <pct>% of <cap>%; paused until HH:MM`, sleeps until two
# minutes after the window's reset (at most CODE_FACTORY_DRIVE_LIMIT_WAIT), then probes again and
# redoes the pick. A fourth over reading in a row with no pass between logs `stopped: usage cap before
# pass <n>: <window> at <pct>% of <cap>% after 3 waits` and exits 1. In a pass, agent-cap-guard.sh denies new units of work at the cap; an ok
# pass whose stream ends at or over the cap counts as changed, so the next pass resumes it after the
# wait. The cap leaves the 100% usage-limit handling below as it is.
set -euo pipefail

from_answer=false
lean=""
while [[ ${1:-} == --* ]]; do
  case $1 in
    --from-answer) from_answer=true ;;
    --lean) lean=lean ;;
    *) echo "drive-loop.sh: unknown option: $1" >&2; exit 2 ;;
  esac
  shift
done
project=$(realpath "${1:?usage: drive-loop.sh [--from-answer] [--lean] <PROJECT_DIR>}")
[[ -f $project/TASK-GRAPH.md ]] || { echo "not a project dir: $project" >&2; exit 1; }
slug=$(basename "$project")
factory=$(dirname "$(dirname "$project")")
plugin_root=$(realpath "$(dirname "${BASH_SOURCE[0]}")/..")

# The scripts this loop calls by literal path, and those it reaches through plugin.py's script_cmd
# (either form serves). A port that changes a call line edits these lists with it.
plugin_files=(drive-loop.sh code-repo.sh next.sh discovery.sh usage-cap.py run-pass.py plugin.py)
guards=(agent-cap-guard agent-foreground-guard agent-phase)   # in hook order
plugin_resolved=(lock "${guards[@]}")

# Prints the first plugin script the loop calls that is missing, and fails when none is. The literal
# files, plugin.py among them, are checked before plugin.py resolves the rest; a resolver that fails
# for another reason prints plugin.py.
plugin_missing() {
  local f out rc=0
  for f in "${plugin_files[@]}"; do
    [[ -f $plugin_root/scripts/$f ]] || { echo "$f"; return 0; }
  done
  out=$(python3 - "$plugin_root/scripts" "${plugin_resolved[@]}" 2>/dev/null <<'EOF'
import sys
sys.path.insert(0, sys.argv[1])
import plugin
for name in sys.argv[2:]:
    try:
        plugin.script_cmd(name)
    except FileNotFoundError:
        print(name + " (.py or .sh)")
        sys.exit(0)
sys.exit(1)
EOF
  ) || rc=$?
  (( rc == 1 )) && return 1
  (( rc == 0 )) && [[ -n $out ]] && { echo "$out"; return 0; }
  echo plugin.py
}

# Creates this run's log, drive-<time>.md (_NN when taken), and sets log.
new_log() {
  mkdir -p "$project/reports"
  # Created with a no-clobber redirect so a second loop starting in the same second never writes into
  # this one's log. A taken name gets a two-digit counter suffix: "_" sorts after "." so the suffixed
  # names follow the plain one in counter order, and before the next second's name.
  local stamp suffix=0
  stamp=$(date +%Y%m%d-%H%M%S)
  log=$project/reports/drive-$stamp.md
  until ( set -C; : > "$log" ) 2>/dev/null; do
    suffix=$((suffix + 1))
    if (( suffix > 99 )); then
      echo "drive-loop.sh: no free log name for $stamp under $project/reports" >&2
      exit 1
    fi
    log=$(printf '%s/reports/drive-%s_%02d.md' "$project" "$stamp" "$suffix")
  done
}

if missing=$(plugin_missing); then
  new_log
  printf '%s stopped: the plugin install is incomplete: %s is missing from %s/scripts\n' \
    "$(date +%H:%M)" "$missing" "$plugin_root" >> "$log"
  printf '%s total cost: 0\n%s ended\n' "$(date +%H:%M)" "$(date +%H:%M)" >> "$log"
  echo "$log"
  echo "drive-loop.sh: the plugin install is incomplete: $missing is missing from $plugin_root/scripts" >&2
  exit 1
fi

repo=$(bash "$plugin_root/scripts/code-repo.sh" "$project")
model=${CODE_FACTORY_DRIVE_MODEL:-sonnet}
max=${CODE_FACTORY_DRIVE_MAX:-20}
retry_wait=${CODE_FACTORY_DRIVE_RETRY_WAIT:-60}
limit_cap=${CODE_FACTORY_DRIVE_LIMIT_WAIT:-21600}
claude=${CLAUDE_BIN:-claude}
pass_driver=$(awk 'NR == 1 && $0 != "---" { exit } NR > 1 && $0 == "---" { exit }
  /^passDriver[ \t]*:/ { sub(/^passDriver[ \t]*:/, ""); sub(/#.*/, ""); gsub(/^[ \t]+|[ \t]+$/, ""); print; exit }' \
  "$factory/REPO.md" 2>/dev/null) || pass_driver=""
cap=${CODE_FACTORY_DRIVE_CONTEXT_CAP:-400000}
# At most 18 significant digits, so bash's 64-bit arithmetic cannot overflow.
if [[ $cap =~ ^0*([0-9]{1,18})$ ]] && (( 10#${BASH_REMATCH[1]} == 0 || 10#${BASH_REMATCH[1]} >= 100000 )); then
  cap=$((10#${BASH_REMATCH[1]}))
else
  echo "drive-loop.sh: CODE_FACTORY_DRIVE_CONTEXT_CAP must be 0 or at least 100000: $cap" >&2
  exit 2
fi
cap_shown=$cap
(( cap == 0 )) && cap_shown=off
usage_cap=${CODE_FACTORY_DRIVE_USAGE_CAP:-0.9}
if ! usage_out=$(python3 "$plugin_root/scripts/usage-cap.py" /dev/null "$usage_cap" 2>/dev/null); then
  echo "drive-loop.sh: CODE_FACTORY_DRIVE_USAGE_CAP must be off, 0, or a fraction in (0, 1]: $usage_cap" >&2
  exit 2
fi
[[ $usage_out == off ]] && usage_cap=off

state=${XDG_STATE_HOME:-$HOME/.local/state}/code-factory
mkdir -p "$state"
key=$(printf '%s' "$project" | sha1sum | cut -c1-16)
lock=$state/drive-$key.lock
rerun=$state/drive-$key.rerun   # set by a --from-answer start that found the loop running
stream=$state/drive-$key.out    # the current pass's stream-json output
marker=$stream.cap              # written by pass-context.sh check when the session reached the cap
probe=$state/drive-$key.usage   # the usage probe's stream-json output
usage_src=$stream               # the latest usage reading: the last session's stream, or the probe's
pass_phase="drive-loop"         # agent-phase.sh's prefix for the next session
usage_waits=0                   # Usage cap waits in a row with no session between

leave_request() {
  local request=$state/drive-$key.request tmp=""
  if tmp=$(mktemp "$state/.drive-request-XXXXXX") &&
    printf 'at=%s\nsource=drive-loop\n%s' "$(date +%Y-%m-%dT%H:%M:%S%z)" "${lean:+lean=yes$'\n'}" > "$tmp"; then
    if [[ -z $lean ]] && mv -f "$tmp" "$request"; then
      return 0
    fi
    # A lean request never replaces one already there: ln fails rather than overwrite.
    if [[ -n $lean ]] && { ln "$tmp" "$request" 2>/dev/null || [[ -e $request || -L $request ]]; }; then
      rm -f "$tmp"
      return 0
    fi
  fi
  [[ -n $tmp ]] && rm -f "$tmp"
  echo "drive-loop.sh: could not write the drive request $request; the drive will not resume from it" >&2
  return 1
}

exec 9> "$lock"
if ! flock -n 9; then
  if $from_answer; then
    touch "$rerun"
    echo "loop already running for $slug; queued one more pass"
    exit 0
  fi
  echo "loop already running for $slug" >&2
  exit 1
fi
# The manager lock (lock.sh) also excludes interactive /code-factory:manage sessions. Every pass
# inherits CODE_FACTORY_LOCK_OWNER, so it re-enters this loop's lock instead of conflicting with it.
# The lock is a lease: a background renewer keeps it alive while the loop runs.
CODE_FACTORY_LOCK_OWNER="drive-$(hostname)-$$-$(date +%s)"
export CODE_FACTORY_LOCK_OWNER
# Runs lock, resolved to lock.py or lock.sh at each call, so a port mid-run never breaks one.
lock_cmd() { python3 "$plugin_root/scripts/plugin.py" exec lock "$@"; }
if ! held=$(lock_cmd acquire "$project" drive-loop); then
  if $from_answer && [[ $held == "HELD interactive "* ]]; then
    exec 9>&-
    leave_request || exit 1
    echo "an interactive manager holds $slug; the drive is deferred until it releases the lock: ${held#HELD }"
    exit 0
  fi
  if $from_answer; then
    echo "a manager is already running for $slug; it routes the answer before it ends: ${held#HELD }"
    exit 0
  fi
  echo "a manager is already running for $slug: ${held#HELD }" >&2
  exit 1
fi
( exec 9>&- >/dev/null 2>&1   # hold neither the loop's flock nor its stdout and stderr past the loop
  while sleep 20; do lock_cmd renew "$CODE_FACTORY_LOCK_OWNER" || true; done ) &
renewer=$!
trap 'kill "$renewer" 2>/dev/null; lock_cmd release "$project" >/dev/null' EXIT
phase() { lock_cmd phase "$project" "$1" >/dev/null || true; }
$from_answer && phase "waiting ${CODE_FACTORY_DRIVE_DEBOUNCE:-60}s for more answers"
$from_answer && sleep "${CODE_FACTORY_DRIVE_DEBOUNCE:-60}"

new_log
# The board's next id, so drive-end.py can tell the items this loop's passes added. An unreadable or
# id-less board marks `none`; a failed read never ends the loop.
board_next=$(sed -n 's/^next: Q\([0-9][0-9]*\)[[:space:]]*$/\1/p' "$project/QUESTIONS.md" 2>/dev/null | head -n 1) || board_next=""
if [[ -n $board_next ]]; then
  printf '%s board: Q%s %s\n' "$(date +%H:%M)" "$board_next" "$project/QUESTIONS.md" >> "$log"
else
  printf '%s board: none\n' "$(date +%H:%M)" >> "$log"
fi
# A pass changed something when the graph, the board, the milestone step record, the backlog, a
# ticket, an RCA, a saved stale PR body, or the discovery schedule moved.
fingerprint() {
  {
    cat "$project/TASK-GRAPH.md" "$project/QUESTIONS.md" "$(dirname "$(dirname "$project")")/BACKLOG.md" \
      "$(dirname "$(dirname "$project")")/discovery.json" "$project"/reports/*-rca.md \
      "$project"/reports/pr-*-stale-body-*.md "$project"/tickets/*.md 2>/dev/null
    python3 -c 'import json, sys; print(json.dumps(json.load(open(sys.argv[1])).get("milestone")))' \
      "$project/checkpoint.json" 2>/dev/null
  } | sha1sum || true
}

cd "$repo"
# An installed, enabled code-factory (any scope visible from the repo) serves the command itself.
# A session needs no MCP server and no other plugin. Their tool lists and injected skills would be
# re-read on every model call, so run_claude disables every other enabled plugin through --settings.
plugins=$("$claude" plugin list --json 2>/dev/null | python3 -c '
import json, sys
ps = [p for p in json.load(sys.stdin) if p.get("enabled") and p.get("id")]
print("installed" if any(p["id"].startswith("code-factory@") for p in ps) else "dir")
print(json.dumps({"enabledPlugins": {p["id"]: False for p in ps
                                     if not p["id"].startswith("code-factory@")}}))
' 2>/dev/null) || plugins=""
plugin_args=(--plugin-dir "$plugin_root")
[[ $(sed -n 1p <<< "$plugins") == installed ]] && plugin_args=()
settings_args=()
other_plugins=$(sed -n 2p <<< "$plugins")
if [[ -n $other_plugins && $other_plugins != '{"enabledPlugins": {}}' ]]; then
  settings_args=(--settings "$other_plugins")
fi
mcp_args=(--strict-mcp-config --mcp-config '{"mcpServers":{}}')
# Prints the --settings value of a session starting now: the other-plugin map plus the guard hooks,
# each the command for the guard's current form.
session_settings() {
  python3 - "${settings_args[1]:-}" "$plugin_root/scripts" "${guards[@]}" <<'EOF'
import json, sys
sys.path.insert(0, sys.argv[2])
import plugin
settings = json.loads(sys.argv[1] or "{}")
guards = [plugin.printed(name) for name in sys.argv[3:]]
settings["hooks"] = {"PreToolUse": [{"matcher": "Agent",
                                     "hooks": [{"type": "command", "command": g} for g in guards]}]}
print(json.dumps(settings))
EOF
}
driver_args=$(python3 -c 'import json, sys; print(json.dumps(sys.argv[1:]))' "${plugin_args[@]}" \
  "${mcp_args[@]}" "${settings_args[@]}")
printf '# drive loop: %s (model %s, plugin %s, context cap %s)\n\n' "$slug" "$model" \
  "${plugin_args[1]:-installed}" "$cap_shown" >> "$log"

# Starts one claude session on <prompt>, its output in $stream, and sets rc. Sets marker_unread when
# the marker path held something other than a regular file, which is never removed or followed.
run_claude() {
  marker_unread=""
  if [[ -L $marker || ( -e $marker && ! -f $marker ) ]]; then
    printf '%s issue: cap marker %s is not a regular file; cap not read\n' "$(date +%H:%M)" "$marker" >> "$log"
    marker_unread=1
  else
    rm -f "$marker"
  fi
  rc=0
  usage_src=$stream
  usage_waits=0
  local settings
  # A guard gone since the last check: no unguarded session; the failed pass's retry hits the check.
  if ! settings=$(session_settings 2> "$stream"); then
    rc=1
    return 0
  fi
  CODE_FACTORY_DRIVE_PASS=1 CODE_FACTORY_DRIVE_STREAM="$stream" CODE_FACTORY_DRIVE_CONTEXT_CAP="$cap" \
    CODE_FACTORY_DRIVE_USAGE_CAP="$usage_cap" CODE_FACTORY_DRIVE_PROJECT="$project" \
    CODE_FACTORY_DRIVE_PHASE="$pass_phase" ENABLE_CLAUDEAI_MCP_SERVERS=false \
    "$claude" -p "$1" --model "$model" "${plugin_args[@]}" "${mcp_args[@]}" --settings "$settings" \
    --output-format stream-json --verbose 9>&- > "$stream" 2>&1 || rc=$?
}

# Runs the pass driver, its output in $stream, and sets rc.
run_driver() {
  rc=0
  usage_src=$stream
  usage_waits=0
  CODE_FACTORY_DRIVE_PASS=1 ENABLE_CLAUDEAI_MCP_SERVERS=false CODE_FACTORY_DRIVE_CLAUDE_ARGS="$driver_args" \
    python3 "$plugin_root/scripts/run-pass.py" "$project" 9>&- > "$stream" 2>&1 || rc=$?
}

# Prints, for one driver run's output and exit code, "<status> <cost> <reset> <pass-line tail>", the
# `reason:` value (empty when none), then each `agent: ` line verbatim. Status is ok (exit 0), handoff
# (exit 10), or error; cost is the `cost:` value when it is a finite number, else "-"; reset, only for
# exit 1 with `reason: usage-limit` (else "-"), is the `limit:` epoch when it is in the future, else an
# hour from now.
summarize_driver() {
  python3 - "$1" "$2" <<'EOF'
import re, sys, time
path, rc = sys.argv[1], int(sys.argv[2])
fields, agents = {}, []
for line in open(path, errors="replace", newline="").read().split("\n"):
    if line.startswith("agent: "):
        agents.append(line)
    m = re.match(r"(result|cost|headline|reason|limit): ?(.*)$", line)
    if m:
        fields[m.group(1)] = m.group(2)
cost = fields.get("cost", "").strip()
if not re.fullmatch(r"-?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?", cost):
    cost = "-"
reason = fields.get("reason", "").strip()
status = {0: "ok", 10: "handoff"}.get(rc, "error")
reset = "-"
if rc == 1 and reason == "usage-limit":
    now = int(time.time())
    limit = fields.get("limit", "").strip()
    reset = int(limit) if limit.isdigit() and int(limit) > now else now + 3600
code = "signal %d" % (rc - 128) if rc > 128 else "exit %d" % rc
why = " error=%s (%s)" % (reason or "no reason", code) if status == "error" else ""
print("%s %s %s session=driver cost=%s turns=- context=-%s | %s" % (
    status, cost, reset, cost, why, fields.get("headline", "").strip()))
print(reason)
for line in agents:
    print(line)
EOF
}

# Prints "<tokens> <cap>" when the last session left a regular-file marker; content that is not two
# integers prints the given peak and the loop's cap instead. Fails when the session hit no cap.
cap_hit() {
  local content
  [[ -z $marker_unread && -f $marker && ! -L $marker ]] || return 1
  content=$(< "$marker") || content=""
  if [[ $content =~ ^[0-9]+\ [0-9]+$ ]]; then
    echo "$content"
  else
    echo "$1 $cap_shown"
  fi
}

# Prints three lines for one pass's stream. First "<status> <cost> <peak> <summary>": status is ok,
# error, or noplugin; cost is the result's total_cost_usd when that is a finite number, else "-";
# peak is the largest top-level context, "-" when no top-level assistant event carries usage. Second,
# empty when the init event lists nothing beyond code-factory and builtin plugins:
# "plugins <names|none>; mcp <names|none>". Third, "proxy-refused" when the last result event's text
# holds ERR_PROXY_TUNNEL, else empty.
summarize() {
  python3 - "$1" "$2" <<'EOF'
import json, math, sys
path, rc = sys.argv[1], int(sys.argv[2])
init = result = peak = None

def count(v):
    return v if isinstance(v, int) and not isinstance(v, bool) else 0

def names(entries, keep):
    if not isinstance(entries, list):
        return []
    return [" ".join(e["name"].split()) for e in entries
            if isinstance(e, dict) and isinstance(e.get("name"), str) and keep(e)]

for line in open(path, errors="replace"):
    try:
        r = json.loads(line)
    except ValueError:
        continue
    if not isinstance(r, dict):
        continue
    if r.get("type") == "system" and r.get("subtype") == "init":
        init = r
    elif r.get("type") == "result":
        result = r
    elif r.get("type") == "assistant" and r.get("parent_tool_use_id") is None:
        message = r.get("message")
        usage = message.get("usage") if isinstance(message, dict) else None
        if isinstance(usage, dict):
            tokens = sum(count(usage.get(k)) for k in
                         ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
            peak = tokens if peak is None else max(peak, tokens)
if init is not None and "code-factory:manage" not in init.get("slash_commands", []):
    status, why = "noplugin", "code-factory:manage not loaded"
elif result is None:
    status, why = "error", "no result (exit %d)" % rc
elif rc != 0 or result.get("is_error"):
    status, why = "error", "%s (exit %d)" % (result.get("subtype"), rc)
else:
    status, why = "ok", ""
r = result or {}
cost = r.get("total_cost_usd")
if isinstance(cost, bool) or not isinstance(cost, (int, float)) or not math.isfinite(cost):
    cost = "-"
head = (r.get("result") or "").strip().splitlines()
peak = "-" if peak is None else peak
print("%s %s %s session=%s cost=%s turns=%s context=%s%s | %s" % (
    status, cost, peak, r.get("session_id"), cost, r.get("num_turns"), peak,
    " error=" + why if why else "", head[0][:120] if head else ""))
init = init or {}
plugins = names(init.get("plugins"), lambda e: e["name"] != "code-factory"
                and not (isinstance(e.get("source"), str) and e["source"].endswith("@builtin")))
mcp = names(init.get("mcp_servers"), lambda e: True)
print("plugins %s; mcp %s" % (", ".join(plugins) or "none", ", ".join(mcp) or "none")
      if plugins or mcp else "")
text = r.get("result")
print("proxy-refused" if isinstance(text, str) and "ERR_PROXY_TUNNEL" in text else "")
EOF
}

# Prints "<count> <descriptions>" for one pass's stream: count is how many agents the manager launched
# in the background whose completion notification had not arrived by the last result event, matched
# to the launch by tool_use_id; descriptions are their launch descriptions, comma-separated. A stream
# without a result event prints 0.
unfinished_agents() {
  python3 - "$1" <<'EOF'
import json, re, sys

NOTE = re.compile(r"<task-notification>.*?</task-notification>", re.S)
NOTE_ID = re.compile(r"<tool-use-id>\s*([^<\s]+)\s*</tool-use-id>")

def texts(node):
    if isinstance(node, str):
        yield node
    elif isinstance(node, list):
        for item in node:
            yield from texts(item)
    elif isinstance(node, dict):
        for value in node.values():
            yield from texts(value)

launched, done, at_result = {}, set(), None
for line in open(sys.argv[1], errors="replace"):
    try:
        r = json.loads(line)
    except ValueError:
        continue
    if not isinstance(r, dict):
        continue
    kind = r.get("type")
    message = r.get("message")
    top = r.get("parent_tool_use_id") is None and isinstance(message, dict)
    if kind == "assistant" and top and isinstance(message.get("content"), list):
        for block in message["content"]:
            if (isinstance(block, dict) and block.get("type") == "tool_use"
                    and block.get("name") in ("Agent", "Task") and isinstance(block.get("id"), str)
                    and isinstance(block.get("input"), dict) and block["input"].get("run_in_background") is True):
                launched[block["id"]] = str(block["input"].get("description") or "")
    elif kind == "user" and top:
        for text in texts(message.get("content")):
            for note in NOTE.findall(text):
                done.update(NOTE_ID.findall(note))
    elif kind == "system" and r.get("subtype") == "task_notification" and isinstance(r.get("tool_use_id"), str):
        done.add(r["tool_use_id"])
    elif kind == "result":
        at_result = [d for i, d in launched.items() if i not in done]
if not at_result:
    print(0)
else:
    print(len(at_result), ", ".join(" ".join(d.split())[:80] or "(no description)" for d in at_result))
EOF
}

# Prints the exact sum of the running total and one pass's cost ("-" adds nothing), then the sum
# rounded to 4 decimal places without trailing zeros.
add_cost() {
  python3 - "$1" "$2" <<'EOF'
import sys
from decimal import Decimal
total = Decimal(sys.argv[1])
if sys.argv[2] != "-":
    total += Decimal(sys.argv[2])
shown = format(total.quantize(Decimal("0.0001")), "f").rstrip("0").rstrip(".")
print(total, shown or "0")
EOF
}

# Epoch seconds when a pass that hit the plan usage limit can resume; fails when the pass did not
# hit it. An unparseable reset time means an hour from now.
limit_reset() {
  local when now t
  grep -qiE "hit your [^\"]*limit" "$1" || return 1
  when=$(grep -oiE 'resets [^"(\\]*' "$1" | tail -1 | sed -E 's/^resets //I; s/[[:space:]]+$//') || true
  now=$(date +%s)
  if [[ -z $when ]] || ! t=$(date -d "$when" +%s 2>/dev/null); then t=$(( now + 3600 )); fi
  (( t > now )) || t=$(( t + 86400 ))
  echo "$t"
}

# Runs the usage probe (Usage cap, above) and adds its cost to the total.
probe_usage() {
  local probe_cost
  ENABLE_CLAUDEAI_MCP_SERVERS=false "$claude" -p "Reply with the single word ok." --model haiku \
    --max-turns 1 "${mcp_args[@]}" "${settings_args[@]}" --output-format stream-json --verbose \
    9>&- > "$probe" 2>&1 || true
  usage_src=$probe
  read -r _ probe_cost _ < <(summarize "$probe" 0)
  read -r total shown < <(add_cost "$total" "$probe_cost")
}

# The Usage cap check before pass $n. Returns 0 to run the pass, 2 after waiting out a window (redo
# the pick), and 1 after logging a stop line (sets status).
usage_gate() {
  local out window pct reset cap_pct wait_s resume
  [[ $usage_cap == off ]] && return 0
  if [[ -z $usage_src ]]; then
    probe_usage
  fi
  out=$(python3 "$plugin_root/scripts/usage-cap.py" "$usage_src" "$usage_cap" 2>/dev/null) || true
  if [[ $out == "ok -" && $usage_src != "$probe" ]]; then
    probe_usage
    out=$(python3 "$plugin_root/scripts/usage-cap.py" "$usage_src" "$usage_cap" 2>/dev/null) || true
  fi
  [[ $out == over\ * ]] || return 0
  read -r _ window pct reset cap_pct <<< "$out"
  if (( usage_waits >= 3 )); then
    printf '%s stopped: usage cap before pass %d: %s at %s%% of %s%% after 3 waits\n' \
      "$(date +%H:%M)" "$n" "$window" "$pct" "$cap_pct" >> "$log"
    status=1
    return 1
  fi
  usage_waits=$((usage_waits + 1))
  wait_s=$(( reset - $(date +%s) + 120 ))
  (( wait_s <= limit_cap )) || wait_s=$limit_cap
  resume=$(date -d "@$(( $(date +%s) + wait_s ))" +%H:%M)
  printf '%s usage cap before pass %d: %s at %s%% of %s%%; paused until %s\n' \
    "$(date +%H:%M)" "$n" "$window" "$pct" "$cap_pct" "$resume" >> "$log"
  phase "drive-loop paused at the usage cap until $resume"
  sleep "$wait_s"
  usage_src=""   # the reading is stale after the wait: probe again
  return 2
}

status=0
total=0
shown=0
failed=0
limit_waits=0
skipped=0
capped=0
yielded=0
updated=0
passes=yes

# Runs due discovery scanners once, in one discover session under the repo's discovery flock (fd 8).
# Sets passes=no when the session did not load the plugin.
discover_at_start() {
  local dlock due due_rc scanners joined
  dlock=$state/discovery-$(printf '%s' "$factory" | sha1sum | cut -c1-16).lock
  # flock -E tells a held lock (75) from any other failure.
  if ! { exec 8>> "$dlock"; } 2>/dev/null; then
    printf '%s issue: discovery lock unusable (%s); discovery skipped\n' "$(date +%H:%M)" "$dlock" >> "$log"
    return 0
  fi
  local lrc=0
  flock -n -E 75 8 2>/dev/null || lrc=$?
  if (( lrc == 75 )); then
    printf '%s discovery: skipped (another loop of this repo holds the discovery lock)\n' "$(date +%H:%M)" >> "$log"
  elif (( lrc != 0 )); then
    printf '%s issue: discovery lock unusable (%s); discovery skipped\n' "$(date +%H:%M)" "$dlock" >> "$log"
  else
    due=$(bash "$plugin_root/scripts/discovery.sh" due "$factory" 2>/dev/null) && due_rc=0 || due_rc=$?
    if (( due_rc == 1 )); then
      printf '%s discovery: not due\n' "$(date +%H:%M)" >> "$log"
    elif (( due_rc != 0 )); then
      printf '%s issue: discovery.sh due exited %s; discovery skipped\n' "$(date +%H:%M)" "$due_rc" >> "$log"
    else
      mapfile -t scanners <<< "$due"
      joined=$(IFS=,; echo "${scanners[*]}")
      phase "drive-loop discovery ${scanners[*]}"
      pass_phase="drive-loop discovery"
      run_claude "/code-factory:manage $slug discover" 8>&-
      { read -r result cost peak line; IFS= read -r extras || extras=""; } < <(summarize "$stream" "$rc")
      read -r total shown < <(add_cost "$total" "$cost")
      printf '%s discovery: %s due=%s total=%s %s\n' "$(date +%H:%M)" "$result" "$joined" "$shown" "$line" >> "$log"
      if [[ -n $extras ]]; then
        printf '%s issue: discovery loaded more than code-factory: %s\n' "$(date +%H:%M)" "$extras" >> "$log"
      fi
      if (( cap > 0 )) && [[ $peak != - ]] && (( peak >= cap )); then
        printf '%s issue: discovery passed the context cap (%s >= %s) without stopping at a checkpoint\n' \
          "$(date +%H:%M)" "$peak" "$cap" >> "$log"
      fi
      if [[ $result == noplugin ]]; then
        printf '%s stopped: discovery session failed (noplugin); answers are still waiting\n' \
          "$(date +%H:%M)" >> "$log"
        touch "$rerun"
        status=1
        passes=no
      fi
    fi
  fi
  exec 8>&-
}

# Logs the plugin-updated end and sets updated and yielded when a script the loop calls is missing;
# fails when none is.
plugin_updated() {
  local missing
  missing=$(plugin_missing) || return 1
  printf '%s plugin-updated: %s is missing from %s/scripts; %s\n' "$(date +%H:%M)" "$missing" "$plugin_root" \
    "the loop ends and starts again from its drive request" >> "$log"
  updated=1
  yielded=1
}

n=1
# Before discovery, so a waiting interactive session does not also wait out a scan.
if plugin_updated; then
  passes=no
elif lock_cmd yield-requested "$project"; then
  printf '%s stopped before pass 1: an interactive session is waiting for the manager lock\n' \
    "$(date +%H:%M)" >> "$log"
  yielded=1
  passes=no
else
  discover_at_start
fi
[[ $passes == yes ]] && for ((n = 1; n <= max; n++)); do
  # Before the rerun marker is cleared, so a queued answer survives a yield.
  plugin_updated && break
  if lock_cmd yield-requested "$project"; then
    printf '%s stopped before pass %d: an interactive session is waiting for the manager lock\n' \
      "$(date +%H:%M)" "$n" >> "$log"
    yielded=1
    break
  fi
  rm -f "$rerun"   # this pass sees every answer recorded so far
  before=$(fingerprint)
  pick=$(CODE_FACTORY_DRIVE_PASS=1 bash "$plugin_root/scripts/next.sh" "$project" ${lean:+"$lean"} 2>/dev/null) ||
    pick=""
  forced=no
  [[ $pick == *"forced: yes"* ]] && forced=yes
  pick_line=$(sed -n 's/^pick: //p' <<< "$pick")
  if [[ $pick_line == wait || $pick_line == drained ]]; then
    printf '%s pass %d not run: next.sh pick %s (%s)\n' "$(date +%H:%M)" "$n" "$pick_line" \
      "$(sed -n 's/^why: //p' <<< "$pick")" >> "$log"
    break
  fi
  gate=0
  usage_gate || gate=$?
  (( gate == 1 )) && break
  if (( gate == 2 )); then
    n=$((n - 1))
    continue
  fi
  phase "drive-loop pass $n of $max starting"
  pass_phase="drive-loop pass $n of $max"
  driven=""
  if [[ $pass_driver == script && -z $lean && $pick_line == run ]]; then
    run_driver
    { read -r result cost reset line; IFS= read -r driver_reason || driver_reason=""; mapfile -t agent_lines; } \
      < <(summarize_driver "$stream" "$rc")
    for agent_line in "${agent_lines[@]}"; do
      printf '%s %s\n' "$(date +%H:%M)" "$agent_line" >> "$log"
    done
    read -r total shown < <(add_cost "$total" "$cost")
    if [[ $result == handoff ]]; then
      printf '%s driver: needs-manager (%s), cost %s; pass %d runs as a drive once session\n' \
        "$(date +%H:%M)" "${driver_reason:-no reason}" "$cost" "$n" >> "$log"
    else
      driven=yes peak=- extras="" refused=""
    fi
  fi
  if [[ -z $driven ]]; then
    run_claude "/code-factory:manage $slug drive once${lean:+ $lean}"
    { read -r result cost peak line; IFS= read -r extras || extras=""; IFS= read -r refused || refused=""; } \
      < <(summarize "$stream" "$rc")
    read -r total shown < <(add_cost "$total" "$cost")
    reset=$(limit_reset "$stream") || reset=-
  fi
  # Kept apart from changed, which the unfinished-agent and cap rules override.
  moved=yes
  [[ $(fingerprint) == "$before" ]] && moved=no
  changed=$moved
  unfinished=0
  hit=""
  if [[ -z $driven ]]; then
    read -r unfinished agents < <(unfinished_agents "$stream") || unfinished=0
    # Both before the skip branch below, so a killed agent's or a capped pass is rerun rather than
    # counted as skipped.
    [[ $unfinished != 0 && $result == ok ]] && changed=yes
    if capped_at=$(cap_hit "$peak"); then
      hit=yes
      [[ $result == ok ]] && changed=yes
    fi
  fi
  # A pass the usage cap ended early is resumed after the Usage cap wait, never counted unchanged.
  if [[ $usage_cap != off && $result == ok ]] &&
    [[ $(python3 "$plugin_root/scripts/usage-cap.py" "$stream" "$usage_cap" 2>/dev/null) == over\ * ]]; then
    changed=yes
  fi
  printf '%s pass %d: %s changed=%s total=%s %s\n' "$(date +%H:%M)" "$n" "$result" "$changed" "$shown" "$line" >> "$log"
  if [[ -n $hit ]]; then
    printf '%s cap: pass %d ended at context %s (cap %s)\n' "$(date +%H:%M)" "$n" "${capped_at% *}" \
      "${capped_at#* }" >> "$log"
  elif (( cap > 0 )) && [[ $peak != - ]] && (( peak >= cap )); then
    printf '%s issue: pass %d passed the context cap (%s >= %s) without stopping at a checkpoint\n' \
      "$(date +%H:%M)" "$n" "$peak" "$cap" >> "$log"
  fi
  if [[ -n $extras ]]; then
    printf '%s issue: pass %d loaded more than code-factory: %s\n' "$(date +%H:%M)" "$n" "$extras" >> "$log"
  fi
  if [[ $unfinished != 0 ]]; then
    printf '%s issue: %s background agent(s) still running when pass %d ended: %s\n' \
      "$(date +%H:%M)" "$unfinished" "$n" "$agents" >> "$log"
  fi
  # A usage-limit pass is not a failure: wait for the reset (capped) and redo it, at most 3 times
  # in a row, without counting it toward the pass cap.
  if [[ $result != ok && $reset != - ]] && (( limit_waits < 3 )); then
    limit_waits=$((limit_waits + 1))
    wait_s=$(( reset - $(date +%s) + 120 ))
    (( wait_s <= limit_cap )) || wait_s=$limit_cap
    resume=$(date -d "@$(( $(date +%s) + wait_s ))" +%H:%M)
    printf '%s pass %d hit the usage limit; paused until %s\n' "$(date +%H:%M)" "$n" "$resume" >> "$log"
    phase "drive-loop paused for the usage limit until $resume"
    touch "$rerun"
    sleep "$wait_s"
    n=$((n - 1))
    continue
  fi
  if [[ $result != ok ]]; then
    touch "$rerun"   # answers this pass should have handled still need a pass
    failed=$((failed + 1))
    if [[ -n $refused ]]; then
      printf '%s stopped: pass failed (%s): the sandbox proxy refused the model API connection; from a normal shell (a ! command runs in the same sandbox), run bash %s/scripts/allow.sh --with-network %s; answers are still waiting\n' \
        "$(date +%H:%M)" "$result" "$plugin_root" "$repo" >> "$log"
      status=1
      break
    fi
    if [[ $result == noplugin || $failed -ge 2 ]]; then
      printf '%s stopped: pass failed (%s); answers are still waiting\n' "$(date +%H:%M)" "$result" >> "$log"
      status=1
      break
    fi
    phase "drive-loop pass $n failed; retrying in ${retry_wait}s"
    sleep "$retry_wait"
    continue
  fi
  failed=0
  limit_waits=0
  if [[ -n $hit && $moved == no ]]; then
    capped=$((capped + 1))
    if (( capped >= 2 )); then
      printf '%s stopped: two passes in a row hit the context cap without changing state\n' \
        "$(date +%H:%M)" >> "$log"
      status=1
      break
    fi
  else
    capped=0
  fi
  if [[ $changed == no && $forced == yes ]]; then
    skipped=$((skipped + 1))
    if (( skipped >= 2 )); then
      printf '%s stopped: two passes in a row changed nothing despite next.sh pick %s\n' \
        "$(date +%H:%M)" "$pick_line" >> "$log"
      status=1
      break
    fi
    printf '%s pass %d skipped next.sh pick %s; running it again\n' "$(date +%H:%M)" "$n" "$pick_line" >> "$log"
    continue
  fi
  skipped=0
  if [[ $changed == no ]]; then
    [[ -f $rerun ]] && continue
    break
  fi
done
[[ $passes == yes ]] && (( n > max )) && printf '%s stopped at the %d-pass cap\n' "$(date +%H:%M)" "$max" >> "$log"
printf '%s total cost: %s\n' "$(date +%H:%M)" "$shown" >> "$log"
printf '%s ended\n' "$(date +%H:%M)" >> "$log"
echo "$log"
if (( yielded || (status == 0 && n <= max) )); then
  # An answer that arrived after the last pass looked found the loop still running and only queued
  # a pass. Drop both locks first, then check (or, after a yield, leave the drive request), so a later
  # start runs its own loop instead of queueing on this one.
  kill "$renewer" 2>/dev/null || true
  release_rc=0
  lock_cmd release "$project" >/dev/null || release_rc=$?
  (( release_rc == 0 || updated )) || exit "$release_rc"
  if (( release_rc != 0 )); then
    # With lock itself gone the release fails, so the stopped renewer's lease must lapse before the
    # request exists: a start from it that met this loop's stale lease would drop it as routed.
    lease=${CODE_FACTORY_LOCK_LEASE:-60}
    if [[ $lease =~ ^[0-9]{1,18}$ ]] && (( 10#$lease >= 1 )); then
      lease=$((10#$lease))
    else
      lease=60
    fi
    sleep "$lease"
  fi
  trap - EXIT
  exec 9>&-
  if (( yielded )); then
    leave_request || exit 1
  elif [[ -f $rerun ]]; then
    echo "an answer arrived as the loop ended; starting again"
    # Resolved before the exec, so a missing drive-loop takes this branch instead of ending the shell.
    restart=()
    mapfile -d '' -t restart < <(python3 - "$plugin_root/scripts" ${lean:+--lean} "$project" 2>/dev/null <<'EOF'
import sys
sys.path.insert(0, sys.argv[1])
import plugin
sys.stdout.write("".join(a + "\0" for a in plugin.script_cmd("drive-loop", *sys.argv[2:])))
EOF
    ) && wait $! || restart=()
    if (( ${#restart[@]} == 0 )); then
      echo "drive-loop.sh: cannot start again: no drive-loop script (.py or .sh) in" \
        "$plugin_root/scripts; leaving a drive request" >&2
      leave_request || exit 1
      exit 1
    fi
    exec "${restart[@]}"
  fi
fi
exit "$status"

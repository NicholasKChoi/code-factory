"""The claude and pass-driver stubs, the loop's environment, and the plugin copies shared by the
drive-loop acceptance tests."""
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess

from fixture import PLUGIN_ROOT

STUB = """#!/usr/bin/env python3
import fcntl, json, os, subprocess, sys, time

if sys.argv[1:3] == ["plugin", "list"]:
    print(os.environ.get("STUB_PLUGINS", "[]"))
    sys.exit(int(os.environ.get("STUB_PLUGINS_RC", "0")))
if sys.argv[1:3] == ["-p", "Reply with the single word ok."]:
    # The usage probe: answers with the STUB_PROBE utilization (five_hour, an hour from reset), counted
    # in STUB_PROBES, and takes no step.
    with open(os.environ["STUB_PROBES"], "a") as f:
        f.write(json.dumps(sys.argv[1:]) + "\\n")
    if os.environ.get("STUB_PROBE"):
        print(json.dumps({"type": "rate_limit_event", "rate_limit_info": {"unifiedWindows": {"five_hour": {
            "utilization": float(os.environ["STUB_PROBE"]), "resetsAt": int(time.time()) + 3600}}}}))
    print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "total_cost_usd": 0.001,
                      "result": "ok"}))
    sys.exit(0)
# Whether this session holds a descriptor on the discovery lock file, and whether a fresh open of it
# can take the flock (None: no lock file).
dlock, dlock_fds, dlock_free = os.environ["STUB_DLOCK"], None, None
if os.path.isfile(dlock):
    dlock_fds = sum(os.path.realpath("/proc/self/fd/" + fd) == dlock for fd in os.listdir("/proc/self/fd"))
    with open(dlock) as f:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            dlock_free = True
        except OSError:
            dlock_free = False
with open(os.environ["STUB_CALLS"], "a") as f:
    f.write(json.dumps({"argv": sys.argv[1:], "env": {k: os.environ.get(k) for k in (
        "CODE_FACTORY_DRIVE_PASS", "CODE_FACTORY_DRIVE_STREAM", "CODE_FACTORY_DRIVE_CONTEXT_CAP",
        "CODE_FACTORY_DRIVE_USAGE_CAP", "CODE_FACTORY_DRIVE_PROJECT", "CODE_FACTORY_DRIVE_PHASE",
        "ENABLE_CLAUDEAI_MCP_SERVERS")}, "lock_owner": os.environ.get("CODE_FACTORY_LOCK_OWNER"),
        "dlock_fds": dlock_fds, "dlock_free": dlock_free,
        "claude_args_env": os.environ.get("CODE_FACTORY_DRIVE_CLAUDE_ARGS")}) + "\\n")
counter = os.environ["STUB_COUNTER"]
n = int(open(counter).read()) if os.path.exists(counter) else 0
open(counter, "w").write(str(n + 1))
step = json.load(open(os.environ["STUB_STEPS"]))[n]
# Plugin files the session removes or writes, as a pull-main under the running loop would.
for path in step.get("remove", []):
    os.remove(path)
for path, text in step.get("write", {}).items():
    with open(path, "w") as f:
        f.write(text)
time.sleep(step.get("pause", 0))
if step.get("lock_status"):
    done = subprocess.run([sys.executable, os.path.join(os.environ["STUB_PLUGIN_ROOT"], "scripts", "lock.py"), "status",
                           os.environ["STUB_PROJECT"]], capture_output=True, text=True)
    with open(step["lock_status"], "a") as f:
        f.write(done.stdout)
if not step.get("no_init"):
    init = {"type": "system", "subtype": "init",
            "slash_commands": [] if step.get("noplugin") else ["code-factory:manage"]}
    for field in ("plugins", "mcp_servers"):
        if field in step:
            init[field] = step[field]
    print(json.dumps(init))
for parent, usage in step.get("usage", []):
    message = {"role": "assistant", "content": []}
    if usage is not None:
        message["usage"] = usage
    print(json.dumps({"type": "assistant", "parent_tool_use_id": parent, "message": message}), flush=True)
if step.get("check"):
    subprocess.run([sys.executable, os.path.join(os.environ["STUB_PLUGIN_ROOT"], "scripts", "pass-context.py"),
                    "check", "gate"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
if "marker" in step:
    with open(os.environ["STUB_MARKER"], "w") as f:
        f.write(step["marker"])
if "changed" in step:
    with open(os.path.join(os.environ["STUB_PROJECT"], "TASK-GRAPH.md"), "a") as f:
        f.write("pass %d\\n" % n)
stale_body = os.path.join(os.environ["STUB_PROJECT"], "reports", "pr-7-stale-body-1.md")
if step.get("stale_body") == "create":
    with open(stale_body, "w") as f:
        f.write("<!-- head: %d -->\\nbody\\n" % n)
elif step.get("stale_body") == "delete":
    os.remove(stale_body)
if "yield_age" in step:
    open(os.environ["STUB_YIELD"], "w").close()
    t = time.time() - step["yield_age"]
    os.utime(os.environ["STUB_YIELD"], (t, t))
if step.get("rerun"):
    open(os.environ["STUB_RERUN"], "w").close()
if step.get("start_from_answer"):
    # The bot's start of a second loop while this pass runs.
    env = {k: v for k, v in os.environ.items() if k not in ("CODE_FACTORY_LOCK_OWNER", "CODE_FACTORY_DRIVE_PASS")}
    done = subprocess.run(["bash", os.path.join(os.environ["STUB_PLUGIN_ROOT"], "scripts", "drive-loop.sh"),
                           "--from-answer", os.environ["STUB_PROJECT"]],
                          env=env, capture_output=True, text=True, timeout=10)
    with open(os.environ["STUB_NESTED"], "a") as f:
        f.write(json.dumps([done.returncode, done.stdout]) + "\\n")
if step.get("linger"):
    # A process the session leaves running, holding every descriptor the session inherited.
    lingering = subprocess.Popen(["sleep", str(step.get("linger_s", 3))], close_fds=False,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    if os.environ.get("STUB_LINGER_PID"):
        with open(os.environ["STUB_LINGER_PID"], "a") as f:
            f.write("%d\\n" % lingering.pid)

def agent_event(kind, ident):
    if kind in ("bg", "fg", "sub_bg"):
        block = {"type": "tool_use", "id": ident, "name": "Agent",
                 "input": {"description": "agent " + ident, "prompt": "p"}}
        if kind != "fg":
            block["input"]["run_in_background"] = True
        parent = "toolu_parent" if kind == "sub_bg" else None
        print(json.dumps({"type": "assistant", "parent_tool_use_id": parent,
                          "message": {"role": "assistant", "content": [block]}}))
    elif kind == "note":
        text = ("<task-notification>\\n<task-id>t-%s</task-id>\\n<tool-use-id>%s</tool-use-id>\\n"
                "<status>completed</status>\\n</task-notification>" % (ident, ident))
        print(json.dumps({"type": "user", "parent_tool_use_id": None,
                          "message": {"role": "user", "content": [{"type": "text", "text": text}]}}))
    elif kind == "sys_note":
        print(json.dumps({"type": "system", "subtype": "task_notification", "tool_use_id": ident,
                          "status": "completed"}))
    elif kind == "raw":
        print(ident)

for kind, ident in step.get("agents", []):
    agent_event(kind, ident)
if not step.get("no_result"):
    result = {"type": "result", "subtype": "success", "is_error": step.get("failed", False),
              "session_id": "s%d" % n, "num_turns": 1, "result": step.get("result_text", "headline %d" % n)}
    if "cost" in step:
        result["total_cost_usd"] = step["cost"]
    print(json.dumps(result))
for kind, ident in step.get("after_result", []):
    agent_event(kind, ident)
sys.exit(1 if step.get("failed") or step.get("no_result") else 0)
"""

# Stands in for python3 on the loop's PATH. The loop's lock release after its first pass queues a rerun,
# once, so the loop's clean-exit block finds the marker and hands off to a fresh loop.
RELEASE_STUB = """#!/usr/bin/env bash
if [[ ${2:-} == exec && ${3:-} == lock && ${4:-} == release ]]; then
  done=$(dirname "$STUB_COUNTER")/handoff-queued
  if [[ -f $STUB_COUNTER && $(<"$STUB_COUNTER") == 1 && ! -e $done ]]; then
    : > "$done"
    : > "$STUB_RERUN"
  fi
fi
exec "$REAL_PYTHON3" "$@"
"""

# Stands in for run-pass.py: records its call, applies its step's state changes, then prints the
# step's canned stdout and exits with its code (a step past the list exits 99 with no output).
DRIVER_STUB = """#!/usr/bin/env python3
import json, os, re, signal, subprocess, sys

counter = os.environ["DRIVER_COUNTER"]
n = int(open(counter).read()) if os.path.exists(counter) else 0
open(counter, "w").write(str(n + 1))
lock = os.environ["DRIVER_LOCK"]
lock_fds = sum(os.path.realpath("/proc/self/fd/" + fd) == lock for fd in os.listdir("/proc/self/fd"))
with open(os.environ["DRIVER_CALLS"], "a") as f:
    f.write(json.dumps({"argv": sys.argv[1:], "cwd": os.getcwd(), "lock_fds": lock_fds, "env": {
        k: os.environ.get(k) for k in ("CODE_FACTORY_DRIVE_PASS", "CODE_FACTORY_LOCK_OWNER",
                                       "ENABLE_CLAUDEAI_MCP_SERVERS", "CODE_FACTORY_DRIVE_CLAUDE_ARGS")}}) + "\\n")
steps = json.load(open(os.environ["DRIVER_STEPS"]))
if n >= len(steps):
    sys.exit(99)
step = steps[n]
project = os.environ["STUB_PROJECT"]
if step.get("graph"):
    with open(os.path.join(project, "TASK-GRAPH.md"), "a") as f:
        f.write("driver %d\\n" % n)
if step.get("ticket"):
    os.makedirs(os.path.join(project, "tickets"), exist_ok=True)
    with open(os.path.join(project, "tickets", "ENG-001-t.md"), "a") as f:
        f.write("driver %d\\n" % n)
if "set_field" in step:
    repo_md = os.path.join(os.path.dirname(os.path.dirname(project)), "REPO.md")
    text = re.sub(r"(?m)^passDriver:.*$", "passDriver: " + step["set_field"], open(repo_md).read())
    open(repo_md, "w").write(text)
if step.get("linger"):
    lingering = subprocess.Popen(["sleep", "8"], close_fds=False, stdout=subprocess.DEVNULL,
                                 stderr=subprocess.DEVNULL, start_new_session=True)
    with open(os.environ["STUB_LINGER_PID"], "a") as f:
        f.write("%d\\n" % lingering.pid)
sys.stderr.write(step.get("stderr", ""))
sys.stdout.write(step.get("stdout", ""))
sys.stdout.flush()
if step.get("signal"):
    os.kill(os.getpid(), step["signal"])
sys.exit(step.get("exit", 0))
"""

# Stands in for mv and ln on the loop's PATH. A move or link onto the drive request first records
# whether the loop's flock and the project's manager lock are free at that moment, the moment the
# request first exists. With LAND_FIRST set, a request with that content is written just before the
# real command, as control.py landing one at that moment would; with FAIL_REQUEST set, the command
# fails without touching the request. With SWEEP_ONCE set, the first such write is followed by a
# request sweep that ignores the locks: it removes the request and starts a --from-answer loop, as a
# bot that spends the request would.
WRITE_SHIM = """#!/usr/bin/env bash
real=REAL_$(basename "$0" | tr a-z A-Z)
real=${!real}
if [[ ${*: -1} == "$WATCH_REQUEST" ]]; then
  flock -n "$WATCH_FLOCK" true && f=free || f=held
  [[ -z $(python3 "$WATCH_LOCK" status "$WATCH_PROJECT") ]] && m=free || m=held
  echo "flock=$f manager=$m" >> "$WATCH_LOG"
  [[ -n ${FAIL_REQUEST:-} ]] && exit 1
  [[ -n ${LAND_FIRST:-} ]] && printf %s "$LAND_FIRST" > "$WATCH_REQUEST"
  "$real" "$@" || exit
  if [[ -n ${SWEEP_ONCE:-} && ! -e $SWEEP_ONCE ]]; then
    : > "$SWEEP_ONCE"
    rm -f "$WATCH_REQUEST"
    env -u CODE_FACTORY_LOCK_OWNER -u CODE_FACTORY_DRIVE_PASS \\
      bash "$WATCH_LOOP" --from-answer "$WATCH_PROJECT" >> "$SWEEP_OUT" 2>&1
  fi
  exit 0
fi
exec "$real" "$@"
"""

# The loop's lock renewer wakes every 20 s; a finished loop must close its output well before that.
CAPTURE_TIMEOUT = 10


def state_file(s, suffix):
    key = hashlib.sha1(s.project.encode()).hexdigest()[:16]
    return os.path.join(s.root, "state", "code-factory", "drive-%s.%s" % (key, suffix))


def discovery_lock(s):
    key = hashlib.sha1(s.factory.encode()).hexdigest()[:16]
    return os.path.join(s.root, "state", "code-factory", "discovery-%s.lock" % key)


def discovery_off(s, due=()):
    """Turns every discovery scanner but those in due off, so next.py forces no pick unless a test
    adds one. A factory without REPO.md is left as it is."""
    path = os.path.join(s.factory, "REPO.md")
    if not os.path.exists(path):
        return
    with open(path) as f:
        text = f.read()
    for scanner in ("docs", "standalone", "milestone"):
        interval = "24h" if scanner in due else '""'
        text = re.sub(rf'(?m)^(  {scanner}:)\s*\S+', rf'\1 {interval}', text, count=1)
    with open(path, "w") as f:
        f.write(text)


def stub_env(s, steps, due=(), **env):
    """Writes the claude stub and its steps into the scratch, turns the discovery scanners but those in
    due off, and returns the environment a loop under the stub runs in; None values are dropped."""
    discovery_off(s, due)
    stub = os.path.join(s.root, "bin", "claude-stub")
    with open(stub, "w") as f:
        f.write(STUB)
    os.chmod(stub, os.stat(stub).st_mode | stat.S_IXUSR)
    steps_file = os.path.join(s.root, "steps.json")
    with open(steps_file, "w") as f:
        json.dump(steps, f)
    env = {
        **s.env,
        "CLAUDE_BIN": stub,
        "STUB_STEPS": steps_file,
        "STUB_COUNTER": os.path.join(s.root, "counter"),
        "STUB_PROJECT": s.project,
        "STUB_YIELD": state_file(s, "yield"),
        "STUB_RERUN": state_file(s, "rerun"),
        "STUB_CALLS": os.path.join(s.root, "calls.jsonl"),
        "STUB_PLUGIN_ROOT": PLUGIN_ROOT,
        "STUB_MARKER": state_file(s, "out.cap"),
        "STUB_DLOCK": discovery_lock(s),
        "STUB_LINGER_PID": os.path.join(s.root, "linger.pid"),
        "STUB_PROBES": os.path.join(s.root, "probes.jsonl"),
        "CODE_FACTORY_DRIVE_RETRY_WAIT": "0",
        "CODE_FACTORY_DRIVE_DEBOUNCE": "0",
        # Most cases pin the cap they assert; CapValidationTest passes None to test the default.
        "CODE_FACTORY_DRIVE_CONTEXT_CAP": "120000",
        # UsageCapTest turns the usage cap on; elsewhere it is off, so no probe runs.
        "CODE_FACTORY_DRIVE_USAGE_CAP": "off",
        **env,
    }
    return {k: v for k, v in env.items() if v is not None}


def start(s, steps, flags=(), due=(), plugin=PLUGIN_ROOT, cwd=None, script=None, **env):
    """Runs plugin's loop (or script, a path from cwd, default the code repo) on a stubbed claude,
    with the scanners in due due, and returns the finished process."""
    env = stub_env(s, steps, due, **env)
    return subprocess.run(
        ["bash", script or os.path.join(plugin, "scripts/drive-loop.sh"), *flags, s.project],
        cwd=cwd or s.code, env=env, capture_output=True, text=True, timeout=CAPTURE_TIMEOUT)


def plugin_copy(s):
    """A plugin root holding a copy of this plugin's scripts and bot."""
    root = os.path.join(s.root, "plugin")
    ignore = shutil.ignore_patterns("__pycache__")
    shutil.copytree(os.path.join(PLUGIN_ROOT, "scripts"), os.path.join(root, "scripts"), ignore=ignore)
    shutil.copytree(os.path.join(PLUGIN_ROOT, "bot"), os.path.join(root, "bot"), ignore=ignore)
    return root


def driver_plugin(s):
    """A plugin root holding this plugin's scripts and bot, with run-pass.py replaced by the stub."""
    root = plugin_copy(s)
    with open(os.path.join(root, "scripts", "run-pass.py"), "w") as f:
        f.write(DRIVER_STUB)
    return root

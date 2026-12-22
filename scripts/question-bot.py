#!/usr/bin/env python3
"""Runs the Discord question bot (bot/run.py) in the background: one process serves every registered
board (or, after start --only, one board), and a wrapper restarts it if it exits.
Usage: question-bot.py start [[--respect-manual] [--only] QUESTIONS.md]
                                              register the board, then start or restart the bot;
                                              with --respect-manual, when the PROJECT.md beside the
                                              board sets questionBot: manual, register and start nothing;
                                              with --only, serve just that board and leave the registry
                                              alone (refused with exit 1 while the service is installed);
                                              start --respect-manual leaves a running --only bot alone
                                              (it registers the board, and prints skipped: for another
                                              board) until a plain start, forget, stop, or install-service
                                              ends the --only run, or the bot dies
       question-bot.py stop | status
       question-bot.py forget <QUESTIONS.md>  stop serving a board
       question-bot.py install-service | uninstall-service
                                              run the bot as a systemd user service (Linux), which
                                              starts at login (or boot, with linger) and restarts it
       question-bot.py run                    the bot in the foreground; what the service runs
With the service installed and enabled, start restarts it through systemctl instead of starting its
own copy; with it installed but not enabled, start runs its own copy, and replaces a mismatched own
copy itself.
Exit codes of start, and of forget while boards remain: 0 started, already running, or skipped;
1 failure; 4 the service is installed but this session cannot reach the systemd user manager, so
nothing was started or stopped: a normal-shell: line, then the command to run from a shell outside
Claude Code;
5 the service is installed and reachable but not enabled, and the running bot is the service's own
process (systemd reports the unit's main PID as the PID in bot.pid) and does not match this start
(board set, plugin path, or committed bot/ code), so start cannot restart it: the running bot, bot.pid, and bot.signature are left as they are (the board registry keeps this call's change), and
stdout holds a needs-you: line, then the enable command on the next line, to run once from a shell
outside Claude Code so later starts restart the bot themselves. A unit that is stopped, or whose main
process is not the recorded bot (it fails on the bot lock another copy holds), does not count.
When the main PID query fails, start stops nothing and exits 1.
Settings come from ~/.config/code-factory/discord.env (see docs/guide.md). discord.py is installed into
~/.local/share/code-factory/bot-venv on first start, with uv when present.
"""
import fcntl
import hashlib
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOME = os.environ.get("HOME") or os.path.expanduser("~")
STATE = os.path.join(os.environ.get("XDG_STATE_HOME") or os.path.join(HOME, ".local", "state"), "code-factory")
VENV = os.path.join(os.environ.get("XDG_DATA_HOME") or os.path.join(HOME, ".local", "share"), "code-factory",
                    "bot-venv")
ENV_FILE = os.environ.get("CODE_FACTORY_DISCORD_ENV") or os.path.join(HOME, ".config", "code-factory",
                                                                       "discord.env")
BOARDS = os.path.join(STATE, "bot-boards")  # one absolute QUESTIONS.md path per line
UNIT = "code-factory-bot.service"
UNIT_FILE = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.join(HOME, ".config"), "systemd", "user",
                         UNIT)
PIDFILE = os.path.join(STATE, "bot.pid")
SIGFILE = os.path.join(STATE, "bot.signature")
ONLYFILE = os.path.join(STATE, "bot.only")  # the board of the running bot, when start --only started it
LOG = os.path.join(STATE, "bot.log")
BOTLOCK = os.path.join(STATE, "bot.lock")  # held by the running bot's wrapper, whatever PID namespace started it
STALE_SCRIPT = os.path.join(ROOT, "scripts", "question-bot.sh")
SPACE = "[ \t\n\v\f\r]"
MANUAL = re.compile(rf"questionBot:{SPACE}*manual{SPACE}*(#.*)?")

# The wrapper start launches: it takes the bot lock (the descriptor in argv[1]), reports held or lost in
# the file argv[2], then runs the bot (argv[3] argv[4]/bot/run.py argv[5:]) in a loop. Each bot child
# gets the lock descriptor too, so a bot whose wrapper was killed still holds the lock. A bot that cannot be
# launched counts as a bot exit with the shell's code for it (127 missing, 126 not executable), and the loop
# goes on holding the lock.
WRAPPER = r"""
import fcntl, os, signal, subprocess, sys, time
fd, took, python, root, boards = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:]
def stamp():
    return time.strftime("%Y-%m-%d %H:%M:%S")
try:
    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
except OSError:
    with open(took, "w") as f:
        f.write("lost\n")
    sys.exit(0)
with open(took, "w") as f:
    f.write("held\n")
def stopped(signum, frame):
    print(stamp() + " bot wrapper stopped by a signal", flush=True)
    os._exit(0)
for s in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
    signal.signal(s, stopped)
while True:
    try:
        rc = subprocess.call([python, root + "/bot/run.py", *boards], pass_fds=(fd,))
    except FileNotFoundError:
        rc = 127
    except OSError:
        rc = 126
    print("%s bot exited with %d; restarting in 10s" % (stamp(), 128 - rc if rc < 0 else rc), flush=True)
    time.sleep(10)
"""


def err(text):
    print(text, file=sys.stderr)


def call(*cmd, quiet=False, capture=False):
    """Runs a tool found on PATH: (exit code, stdout when `capture`). A missing tool is exit 127."""
    try:
        done = subprocess.run(list(cmd), stdout=subprocess.PIPE if capture else None,
                              stderr=subprocess.DEVNULL if quiet else None, text=True)
    except FileNotFoundError:
        return 127, ""
    return done.returncode, (done.stdout or "")


def must(*cmd):
    """Runs a tool the way `set -e` does: its failure ends this script with its exit code."""
    code, _ = call(*cmd)
    if code == 127 and not shutil.which(cmd[0]):
        err(f"{sys.argv[0]}: {cmd[0]}: command not found")
    if code:
        sys.exit(code)


def read(path):
    """The file's text with trailing newlines dropped, as `$(cat path)` gives; "" when unreadable."""
    try:
        with open(path) as f:
            return f.read().rstrip("\n")
    except OSError:
        return ""


def size(path):
    try:
        return os.path.getsize(path)
    except OSError:
        return 0


def remove(*paths):
    for path in paths:
        try:
            os.remove(path)
        except FileNotFoundError:
            pass


def running():
    """The bot runs while its lock is held. The pid file alone can lie: a start from a sandboxed session
    records a PID from that session's namespace."""
    fd = os.open(BOTLOCK, os.O_RDONLY | os.O_CREAT, 0o666)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return False
    except OSError:
        return True
    finally:
        os.close(fd)


def bot_pid():
    """The recorded PID, only when it is this plugin's bot wrapper in this namespace; else None."""
    pid = read(PIDFILE)
    if not re.fullmatch("[0-9]+", pid):
        return None
    try:
        with open(f"/proc/{pid}/cmdline", "rb") as f:
            return pid if b"bot/run.py" in f.read() else None
    except OSError:
        return None


def stop():
    pid = bot_pid()
    if pid:
        try:
            os.killpg(int(pid), signal.SIGTERM)
        except OSError:
            try:
                os.kill(int(pid), signal.SIGTERM)
            except OSError:
                pass
    for _ in range(50):
        if not running():
            break
        time.sleep(0.1)
    if running():
        err(f"the bot runs outside this session's view (log {LOG}); stop it with question-bot.py stop from a "
            "normal shell")
        return False
    remove(PIDFILE, SIGFILE, ONLYFILE)
    return True


def same_file(a, b):
    try:
        with open(a, "rb") as fa, open(b, "rb") as fb:
            return fa.read() == fb.read()
    except OSError:
        return False


def ensure_venv():
    req, stamp, python = os.path.join(ROOT, "bot", "requirements.txt"), os.path.join(VENV, ".requirements"), \
        os.path.join(VENV, "bin", "python")
    has_python = os.access(python, os.X_OK)
    if has_python and same_file(req, stamp):
        return
    if shutil.which("uv"):
        if not has_python:
            must("uv", "venv", "-q", VENV)
        must("uv", "pip", "install", "-q", "--python", python, "-r", req)
    else:
        if not has_python:
            must("python3", "-m", "venv", VENV)
        must(python, "-m", "pip", "install", "-q", "-r", req)
    shutil.copyfile(req, stamp)


def only_run():
    """The board the running bot serves under start --only, else None. A record left by a dead bot is
    cleared."""
    if running() and size(ONLYFILE) > 0:
        return read(ONLYFILE)
    remove(ONLYFILE)
    return None


def registered():
    """The registry's lines as `while read -r` gives them: trimmed, and an unterminated last line dropped."""
    try:
        with open(BOARDS) as f:
            text = f.read()
    except OSError:
        return []
    return [line.strip(" \t") for line in text.split("\n")[:-1]]


def boards_list(only_board):
    """The served boards (the registry, or only_board) and their signature; exits 1 without settings or
    boards."""
    if size(ENV_FILE) == 0:
        err(f"no settings at {ENV_FILE}; see docs/guide.md in the code-factory plugin, Answering questions from "
            "Discord")
        sys.exit(1)
    if only_board:
        boards = [only_board]
    else:
        boards = sorted({b for b in registered() if os.path.isfile(b)})
        with open(BOARDS, "w") as f:
            f.write("".join(b + "\n" for b in boards) or "\n")
        if not boards:
            err("no boards registered; pass a QUESTIONS.md path")
            sys.exit(1)
    # The bot restarts when the board set, the plugin path, or the committed bot/ tree changed: a pull
    # keeps the path, so the path alone misses new bot code. Empty outside a git checkout.
    _, tree = call("git", "-C", ROOT, "rev-parse", "-q", "--verify", "HEAD:bot", quiet=True, capture=True)
    text = "".join(line + "\n" for line in [ROOT, tree.rstrip("\n"), *boards])
    return boards, hashlib.sha1(text.encode()).hexdigest()[:16]


def in_unit():
    return bool(os.environ.get("INVOCATION_ID"))


def reachable():
    return shutil.which("systemctl") is not None and call("systemctl", "--user", "show-environment",
                                                          quiet=True, capture=True)[0] == 0


def enabled():
    return call("systemctl", "--user", "is-enabled", "-q", UNIT, quiet=True)[0] == 0


def service():
    """True when the service is installed, systemctl reaches the user manager, and the unit is enabled.
    False inside a unit's own start (systemd sets INVOCATION_ID), which must not restart itself."""
    return not in_unit() and os.path.isfile(UNIT_FILE) and shutil.which("systemctl") is not None and enabled()


def manual_project(path):
    """True when the PROJECT.md at `path` sets questionBot: manual in its front matter."""
    try:
        with open(path, encoding="latin-1") as f:
            text = f.read()
    except OSError:
        return False
    lines = text.split("\n")
    if lines[-1] == "":
        lines.pop()
    for n, line in enumerate(lines, 1):
        if (n == 1 and line != "---") or (n > 1 and line == "---"):
            return False
        if MANUAL.fullmatch(line):
            return True
    return False


def await_login(start):
    """Waits for "logged in as" in the log after byte offset `start`; prints the reason when it does not."""
    raw = os.environ.get("CODE_FACTORY_BOT_LOGIN_WAIT") or "45"
    new = ""
    for _ in range(int(raw) if raw.isdigit() else 0):
        time.sleep(1)
        try:
            with open(LOG, "rb") as f:
                f.seek(start - 1)
                new = f.read().decode(errors="replace").rstrip("\n")
        except OSError:
            new = ""
        if "logged in as" in new:
            return True
        if "bot exited with" in new:
            break
    err(f"the bot did not log in to Discord (log: {LOG}):")
    for line in [line for line in new.split("\n") if re.search("Error|exited", line)][-3:]:
        err(line)
    return False


def unit_runs_bot():
    """True when systemd reports the unit's main process as the PID in bot.pid. Exits 1 when the query
    fails: the answer decides whether a running bot is stopped."""
    code, main = call("systemctl", "--user", "show", "-p", "MainPID", "--value", UNIT, quiet=True, capture=True)
    main = main.rstrip("\n")
    if code or not re.fullmatch("[0-9]+", main):
        err(f"could not query the main process of {UNIT}, so the running bot was left as it is")
        sys.exit(1)
    return int(main) > 0 and main == read(PIDFILE)


def write_unit(path):
    os.makedirs(os.path.dirname(UNIT_FILE), exist_ok=True)
    with open(UNIT_FILE, "w") as f:
        f.write(f"""# Written by code-factory scripts/question-bot.py install-service; rerun it after moving the plugin.
[Unit]
Description=code-factory Discord question bot
Wants=network-online.target
After=network-online.target

[Service]
Type=simple
# The installing shell's PATH, so the drive loops the bot starts find claude, gh, and the toolchain.
Environment="PATH={path}"
ExecStart={sys.executable} {ROOT}/scripts/question-bot.py run
Restart=always
RestartSec=10
# Stop or restart only the bot: the drive loops it starts run for minutes and finish on their own.
KillMode=process

[Install]
WantedBy=default.target
""")


def names_this_plugins_sh(token):
    """True when `token` is an absolute question-bot.sh path in the directory this plugin's scripts/ resolves
    to, however either path is spelled."""
    return (os.path.isabs(token) and os.path.basename(token) == "question-bot.sh"
            and os.path.realpath(os.path.dirname(token)) == os.path.realpath(os.path.dirname(STALE_SCRIPT)))


def stale_unit():
    """The installed unit's bytes when its ExecStart runs this plugin's question-bot.sh and that file is gone;
    else None."""
    try:
        with open(UNIT_FILE, "rb") as f:
            raw = f.read()
    except OSError:
        return None
    starts = [line[len("ExecStart="):] for line in raw.decode(errors="replace").splitlines()
              if line.startswith("ExecStart=")]
    if starts and any(names_this_plugins_sh(t) for t in starts[-1].split()) and not os.path.exists(STALE_SCRIPT):
        return raw
    return None


def rewrite_stale_unit():
    old = stale_unit()
    if old is None:
        return
    if not reachable():
        print(f"normal-shell: the bot runs as the systemd service {UNIT}, whose unit still names the removed "
              "question-bot.sh; run from a shell outside Claude Code to rewrite it and start the bot:")
        print("  python3 " + shlex.quote(os.path.join(ROOT, "scripts", "question-bot.py")) + " install-service")
        sys.exit(4)
    # Keep the PATH the owner's installing shell recorded: this start may run in a session or a drive loop.
    paths = re.findall(r'^Environment="PATH=(.*)"$', old.decode(errors="replace"), re.M)
    write_unit(paths[-1] if paths else os.environ.get("PATH", ""))
    if call("systemctl", "--user", "daemon-reload")[0]:
        # systemd keeps the old ExecStart; a rewritten file left in place would read as current to later starts.
        with open(UNIT_FILE, "wb") as f:
            f.write(old)
        err(f"systemctl --user daemon-reload failed after rewriting {UNIT_FILE}; the unit was put back as it was")
        sys.exit(1)


def launch(boards):
    """Starts the wrapper in a session of its own; its pid, or None when it did not report holding the lock."""
    fd, took = tempfile.mkstemp(prefix="bot.took.", dir=STATE)
    os.close(fd)
    lock = os.open(BOTLOCK, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o666)
    with open(LOG, "ab") as log:
        wrapper = subprocess.Popen(
            [sys.executable, "-I", "-c", WRAPPER, str(lock), took, os.path.join(VENV, "bin", "python"), ROOT,
             *boards], stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, pass_fds=(lock,),
            start_new_session=True)
    os.close(lock)
    for _ in range(100):
        if size(took) > 0:
            break
        time.sleep(0.1)
    held = read(took) == "held"
    remove(took)
    return wrapper.pid if held else None


def start(only_board=""):
    boards, sig = boards_list(only_board)
    if only_board and not in_unit() and os.path.isfile(UNIT_FILE):
        err(f"start --only cannot serve one board while the service {UNIT} is installed (it serves every "
            "registered board); run question-bot.py uninstall-service first")
        sys.exit(1)
    rewrite_stale_unit()
    if running() and read(SIGFILE) == sig:
        if only_board:
            with open(ONLYFILE, "w") as f:
                f.write(only_board + "\n")
        else:
            remove(ONLYFILE)
        print(f"running (pid {bot_pid() or '?'}), {len(boards)} board(s)")
        return
    offset = size(LOG) + 1
    unit = not in_unit() and os.path.isfile(UNIT_FILE)
    if unit:
        # is-enabled fails the same way for a disabled unit and an unreachable manager, so probe first.
        if not reachable():
            print(f"normal-shell: the bot runs as the systemd service {UNIT}, which this session cannot reach; "
                  "run from a shell outside Claude Code:")
            print(f"  systemctl --user restart {UNIT}")
            sys.exit(4)
        if enabled():
            must("systemctl", "--user", "restart", UNIT)
            remove(ONLYFILE)
            if not await_login(offset):
                sys.exit(1)
            print(f"started by systemd ({UNIT}), {len(boards)} board(s); log: {LOG}")
            return
    if unit and running() and unit_runs_bot():
        print(f"needs-you: a bot is running that does not match this start, and the service {UNIT} is installed "
              "but not enabled; enable it once from a shell outside Claude Code so the factory can restart the bot "
              "itself:")
        print(f"  systemctl --user enable --now {UNIT}")
        sys.exit(5)
    if in_unit() and os.path.isfile(UNIT_FILE) and running():
        err(f"a bot is running that does not match this start, and this start runs inside the service {UNIT}; "
            f"to replace the bot run: systemctl --user restart {UNIT}")
        sys.exit(1)
    if not stop():
        sys.exit(1)
    ensure_venv()
    wrapper = launch(boards)
    if wrapper is None:
        err(f"another bot took the bot lock before this start's wrapper could (log {LOG}); its records were left "
            "as they are")
        sys.exit(1)
    with open(PIDFILE, "w") as f:
        f.write(f"{wrapper}\n")
    with open(SIGFILE, "w") as f:
        f.write(sig + "\n")
    if only_board:
        with open(ONLYFILE, "w") as f:
            f.write(only_board + "\n")
    # Report success only once the bot logs in; a bot that cannot reach Discord fails here.
    if await_login(offset):
        print(f"started (pid {bot_pid() or '?'}), {len(boards)} board(s); log: {LOG}")
        if any(os.environ.get(v) for v in ("HTTPS_PROXY", "https_proxy", "ALL_PROXY", "all_proxy")):
            print("note: it reaches Discord through this session's proxy and loses Discord when the session ends; "
                  "for a long-lived bot, start it from a normal shell or install the service "
                  "(question-bot.py install-service)")
        return
    stop()
    err("in a sandboxed session the bot reaches Discord only through the HTTPS_PROXY the sandbox sets, and the "
        "sandbox must allow discord.com, gateway.discord.gg, *.discord.gg, cdn.discordapp.com; otherwise run "
        "question-bot.py start from a normal shell")
    sys.exit(1)


def run_foreground():
    """The bot in the foreground, holding the bot lock, for systemd to supervise and restart."""
    boards, sig = boards_list("")
    ensure_venv()
    lock = os.open(BOTLOCK, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o666)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        err(f"another bot is running (log {LOG}); stop it first")
        sys.exit(1)
    with open(PIDFILE, "w") as f:
        f.write(f"{os.getpid()}\n")
    with open(SIGFILE, "w") as f:
        f.write(sig + "\n")
    remove(ONLYFILE)
    sys.stdout.flush()
    sys.stderr.flush()
    log = os.open(LOG, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o666)
    null = os.open(os.devnull, os.O_RDONLY)
    os.dup2(log, 1)
    os.dup2(log, 2)
    os.dup2(null, 0)
    os.write(1, f"{time.strftime('%Y-%m-%d %H:%M:%S')} bot started by systemd\n".encode())
    # execv closes descriptors Python opened non-inheritable, which would free the lock while the bot runs.
    os.set_inheritable(lock, True)
    python = os.path.join(VENV, "bin", "python")
    os.execv(python, [python, os.path.join(ROOT, "bot", "run.py"), *boards])


def install_service():
    if not reachable():
        err("no systemd user manager here (systemctl --user fails); on WSL enable systemd in /etc/wsl.conf, or "
            "keep using question-bot.py start")
        sys.exit(1)
    boards, _ = boards_list("")
    if not shutil.which("claude"):
        err("warning: claude is not on PATH; the drive loops the bot starts need it, so rerun from a shell where "
            "it is")
    ensure_venv()
    if not stop():
        sys.exit(1)
    write_unit(os.environ.get("PATH", ""))
    must("systemctl", "--user", "daemon-reload")
    must("systemctl", "--user", "enable", "-q", UNIT)
    offset = size(LOG) + 1
    must("systemctl", "--user", "restart", UNIT)
    if not await_login(offset):
        sys.exit(1)
    print(f"installed {UNIT_FILE}; the bot runs now and at every login, serving {len(boards)} board(s)")
    user = os.environ.get("USER", "")
    _, linger = call("loginctl", "show-user", user, "-p", "Linger", "--value", quiet=True, capture=True)
    if linger.rstrip("\n") != "yes":
        print(f"to keep it running while you are logged out (and start it at boot): loginctl enable-linger {user}")


def uninstall_service():
    if not os.path.isfile(UNIT_FILE):
        print(f"no {UNIT} at {UNIT_FILE}; nothing to remove")
        return
    has_systemctl = shutil.which("systemctl") is not None
    if has_systemctl:
        call("systemctl", "--user", "disable", "-q", "--now", UNIT, quiet=True)
    remove(UNIT_FILE)
    if has_systemctl:
        call("systemctl", "--user", "daemon-reload", quiet=True)
    print(f"removed {UNIT}; question-bot.py start runs the bot in the background again")


def board_path(arg):
    """`realpath` of `arg`, exiting 1 as GNU realpath does when a directory on the way is missing."""
    resolved = os.path.realpath(arg)
    parent = os.path.dirname(resolved)
    if not os.path.isdir(parent):
        reason = "Not a directory" if os.path.exists(parent) else "No such file or directory"
        err(f"realpath: {arg}: {reason}")
        sys.exit(1)
    return resolved


def main(argv):
    os.makedirs(STATE, exist_ok=True)
    open(BOARDS, "a").close()
    command = argv[0] if argv else ""
    if command == "start":
        start_command(argv[1:])
    elif command == "stop":
        if service():
            must("systemctl", "--user", "stop", UNIT)
            print(f"stopped ({UNIT} stays enabled; it starts again at login)")
        elif stop():
            print("stopped")
        else:
            sys.exit(1)
    elif command == "run":
        run_foreground()
    elif command == "install-service":
        install_service()
    elif command == "uninstall-service":
        uninstall_service()
    elif command == "status":
        status()
    elif command == "forget":
        forget(argv[1] if len(argv) > 1 else "")
    else:
        sys.stderr.write(__doc__)
        sys.exit(1)


def start_command(args):
    respect_manual = only = False
    while args and args[0] in ("--respect-manual", "--only"):
        if args[0] == "--only":
            only = True
        else:
            respect_manual = True
        args = args[1:]
    arg = args[0] if args else ""
    if (respect_manual or only) and not arg:
        err("usage: question-bot.py start [--respect-manual] [--only] <QUESTIONS.md>")
        sys.exit(1)
    only_board = ""
    if arg:
        b = board_path(arg)
        if not os.path.isfile(b):
            err(f"no such board: {b}")
            sys.exit(1)
        project = os.path.join(os.path.dirname(b), "PROJECT.md")
        if respect_manual and manual_project(project):
            print(f"skipped: {project} sets questionBot: manual, so the owner runs the bot")
            sys.exit(0)
        if only:
            only_board = b
        else:
            try:
                with open(BOARDS) as f:
                    known = b in f.read().split("\n")
            except OSError:
                known = False
            if not known:
                with open(BOARDS, "a") as f:
                    f.write(b + "\n")
        if respect_manual and not only:
            serving = only_run()
            if serving is not None:
                if serving == b:
                    print(f"running (pid {bot_pid() or '?'}), 1 board(s)")
                else:
                    print(f"skipped: the bot serves only {serving} (start --only); a plain question-bot.py start "
                          f"or stop ends the --only run, and {b} is served from the next start without --only")
                sys.exit(0)
    start(only_board)


def status():
    if os.path.isfile(UNIT_FILE):
        code, active = call("systemctl", "--user", "is-active", UNIT, quiet=True, capture=True)
        if code:
            active += "unknown\n"
        active = active.rstrip("\n")
        print(f"service: {UNIT} ({active})")
    if not running():
        print("not running")
    else:
        pid = bot_pid()
        print(f"running (pid {pid})" if pid else f"running (started from another session; log {LOG})")
    sys.stdout.flush()
    with open(BOARDS, "rb") as f:
        sys.stdout.buffer.write(f.read())


def forget(arg):
    if not arg:
        err(f"{sys.argv[0]}: 2: board path")
        sys.exit(1)
    b = board_path(arg)
    with open(BOARDS) as f:
        lines = f.read().split("\n")
    if lines[-1] == "":
        lines.pop()
    with open(BOARDS + ".tmp", "w") as f:
        f.write("".join(line + "\n" for line in lines if line != b))
    os.replace(BOARDS + ".tmp", BOARDS)
    if size(BOARDS) > 0:
        start()
    elif service():
        must("systemctl", "--user", "stop", UNIT)
        print(f"stopped {UNIT} (no boards left)")
    elif stop():
        print("stopped (no boards left)")
    else:
        sys.exit(1)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    sys.stderr.reconfigure(line_buffering=True)
    main(sys.argv[1:])

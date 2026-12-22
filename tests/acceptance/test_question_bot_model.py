"""State-machine model of scripts/question-bot (tests/acceptance/models/question-bot.json).

Each test runs in one fake plugin root outside every scratch (no git checkout, so the bot/ tree id is
empty) holding the `.sh` the model's `sh` impl runs and, once it exists, the live `.py`, so both impls
compute the same plugin path and signature. Builders start bots with that `.sh`, so a world does not
depend on the impl under test. The fake venv python logs in and sleeps; `FAKE_BOT` makes it exit 1
without logging in, or log in and exit 0. The systemctl stub reads its answers from env, which each input
takes from `<scratch>/systemd.json`, the world's record of what systemd would say.
"""
import hashlib
import json
import os
import shlex
import shutil
import signal
import subprocess
import tempfile
import unittest

from botfakes import STUB, UNIT, fake_venv, lock_frees, lock_held, write_executable
from fixture import PLUGIN_ROOT, TIMEOUT
from modelcheck import ModelCase

FAKE_BOT = """#!/bin/bash
case ${FAKE_BOT:-} in
  fail) exit 1 ;;
  once) echo "logged in as test"; exit 0 ;;
esac
echo "logged in as test"
exec sleep 300
"""
REACHABLE = {"show_env": 0, "enabled": 0, "mainpid": "0", "show_fail": False}


class QuestionBotModel(ModelCase):
    MODEL = "question-bot"
    with_state = False

    def _run_transition(self, t, impl, path):
        self.plugin = os.path.realpath(tempfile.mkdtemp(prefix="cf-qbot-plugin-"))
        self.addCleanup(shutil.rmtree, self.plugin, ignore_errors=True)
        os.makedirs(os.path.join(self.plugin, "scripts"))
        os.makedirs(os.path.join(self.plugin, "bot"))
        shutil.copy(self._sh_path(), os.path.join(self.plugin, "scripts", "question-bot.sh"))
        if impl == "py":
            shutil.copy(path, os.path.join(self.plugin, "scripts", "question-bot.py"))
        shutil.copy(os.path.join(PLUGIN_ROOT, "bot", "requirements.txt"), os.path.join(self.plugin, "bot"))
        with open(os.path.join(self.plugin, "bot", "run.py"), "w") as f:
            f.write("# v1\n")
        super()._run_transition(t, impl, os.path.join(self.plugin, "scripts", os.path.basename(path)))

    # Plumbing.

    def p(self, *parts):
        return os.path.join(self.s.root, *parts)

    def state(self, name):
        return os.path.join(self.s.env["XDG_STATE_HOME"], "code-factory", name)

    @property
    def unit_file(self):
        return self.p("config", "systemd", "user", UNIT)

    def board(self, project):
        return self.p(project, "QUESTIONS.md")

    def env(self, **extra):
        with open(self.p("systemd.json")) as f:
            systemd = json.load(f)
        mainpid = systemd["mainpid"]
        if mainpid == "bot":
            mainpid = self.read("bot.pid").strip()
        env = {
            "XDG_DATA_HOME": self.p("data"), "XDG_CONFIG_HOME": self.p("config"),
            "CODE_FACTORY_DISCORD_ENV": self.p("discord.env"), "CODE_FACTORY_BOT_LOGIN_WAIT": "10",
            "INVOCATION_ID": "", "HTTPS_PROXY": "", "https_proxy": "", "ALL_PROXY": "", "all_proxy": "",
            "STUB_CALLS": self.p("systemctl-calls"), "STUB_SHOW_ENV": str(systemd["show_env"]),
            "STUB_ENABLED": str(systemd["enabled"]), "STUB_MAINPID": mainpid,
            "STUB_SHOW_FAIL": "1" if systemd["show_fail"] else "",
        }
        env.update(extra)
        return env

    def read(self, name):
        try:
            with open(self.state(name)) as f:
                return f.read()
        except FileNotFoundError:
            return ""

    def sh(self, *args, env=None):
        done = subprocess.run(["bash", os.path.join(self.plugin, "scripts", "question-bot.sh"), *args],
                              env=dict(self.s.env, **(env or self.env())), capture_output=True, text=True,
                              timeout=TIMEOUT)
        if done.returncode != 0:
            raise RuntimeError(f"building the world: question-bot.sh {args!r} exited {done.returncode}: "
                               f"{done.stdout}{done.stderr}")
        self.record_wrapper()

    def record_wrapper(self, s=None, wrappers=None):
        s = s or self.s
        try:
            with open(os.path.join(s.env["XDG_STATE_HOME"], "code-factory", "bot.pid")) as f:
                pid = f.read().strip()
        except FileNotFoundError:
            return
        if pid.isdigit():
            (self.wrappers if wrappers is None else wrappers).add(int(pid))

    def kill_bots(self, s, wrappers):
        """Kills every recorded wrapper's whole group, then fails when the bot lock is still held."""
        self.record_wrapper(s, wrappers)
        for pid in wrappers:
            try:
                os.killpg(pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        if not lock_frees(os.path.join(s.env["XDG_STATE_HOME"], "code-factory", "bot.lock")):
            self.fail("a bot still holds bot.lock after teardown")

    def world(self, settings=True, registry=True, systemd=REACHABLE):
        self.wrappers = set()
        self.addCleanup(self.kill_bots, self.s, self.wrappers)
        fake_venv(self.p("data"), FAKE_BOT)
        write_executable(self.p("bin", "systemctl"), STUB)
        write_executable(self.p("bin", "loginctl"), "#!/bin/bash\necho yes\n")
        write_executable(self.p("bin", "claude"), "#!/bin/bash\nexit 0\n")
        for project, front in (("proj", None), ("other", None), ("auto", "auto"), ("manual", "manual"),
                               ("holder", None)):
            os.makedirs(self.p(project))
            open(self.board(project), "w").close()
            if front:
                with open(self.p(project, "PROJECT.md"), "w") as f:
                    f.write(f"---\nslug: {project}\nquestionBot: {front}\n---\n")
        if settings:
            with open(self.p("discord.env"), "w") as f:
                f.write("X=1\n")
        os.makedirs(os.path.dirname(self.state("bot-boards")), exist_ok=True)
        with open(self.state("bot-boards"), "w") as f:
            f.write(self.board("proj") + "\n" if registry else "")
        self.systemd(systemd)

    def systemd(self, answers):
        with open(self.p("systemd.json"), "w") as f:
            json.dump(answers, f)

    def install_unit(self, **answers):
        os.makedirs(os.path.dirname(self.unit_file), exist_ok=True)
        open(self.unit_file, "w").close()
        self.systemd(dict(REACHABLE, **answers))

    # States.

    def state_idle(self):
        self.world()

    def state_running(self):
        self.world()
        self.sh("start", self.board("proj"))

    def state_running_only(self):
        self.world()
        self.sh("start", "--only", self.board("other"))

    def state_no_settings(self):
        self.world(settings=False)

    def state_no_boards(self):
        self.world(registry=False)

    def state_unit_unreachable(self):
        self.world()
        self.install_unit(show_env=1, enabled=1)

    def state_unit_enabled(self):
        self.world()
        self.install_unit()

    def state_unit_disabled(self):
        self.state_running()
        self.install_unit(enabled=1)

    def state_unit_bot(self):
        self.state_running()
        self.install_unit(enabled=1, mainpid="bot")

    def state_unit_query_fails(self):
        self.state_running()
        self.install_unit(enabled=1, show_fail=True)

    # Predicates.

    def world_now(self):
        with open(self.p("systemd.json")) as f:
            systemd = json.load(f)
        return {
            "unit": os.path.exists(self.unit_file),
            "settings": os.path.exists(self.p("discord.env")),
            "registry": bool(self.read("bot-boards").strip()),
            "held": lock_held(self.state("bot.lock")),
            "only": os.path.exists(self.state("bot.only")),
            "reachable": systemd["show_env"] == 0,
            "enabled": systemd["enabled"] == 0,
            "mainpid": systemd["mainpid"],
            "show_fail": systemd["show_fail"],
        }

    def no_unit(self, **want):
        w = self.world_now()
        return not w["unit"] and all(w[k] == v for k, v in want.items())

    def unit(self, **want):
        w = self.world_now()
        return w["unit"] and all(w[k] == v for k, v in want.items())

    def is_idle(self):
        return self.no_unit(settings=True, registry=True, held=False)

    def records_name_the_holder(self):
        """True when bot.pid names a live wrapper and bot.signature is the signature of the boards that
        wrapper serves, so a start that lost the lock left the winner's records."""
        try:
            with open(f"/proc/{self.read('bot.pid').strip()}/cmdline", "rb") as f:
                args = f.read().decode().split("\0")[:-1]
        except OSError:
            return False
        if self.plugin not in args:
            return False
        boards = args[args.index(self.plugin) + 1:]
        text = "".join(line + "\n" for line in [self.plugin, "", *boards])
        return self.read("bot.signature").strip() == hashlib.sha1(text.encode()).hexdigest()[:16]

    def is_running(self):
        return self.no_unit(settings=True, held=True, only=False) and self.records_name_the_holder()

    def is_running_only(self):
        return self.no_unit(settings=True, held=True, only=True)

    def is_no_settings(self):
        return self.no_unit(settings=False, held=False)

    def is_no_boards(self):
        return self.no_unit(settings=True, registry=False, held=False)

    def is_unit_unreachable(self):
        return self.unit(reachable=False, held=False)

    def is_unit_enabled(self):
        return self.unit(reachable=True, enabled=True, mainpid="0", show_fail=False, held=False)

    def is_unit_disabled(self):
        return self.unit(reachable=True, enabled=False, mainpid="0", show_fail=False)

    def is_unit_bot(self):
        return self.unit(reachable=True, enabled=False, mainpid="bot", show_fail=False)

    def is_unit_query_fails(self):
        return self.unit(reachable=True, enabled=False, show_fail=True)

    # Inputs.

    def input_start(self):
        return ["start", self.board("proj")], {"env": self.env()}

    def input_start_bare(self):
        return ["start"], {"env": self.env()}

    def input_start_other(self):
        return ["start", self.board("other")], {"env": self.env()}

    def input_start_only(self):
        return ["start", "--only", self.board("other")], {"env": self.env()}

    def input_respect(self):
        return ["start", "--respect-manual", self.board("auto")], {"env": self.env()}

    def input_manual(self):
        return ["start", "--respect-manual", self.board("manual")], {"env": self.env()}

    def input_missing_board(self):
        return ["start", self.p("proj", "missing.md")], {"env": self.env()}

    def input_bad_start(self):
        return ["start", "--respect-manual"], {"env": self.env()}

    def input_no_args(self):
        return [], {"env": self.env()}

    def input_never_login(self):
        return ["start", self.board("proj")], {"env": self.env(FAKE_BOT="fail")}

    def input_lost_lock(self):
        """A second venv without a requirements stamp, so start's ensure_venv runs `uv pip install`; the
        `uv` stub starts a bot for the holder board with the first venv, which takes bot.lock first."""
        data2 = self.p("data2")
        fake_venv(data2, FAKE_BOT)
        os.remove(os.path.join(data2, "code-factory", "bot-venv", ".requirements"))
        holder_env = dict(self.s.env, **self.env())
        shim = self.p("shim")
        write_executable(os.path.join(shim, "uv"),
                         '#!/bin/bash\n[[ $1 == pip ]] || exit 0\n'
                         + shlex.join(["env", "XDG_DATA_HOME=" + self.p("data"), "PATH=" + holder_env["PATH"],
                                       "bash", os.path.join(self.plugin, "scripts", "question-bot.sh"), "start",
                                       self.board("holder")]) + " >/dev/null 2>&1\n")
        return ["start", self.board("proj")], {"env": self.env(
            XDG_DATA_HOME=data2, PATH=shim + os.pathsep + holder_env["PATH"])}

    def input_in_unit(self):
        return ["start", self.board("other")], {"env": self.env(INVOCATION_ID="unit-start")}

    def input_stop(self):
        return ["stop"], {"env": self.env()}

    def input_status(self):
        return ["status"], {"env": self.env()}

    def input_forget(self):
        return ["forget", self.board("proj")], {"env": self.env()}

    def input_forget_left(self):
        return ["forget", self.board("other")], {"env": self.env()}

    def input_install(self):
        return ["install-service"], {"env": self.env()}

    def input_uninstall(self):
        return ["uninstall-service"], {"env": self.env()}

    def input_run(self):
        return ["run"], {"env": self.env(FAKE_BOT="once")}


if __name__ == "__main__":
    unittest.main()

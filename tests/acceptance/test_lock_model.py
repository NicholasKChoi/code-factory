"""State-machine model of scripts/lock (tests/acceptance/models/lock.json).

A state is what the scratch state dir holds for the project: its manager lock, its design-lane lock, and
its yield request. The world is classified once, in that order of precedence: a live yield request, then
a live lane lock, then the manager lock alone; a file the model has no state for classifies as none.
Locks are written as JSON directly, so a builder never runs either impl.
"""
import glob
import hashlib
import json
import os
import time
import unittest

from fixture import PLUGIN_ROOT
from modelcheck import ModelCase

SCRIPTS = os.path.join(PLUGIN_ROOT, "scripts")
ALICE = {"CLAUDE_CODE_SESSION_ID": "alice"}
UPDATED = "2026-01-01T00:00:00+0000"
ONE_LINE_EXCEPTHOOK = ("import sys\n"
                       "sys.excepthook = lambda kind, value, tb: print('uncaught %s' % kind.__name__, "
                       "file=sys.stderr)\n")


class LockModel(ModelCase):
    MODEL = "lock"
    with_state = False

    @property
    def state(self):
        return os.path.join(self.s.root, "state", "code-factory")

    def key(self):
        return hashlib.sha1(os.path.realpath(self.s.project).encode()).hexdigest()[:16]

    def manager_file(self):
        return os.path.join(self.state, "manager-%s.json" % self.key())

    def lane_file(self):
        return os.path.join(self.state, "manager-%s-design.json" % self.key())

    def yield_file(self):
        return os.path.join(self.state, "drive-%s.yield" % self.key())

    def build(self, manager=None, lane=None, request=False):
        os.makedirs(self.s.project)
        os.makedirs(self.state, exist_ok=True)
        os.makedirs(os.path.join(self.s.root, "outside"))
        os.makedirs(os.path.join(self.s.root, "broken", "code-factory", "manager.mutex"))
        if manager:
            self.write_lock(self.manager_file(), *manager)
        if lane:
            self.write_lock(self.lane_file(), *lane, lane="design")
        if request:
            open(self.yield_file(), "w").close()

    def write_lock(self, path, owner, kind, mode, age=0, **extra):
        epoch = int(time.time()) - age
        project = os.path.realpath(self.s.project)
        lock = dict(project=project, slug=os.path.basename(project), repo=self.s.code, owner=owner, kind=kind,
                    session=owner, mode=mode, phase="starting", started=UPDATED, updated=UPDATED, **extra,
                    renewedEpoch=epoch, updatedEpoch=epoch)
        with open(path, "w") as f:
            json.dump(lock, f)

    @staticmethod
    def read(path):
        try:
            with open(path) as f:
                return json.load(f)
        except FileNotFoundError:
            return None

    def classify(self):
        known = {self.manager_file(), self.lane_file(), self.yield_file(), os.path.join(self.state, "manager.mutex")}
        if any(path not in known for path in glob.glob(os.path.join(self.state, "*"))):
            return None
        if os.path.exists(self.yield_file()) and time.time() - os.lstat(self.yield_file()).st_mtime < 60:
            return "yield-live"
        lane = self.read(self.lane_file())
        if lane is not None:
            return "lane" if time.time() - lane["renewedEpoch"] < 60 and lane.get("lane") == "design" else None
        lock = self.read(self.manager_file())
        if lock is None:
            return "free"
        if "lane" in lock:
            return None
        if time.time() - lock["renewedEpoch"] >= 60:
            return "lapsed"
        return {("alice", "interactive"): "held-self", ("bob", "interactive"): "held-other",
                ("loop-1", "drive"): "held-drive"}.get((lock["owner"], lock["kind"]))

    def state_free(self):
        self.build()

    def state_held_self(self):
        self.build(manager=("alice", "interactive", "build"))

    def state_held_other(self):
        self.build(manager=("bob", "interactive", "build"))

    def state_held_drive(self):
        self.build(manager=("loop-1", "drive", "drive"))

    def state_lapsed(self):
        self.build(manager=("bob", "interactive", "build", 3600))

    def state_lane(self):
        self.build(manager=("alice", "interactive", "build"), lane=("bob", "interactive", "design-ahead M2"))

    def state_yield_live(self):
        self.build(manager=("loop-1", "drive", "drive"), request=True)

    def is_free(self):
        return self.classify() == "free"

    def is_held_self(self):
        return self.classify() == "held-self"

    def is_held_other(self):
        return self.classify() == "held-other"

    def is_held_drive(self):
        return self.classify() == "held-drive"

    def is_lapsed(self):
        return self.classify() == "lapsed"

    def is_lane(self):
        return self.classify() == "lane"

    def is_yield_live(self):
        return self.classify() == "yield-live"

    def as_alice(self, argv, **env):
        return argv, {"env": {**ALICE, **env}}

    def input_acquire(self):
        return self.as_alice(["acquire", self.s.project, "run"])

    def input_acquire_force(self):
        return self.as_alice(["acquire", self.s.project, "run", "--force"])

    def input_wait(self):
        return self.as_alice(["acquire", self.s.project, "run", "--wait", "0"], CODE_FACTORY_LOCK_POLL="1")

    def input_wait_pass(self):
        return self.as_alice(["acquire", self.s.project, "run", "--wait", "0"], CODE_FACTORY_DRIVE_PASS="1")

    def input_lane_acquire(self):
        return self.as_alice(["acquire", "--lane", "design", self.s.project, "design-ahead M2"])

    def input_phase(self):
        return self.as_alice(["phase", self.s.project, "reviewing", "tickets"])

    def input_release(self):
        return self.as_alice(["release", self.s.project])

    def input_release_pass(self):
        return self.as_alice(["release", self.s.project], CODE_FACTORY_DRIVE_PASS="1")

    def input_status_all(self):
        return self.as_alice(["status"])

    def input_status_project(self):
        return self.as_alice(["status", self.s.project])

    def input_status_lane(self):
        return self.as_alice(["status", "--lane", "design", self.s.project])

    def input_status_long_lease(self):
        return self.as_alice(["status", self.s.project], CODE_FACTORY_LOCK_LEASE="7200")

    def input_renew(self):
        return self.as_alice(["renew", "bob"])

    def input_end(self):
        return self.as_alice(["end", "bob"])

    def input_yield_requested(self):
        return self.as_alice(["yield-requested", self.s.project])

    def input_no_owner(self):
        return ["acquire", self.s.project, "run"], {"env": {"CLAUDE_CODE_SESSION_ID": "", "CODE_FACTORY_LOCK_OWNER": ""}}

    def input_no_mode(self):
        return self.as_alice(["acquire", self.s.project])

    def input_no_repo(self):
        return self.as_alice(["acquire", os.path.join(self.s.root, "outside"), "run"],
                             GIT_CEILING_DIRECTORIES=self.s.root)

    def input_mutex_broken(self):
        return self.as_alice(["acquire", self.s.project, "run"], XDG_STATE_HOME=os.path.join(self.s.root, "broken"))

    def input_wait_usage(self):
        return self.as_alice(["acquire", self.s.project, "--wait"])

    def input_wait_bad_poll(self):
        return self.as_alice(["acquire", self.s.project, "run", "--wait", "0"], CODE_FACTORY_LOCK_POLL="0")

    def input_lane_drive(self):
        return ["acquire", "--lane", "design", self.s.project, "design-ahead M2"], {
            "env": {"CODE_FACTORY_LOCK_OWNER": "loop-1"}}

    def input_lane_bad(self):
        return self.as_alice(["acquire", "--lane", "other", self.s.project, "x"])

    def input_bad_lease(self):
        hook = os.path.join(self.s.root, "excepthook")
        os.makedirs(hook, exist_ok=True)
        with open(os.path.join(hook, "sitecustomize.py"), "w") as f:
            f.write(ONE_LINE_EXCEPTHOOK)
        return self.as_alice(["status", self.s.project], CODE_FACTORY_LOCK_LEASE="soon", PYTHONPATH=hook)

    def input_yield_usage(self):
        return self.as_alice(["yield-requested"])

    def input_yield_bad_lease(self):
        return self.as_alice(["yield-requested", self.s.project], CODE_FACTORY_LOCK_LEASE="0")

    def input_unknown(self):
        return self.as_alice(["bogus"])


class ModelOriginTest(unittest.TestCase):
    def test_the_live_sh_is_gone_and_the_py_exists(self):
        self.assertFalse(os.path.exists(os.path.join(SCRIPTS, "lock.sh")))
        self.assertTrue(os.path.isfile(os.path.join(SCRIPTS, "lock.py")))


if __name__ == "__main__":
    unittest.main()

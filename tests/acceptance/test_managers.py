"""scripts/managers.py: `lock.py status` lines become Manager values."""
import datetime
import json
import os
import subprocess
import sys
import textwrap
import unittest

from fixture import PLUGIN_ROOT, ScratchCase

DRIVE = {"CODE_FACTORY_LOCK_OWNER": "loop-1"}
ALICE = {"CLAUDE_CODE_SESSION_ID": "alice"}

PROBE = textwrap.dedent("""
    import json, sys
    sys.path.insert(0, sys.argv[1])
    import managers
    try:
        out = [dict(slug=m.slug, repo=m.repo, kind=m.kind, lane=m.lane, mode=m.mode, phase=m.phase,
                    started=m.started.isoformat(), updated=m.updated.isoformat(),
                    age=m.age_seconds())
               for m in managers.live_managers()]
    except managers.ManagersError as e:
        print("ERROR " + str(e))
    else:
        print(json.dumps(out))
""")


class ManagersCase(ScratchCase):
    def lock(self, owner, *args):
        done = self.s.run("scripts/lock.py", *args, env=owner)
        self.assertEqual(done.returncode, 0, done.stderr)

    def probe(self, scripts=os.path.join(PLUGIN_ROOT, "scripts")):
        done = subprocess.run([sys.executable, "-c", PROBE, scripts], env=self.s.env,
                              capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr)
        out = done.stdout.strip()
        return out if out.startswith("ERROR ") else json.loads(out)

    def lock_file(self):
        state = os.path.join(self.s.env["XDG_STATE_HOME"], "code-factory")
        [name] = [n for n in os.listdir(state) if n.startswith("manager-") and n.endswith(".json")]
        return os.path.join(state, name)

    def test_no_live_lock_is_an_empty_list(self):
        self.assertEqual(self.probe(), [])

    def test_a_drive_lock_maps_to_a_manager(self):
        self.lock(DRIVE, "acquire", self.s.project, "drive")
        self.lock(DRIVE, "phase", self.s.project, "drive-loop pass 1 of 20: implementer")
        [m] = self.probe()
        self.assertEqual((m["slug"], m["repo"], m["kind"], m["lane"], m["mode"], m["phase"]),
                         ("test", self.s.code, "drive", None, "drive", "drive-loop pass 1 of 20: implementer"))
        datetime.datetime.fromisoformat(m["started"])
        self.assertLess(m["age"], 60)

    def test_a_design_lane_lock_carries_its_lane(self):
        self.lock(ALICE, "acquire", self.s.project, "build")
        self.lock(ALICE, "acquire", "--lane", "design", self.s.project, "design-ahead")
        found = sorted((m["kind"], m["lane"] or "") for m in self.probe())
        self.assertEqual(found, [("interactive", ""), ("interactive", "design")])

    def test_age_counts_from_the_last_update(self):
        self.lock(DRIVE, "acquire", self.s.project, "drive")
        with open(self.lock_file()) as f:
            data = json.load(f)
        data["updated"] = (datetime.datetime.now(datetime.timezone.utc)
                           - datetime.timedelta(seconds=300)).strftime("%Y-%m-%dT%H:%M:%S%z")
        with open(self.lock_file(), "w") as f:
            json.dump(data, f)
        [m] = self.probe()
        self.assertGreaterEqual(m["age"], 300)
        self.assertLess(m["age"], 360)

    def test_a_lock_missing_a_field_is_an_error(self):
        self.lock(DRIVE, "acquire", self.s.project, "drive")
        with open(self.lock_file()) as f:
            data = json.load(f)
        del data["phase"]
        with open(self.lock_file(), "w") as f:
            json.dump(data, f)
        self.assertTrue(self.probe().startswith("ERROR unreadable lock.py status line"))

    def test_a_failing_lock_py_is_an_error(self):
        scripts = os.path.join(self.s.root, "scripts")
        os.mkdir(scripts)
        for name in ("managers.py", "plugin.py"):
            with open(os.path.join(PLUGIN_ROOT, "scripts", name)) as src, \
                    open(os.path.join(scripts, name), "w") as dst:
                dst.write(src.read())
        with open(os.path.join(scripts, "lock.py"), "w") as f:
            f.write("import sys\nsys.stderr.write('boom\\n')\nsys.exit(5)\n")
        self.assertEqual(self.probe(scripts), "ERROR lock.py status exited 5: boom")


if __name__ == "__main__":
    unittest.main()

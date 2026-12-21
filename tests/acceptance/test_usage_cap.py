import json
import os
import subprocess
import time
import unittest

from fixture import PLUGIN_ROOT, ScratchCase

SCRIPT = os.path.join(PLUGIN_ROOT, "scripts", "usage-cap.py")
LATER = int(time.time()) + 3600
LATEST = int(time.time()) + 7200
PAST = int(time.time()) - 60


def event(windows=None, **info):
    """A rate_limit_event line; windows maps a window name to (utilization, resetsAt)."""
    if windows is not None:
        info["unifiedWindows"] = {name: {"utilization": u, "resetsAt": r} for name, (u, r) in windows.items()}
    return json.dumps({"type": "rate_limit_event", "rate_limit_info": info})


class UsageCapCase(ScratchCase):
    with_state = False

    def stream(self, *lines):
        path = os.path.join(self.s.root, "drive.out")
        with open(path, "w") as f:
            f.write("".join(line + "\n" for line in lines))
        return path

    def check(self, path, *cap, env=None):
        merged = {**self.s.env, **(env or {})}
        done = subprocess.run(["python3", SCRIPT, path, *cap], env=merged, capture_output=True, text=True,
                              timeout=60)
        return done.returncode, done.stdout.strip()


class ReadingTest(UsageCapCase):
    def test_readings(self):
        rows = [
            ("below the cap", [event({"five_hour": (0.5, LATER), "seven_day": (0.2, LATEST)})],
             (0, "ok 50")),
            ("at the cap", [event({"five_hour": (0.9, LATER)})], (1, "over five_hour 90 %d 90" % LATER)),
            ("over in two windows names the later reset",
             [event({"five_hour": (0.95, LATER), "seven_day": (0.91, LATEST)})],
             (1, "over seven_day 91 %d 90" % LATEST)),
            ("the last reading wins", [event({"five_hour": (0.95, LATER)}), event({"five_hour": (0.1, LATER)})],
             (0, "ok 10")),
            ("a reset window says nothing", [event({"five_hour": (1, PAST)})], (0, "ok -")),
            ("an event with no usable window is skipped",
             [event({"five_hour": (0.95, LATER)}), event({"five_hour": ("x", LATER)})],
             (1, "over five_hour 95 %d 90" % LATER)),
            ("info without windows", [event(utilization=0.93, resetsAt=LATER, rateLimitType="five_hour")],
             (1, "over five_hour 93 %d 90" % LATER)),
            ("no events", ['{"type": "result"}', "not json"], (0, "ok -")),
            ("an event nested in other text is not read",
             [json.dumps({"type": "user", "text": event({"five_hour": (1, LATER)})})], (0, "ok -")),
        ]
        for name, lines, want in rows:
            with self.subTest(name):
                self.assertEqual(self.check(self.stream(*lines)), want)

    def test_missing_stream_has_no_reading(self):
        self.assertEqual(self.check(os.path.join(self.s.root, "missing.out")), (0, "ok -"))


class CapTest(UsageCapCase):
    def test_cap_values(self):
        path = self.stream(event({"five_hour": (0.8, LATER)}))
        rows = [
            ("default", (), None, (0, "ok 80")),
            ("env cap", (), {"CODE_FACTORY_DRIVE_USAGE_CAP": "0.75"}, (1, "over five_hour 80 %d 75" % LATER)),
            ("argument beats env", ("0.85",), {"CODE_FACTORY_DRIVE_USAGE_CAP": "0.75"}, (0, "ok 80")),
            ("off", ("off",), None, (0, "off")),
            ("zero", ("0",), None, (0, "off")),
            ("one", ("1",), None, (0, "ok 80")),
        ]
        for name, cap, env, want in rows:
            with self.subTest(name):
                self.assertEqual(self.check(path, *cap, env=env), want)

    def test_bad_caps_are_usage_errors(self):
        path = self.stream()
        for cap in ("abc", "-0.1", "1.5", "nan", "inf", ""):
            with self.subTest(cap):
                self.assertEqual(self.check(path, cap)[0], 2)


if __name__ == "__main__":
    unittest.main()

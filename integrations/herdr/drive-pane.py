#!/usr/bin/env python3
"""Shows one code-factory drive in its herdr pane and in herdr's sidebar.

Usage: python3 drive-pane.py <slug> [--interval SECONDS]

Run it in a herdr pane (drive-panes.py opens the first ones). Every interval it reads the live
managers and reports the drive for <slug> on this pane: state working while its lock is live, idle
("stopped") when not, and the phase and age as sidebar tokens. One drive pane at a time (a file
lock) also opens panes for drives that started since and refreshes the `drives` workspace's
summary token; it waits a short grace period after starting, so panes herdr restores re-report
before it looks for missing ones. It registers itself as the pane's resume command, so herdr
starts it again after a restart. Ctrl-C stops it and releases the pane; closing the pane stops it
for good.
"""
from __future__ import annotations

import argparse
import datetime
import os
import signal
import sys
import time
from typing import Optional

from herdr_cli import (HERE, SOURCE, Duty, Manager, ManagersError, agent_label, clip, herdr,
                       is_drive, live_managers, require_herdr, seq)

GRACE = 20


def ago(seconds: int) -> str:
    return "%ds" % seconds if seconds < 120 else "%dm" % (seconds // 60)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("slug")
    parser.add_argument("--interval", type=float, default=5)
    args = parser.parse_args()
    require_herdr()
    pane = os.environ["HERDR_PANE_ID"]
    label = agent_label(args.slug)
    resume = ["python3", os.path.join(HERE, "drive-pane.py"), args.slug]
    duty, recent, started = Duty(), dict[str, float](), time.time()

    def release(*_: object) -> None:
        herdr("pane", "release-agent", pane, "--source", SOURCE, "--agent", label)
        sys.exit(0)

    signal.signal(signal.SIGINT, release)   # a deliberate stop; SIGHUP/SIGTERM keep the resume command
    last_state = ""
    while True:
        m: Optional[Manager] = None
        error = ""
        try:
            managers = live_managers()
            m = next((x for x in managers if x.slug == args.slug and is_drive(x)), None)
            if time.time() - started >= GRACE:
                duty.run(managers, recent)
        except (ManagersError, RuntimeError) as e:
            error = str(e)
        state = "unknown" if error and not m else ("working" if m else "idle")
        phase = clip(m.phase if m else (error or "stopped"))
        age = ago(m.age_seconds()) if m else ""
        if state != last_state:
            herdr("pane", "report-agent", pane, "--source", SOURCE, "--agent", label, "--state", state,
                  "--seq", seq(), "--", *resume)
            last_state = state
        herdr("pane", "report-metadata", pane, "--source", SOURCE, "--agent", label, "--seq", seq(),
              "--display-agent", clip("drive · " + args.slug), "--state-label", "working=" + phase,
              "--state-label", "idle=stopped", "--token", "phase=" + phase, "--token", "age=" + age,
              "--ttl-ms", str(int(args.interval * 3000)))
        print("\033[2J\033[H", end="")
        print("drive  %s   (%s)" % (args.slug, datetime.datetime.now().strftime("%H:%M:%S")))
        if m:
            print("mode   %s\nphase  %s\nage    %s since last update\nstart  %s\nrepo   %s"
                  % (m.mode, m.phase, age, m.started.strftime("%Y-%m-%d %H:%M"), m.repo))
        else:
            print(error or "not running (no live drive lock)")
        sys.stdout.flush()
        time.sleep(args.interval)


if __name__ == "__main__":
    main()

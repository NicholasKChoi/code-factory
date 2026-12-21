#!/usr/bin/env python3
"""Says whether the plan usage a Claude Code stream last reported is at or over the drive's usage cap.

Usage: usage-cap.py <STREAM> [CAP]
  STREAM  a stream-json output file (one JSON event per line; other lines are skipped).
  CAP     a fraction: 0 (any zero) or `off` turns the check off; otherwise a number above 0 and at
          most 1. Default: $CODE_FACTORY_DRIVE_USAGE_CAP, else 0.9.
Reading: the last line whose JSON is an object of type `rate_limit_event` with at least one usable
  window. Its windows are rate_limit_info.unifiedWindows (name -> {utilization, resetsAt}); an info
  without that map is one window named by its rateLimitType (default `limit`) with the info's own
  utilization and resetsAt. A window is usable when utilization is a number and resetsAt an integer
  epoch later than now: a window whose reset has passed has refilled, so it says nothing.
Stdout and exit:
  0 `off`              the cap is off (the stream is not read).
  0 `ok <pct|->`       no usable window is at or over the cap; <pct> is the highest usable window's
                       utilization as a whole percent, `-` when the stream has no usable reading (a
                       missing or unreadable stream included).
  1 `over <window> <pct> <resetsAt> <cap pct>`  a usable window's utilization is at or over the cap;
                       of those, the one with the latest resetsAt (the loop must wait for every one).
  2 a usage line on stderr: wrong arguments or a CAP that is not one of the forms above.
Percents round half up to a whole number. Callers: drive-loop.sh (between passes) and
agent-cap-guard.sh (before an agent launch in a pass).
"""
import json
import math
import os
import sys
import time

USAGE = "usage: usage-cap.py <STREAM> [CAP]   (CAP: off, 0, or a fraction in (0, 1])"


def parse_cap(text):
    text = text.strip()
    if text == "off":
        return None
    try:
        cap = float(text)
    except ValueError:
        return False
    if not math.isfinite(cap) or cap < 0 or cap > 1:
        return False
    return None if cap == 0 else cap


def pct(value):
    return str(int(math.floor(value * 100 + 0.5)))


def windows(info, now):
    """The usable (name, utilization, resetsAt) windows of one rate_limit_info."""
    raw = info.get("unifiedWindows")
    if isinstance(raw, dict) and raw:
        items = list(raw.items())
    else:
        items = [(info.get("rateLimitType") or "limit", info)]
    out = []
    for name, w in items:
        if not isinstance(w, dict):
            continue
        util, reset = w.get("utilization"), w.get("resetsAt")
        if isinstance(util, bool) or not isinstance(util, (int, float)) or not math.isfinite(util):
            continue
        if isinstance(reset, bool) or not isinstance(reset, int) or reset <= now:
            continue
        out.append((str(name), float(util), reset))
    return out


def last_reading(path, now):
    try:
        with open(path, errors="replace") as f:
            lines = f.readlines()
    except OSError:
        return []
    for line in reversed(lines):
        if "rate_limit_event" not in line:
            continue
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if not isinstance(event, dict) or event.get("type") != "rate_limit_event":
            continue
        info = event.get("rate_limit_info")
        if isinstance(info, dict):
            found = windows(info, now)
            if found:
                return found
    return []


def main(argv):
    if len(argv) not in (1, 2):
        print(USAGE, file=sys.stderr)
        return 2
    cap = parse_cap(argv[1] if len(argv) == 2 else os.environ.get("CODE_FACTORY_DRIVE_USAGE_CAP", "0.9"))
    if cap is False:
        print(USAGE, file=sys.stderr)
        return 2
    if cap is None:
        print("off")
        return 0
    found = last_reading(argv[0], int(time.time()))
    over = [w for w in found if w[1] >= cap]
    if over:
        name, util, reset = max(over, key=lambda w: w[2])
        print("over %s %s %d %s" % (name, pct(util), reset, pct(cap)))
        return 1
    print("ok %s" % (pct(max(w[1] for w in found)) if found else "-"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

"""Shared glue for the herdr integration: the herdr version check, herdr CLI calls, and the engine's
read-only manager view (scripts/managers.py). Expected to change with herdr; not behavior-tested."""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from typing import Any

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "scripts"))
from managers import Manager, ManagersError, live_managers  # noqa: E402

__all__ = ["Manager", "ManagersError", "live_managers", "HERE", "SOURCE", "herdr", "herdr_json",
           "require_herdr", "seq", "clip", "agent_label"]

SUPPORTED = (0, 9)          # herdr minor series these scripts were written against
SOURCE = "code-factory"     # the --source id every report from this integration carries
BIN = os.environ.get("HERDR_BIN_PATH") or "herdr"


def require_herdr() -> None:
    """Exit 2 unless running inside a herdr pane on a supported herdr version."""
    if os.environ.get("HERDR_ENV") != "1" or not os.environ.get("HERDR_PANE_ID"):
        sys.exit("run this inside a herdr pane (HERDR_ENV and HERDR_PANE_ID are not set)")
    out = subprocess.run([BIN, "--version"], capture_output=True, text=True).stdout
    match = re.search(r"(\d+)\.(\d+)\.\d+", out)
    if not match or (int(match[1]), int(match[2])) != SUPPORTED:
        sys.exit("herdr %s is not supported; these scripts target herdr %d.%d.x (integrations/herdr/README.md)"
                 % (out.strip() or "(unknown)", *SUPPORTED))


def herdr(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([BIN, *args], capture_output=True, text=True)


def herdr_json(*args: str) -> dict[str, Any]:
    done = herdr(*args)
    if done.returncode != 0:
        raise RuntimeError("herdr %s failed: %s" % (" ".join(args), done.stderr.strip()))
    return json.loads(done.stdout)["result"]


def seq() -> str:
    """A report sequence number that only grows, across restarts too."""
    return str(time.time_ns() // 1_000_000)


def clip(text: str, limit: int = 80) -> str:
    """herdr caps metadata text at 80 characters."""
    text = " ".join(text.split())
    return text if len(text) <= limit else text[: limit - 1] + "…"


def agent_label(slug: str) -> str:
    return clip("cf-drive-" + re.sub(r"[^A-Za-z0-9_.-]", "-", slug))

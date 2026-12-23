"""Shared glue for the herdr integration: the herdr version check, herdr CLI calls, the drives
workspace, and the engine's read-only manager view (scripts/managers.py). Expected to change with
herdr; not behavior-tested."""
from __future__ import annotations

import fcntl
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from typing import Any, Optional

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "scripts"))
from managers import Manager, ManagersError, live_managers  # noqa: E402

__all__ = ["Manager", "ManagersError", "live_managers", "HERE", "SOURCE", "herdr", "herdr_json",
           "require_herdr", "seq", "clip", "agent_label", "is_drive", "sync", "Duty"]

SUPPORTED = (0, 9)          # herdr minor series these scripts were written against
SOURCE = "code-factory"     # the --source id every report from this integration carries
WORKSPACE = "drives"        # label of the herdr workspace that holds the drive panes
BIN = os.environ.get("HERDR_BIN_PATH") or "herdr"


def require_herdr() -> None:
    """Exit unless running inside a herdr pane on a supported herdr version."""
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


def is_drive(m: Manager) -> bool:
    return m.kind == "drive" and m.lane is None


def _workspace() -> tuple[str, Optional[str]]:
    """The drives workspace id, and a fresh empty pane in it when it was just created."""
    for w in herdr_json("workspace", "list")["workspaces"]:
        if w["label"] == WORKSPACE:
            return w["workspace_id"], None
    made = herdr_json("workspace", "create", "--label", WORKSPACE, "--cwd", os.path.expanduser("~"),
                      "--no-focus")
    return made["workspace"]["workspace_id"], made["root_pane"]["pane_id"]


def _open(slug: str) -> None:
    workspace, pane = _workspace()
    if pane is None:
        panes = [p for p in herdr_json("pane", "list")["panes"] if p["workspace_id"] == workspace]
        drives = [p for p in panes if str(p.get("agent", "")).startswith("cf-drive-")]
        anchor = (drives or panes)[-1]["pane_id"]
        pane = herdr_json("pane", "split", anchor, "--direction", "down")["pane"]["pane_id"]
    herdr("pane", "run", pane, "python3 %s %s" % (os.path.join(HERE, "drive-pane.py"), slug))


def _summary(drives: list[Manager]) -> str:
    if not drives:
        return "no drive running"
    parts = ["%s: %s" % (m.slug, m.phase) for m in sorted(drives, key=lambda m: m.slug)]
    return clip("%d running · %s" % (len(drives), " · ".join(parts)))


def sync(managers: list[Manager], recent: dict[str, float], pinned: tuple[str, ...] = ()) -> None:
    """Open a pane for each live drive, and each pinned slug, that no pane shows yet, and refresh
    the drives workspace's `$drives` token. `recent` remembers slugs opened moments ago that have
    not reported yet."""
    drives = [m for m in managers if is_drive(m)]
    shown = {p.get("agent") for p in herdr_json("pane", "list")["panes"]}
    for slug in dict.fromkeys([m.slug for m in drives] + list(pinned)):
        if agent_label(slug) not in shown and time.time() - recent.get(slug, 0) >= 30:
            _open(slug)
            recent[slug] = time.time()
    workspace, _ = _workspace()
    herdr("workspace", "report-metadata", workspace, "--source", SOURCE, "--seq", seq(),
          "--token", "drives=" + _summary(drives), "--ttl-ms", "60000")


class Duty:
    """A non-blocking lock so only one drive pane per machine runs sync() at a time."""

    def __init__(self) -> None:
        path = os.path.join(os.environ.get("XDG_RUNTIME_DIR") or tempfile.gettempdir(), "code-factory-herdr.lock")
        self.fd = os.open(path, os.O_CREAT | os.O_RDWR, 0o600)

    def run(self, managers: list[Manager], recent: dict[str, float]) -> None:
        try:
            fcntl.flock(self.fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return
        try:
            sync(managers, recent)
        finally:
            fcntl.flock(self.fd, fcntl.LOCK_UN)

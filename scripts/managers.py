#!/usr/bin/env python3
"""The live code-factory managers, as typed values: the read-only view that UI integrations
(integrations/) import instead of reading lock files or `lock.py status` JSON. Stdlib only.

lock.py stays the one owner of the lock format and of liveness; this module runs `lock.py status`
and maps each line to a Manager, so a change to the lock file's fields changes this file and its
test, never an integration.

Contract:
  Manager (frozen dataclass)
    slug     the project's slug.
    repo     absolute path of the project's code repo.
    kind     "interactive" (a /code-factory:manage session) or "drive" (a drive loop); any other
             value the lock holds is passed through as is.
    lane     None for a manager lock, "design" for a design-lane lock.
    mode     the mode the holder acquired with (e.g. "drive", "build").
    phase    the holder's last recorded phase text.
    started  when the lock was acquired (aware datetime).
    updated  when the phase or mode was last recorded (aware datetime).
    age_seconds(now=None) -> int   whole seconds since `updated`, never negative.
  live_managers(timeout=10) -> list[Manager]
    One Manager per line of `lock.py status` (every project, both lock kinds), in its order.
    Raises ManagersError when lock.py cannot be run, exits non-zero, does not finish within
    `timeout` seconds, or prints a line that is not a JSON object holding slug, repo, kind, mode,
    phase, started, and updated (times as lock.py writes them, %Y-%m-%dT%H:%M:%S%z).
  parse(line) -> Manager
    The mapping for one status line; raises ManagersError as above.
"""
from __future__ import annotations

import datetime
import json
import os
import subprocess
import sys
from dataclasses import dataclass
from typing import Any, Optional, cast

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plugin  # noqa: E402

TIME_FORMAT = "%Y-%m-%dT%H:%M:%S%z"
FIELDS = ("slug", "repo", "kind", "mode", "phase", "started", "updated")


class ManagersError(Exception):
    pass


@dataclass(frozen=True)
class Manager:
    slug: str
    repo: str
    kind: str
    lane: Optional[str]
    mode: str
    phase: str
    started: datetime.datetime
    updated: datetime.datetime

    def age_seconds(self, now: Optional[datetime.datetime] = None) -> int:
        now = now or datetime.datetime.now(datetime.timezone.utc)
        return max(0, int((now - self.updated).total_seconds()))


def _time(lock: dict[str, Any], key: str) -> datetime.datetime:
    try:
        return datetime.datetime.strptime(str(lock[key]), TIME_FORMAT)
    except ValueError:
        raise ManagersError(f"unreadable {key} time in lock.py status line: {lock[key]!r}") from None


def parse(line: str) -> Manager:
    try:
        loaded: Any = json.loads(line)
    except ValueError:
        raise ManagersError(f"unreadable lock.py status line: {line}") from None
    if not isinstance(loaded, dict):
        raise ManagersError(f"unreadable lock.py status line: {line}")
    lock = cast(dict[str, Any], loaded)
    if any(key not in lock for key in FIELDS):
        raise ManagersError(f"unreadable lock.py status line: {line}")
    lane: Any = lock.get("lane")
    return Manager(
        slug=str(lock["slug"]), repo=str(lock["repo"]), kind=str(lock["kind"]),
        lane=None if lane is None else str(lane), mode=str(lock["mode"]), phase=str(lock["phase"]),
        started=_time(lock, "started"), updated=_time(lock, "updated"),
    )


def live_managers(timeout: float = 10) -> list[Manager]:
    try:
        cmd: list[str] = plugin.script_cmd("lock", "status")  # pyright: ignore[reportUnknownMemberType]
        done = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise ManagersError(f"lock.py status failed: {e}") from None
    if done.returncode != 0:
        raise ManagersError(f"lock.py status exited {done.returncode}: {done.stderr.strip()}")
    return [parse(line) for line in done.stdout.splitlines() if line.strip()]

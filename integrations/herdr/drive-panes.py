#!/usr/bin/env python3
"""Opens a herdr pane running drive-pane.py for each live code-factory drive that has none yet.

Usage: python3 drive-panes.py [--watch SECONDS]

Run it in a herdr pane. New panes go in a tab labeled `drives` in this pane's workspace (created
when missing). A drive already shown by a pane anywhere in the session (found by its agent label)
is skipped, so running it again never duplicates a pane. Without --watch it opens what is missing
and exits. With --watch it stays running: every SECONDS it opens panes for drives that started
since (after a short grace period at start, so panes herdr restores are not duplicated), prints
a table of every live manager, and registers itself as its pane's resume command so
it comes back after a herdr restart. Ctrl-C stops it and releases the pane.
"""
from __future__ import annotations

import argparse
import datetime
import os
import signal
import sys
import time

from herdr_cli import (HERE, SOURCE, Manager, ManagersError, agent_label, herdr, herdr_json,
                       live_managers, require_herdr, seq)

TAB = "drives"
SELF_LABEL = "cf-drives"
GRACE = 20   # seconds after a (re)start before opening panes: restored panes re-report their agent first


def drives_tab(workspace: str) -> tuple[str, list[str]]:
    """The drives tab id and its pane ids; ("", []) when the workspace has none."""
    tabs = herdr_json("tab", "list")["tabs"]
    tab = next((t["tab_id"] for t in tabs if t["workspace_id"] == workspace and t["label"] == TAB), "")
    panes = [p["pane_id"] for p in herdr_json("pane", "list")["panes"] if p["tab_id"] == tab] if tab else []
    return tab, panes


def open_pane(workspace: str, slug: str) -> None:
    tab, panes = drives_tab(workspace)
    if tab:
        pane = herdr_json("pane", "split", panes[-1], "--direction", "down")["pane"]["pane_id"]
    else:
        pane = herdr_json("tab", "create", "--workspace", workspace, "--label", TAB,
                          "--no-focus")["root_pane"]["pane_id"]
    herdr("pane", "run", pane, "python3 %s %s" % (os.path.join(HERE, "drive-pane.py"), slug))


def sync(workspace: str, managers: list[Manager], recent: dict[str, float]) -> None:
    shown = {p.get("agent") for p in herdr_json("pane", "list")["panes"]}
    for m in managers:
        if m.kind != "drive" or m.lane is not None or agent_label(m.slug) in shown:
            continue
        if time.time() - recent.get(m.slug, 0) < 30:     # opened moments ago; not reported yet
            continue
        open_pane(workspace, m.slug)
        recent[m.slug] = time.time()


def table(managers: list[Manager]) -> str:
    rows = ["%-22s %-12s %-6s %s" % ("slug", "kind", "age", "phase")]
    for m in sorted(managers, key=lambda m: m.slug):
        kind = "design lane" if m.lane else m.kind
        rows.append("%-22s %-12s %-6s %s" % (m.slug[:22], kind, "%ds" % m.age_seconds(), m.phase[:90]))
    return "\n".join(rows) if managers else "no manager is running"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--watch", type=float, metavar="SECONDS")
    args = parser.parse_args()
    require_herdr()
    pane = os.environ["HERDR_PANE_ID"]
    workspace = os.environ.get("HERDR_WORKSPACE_ID") or pane.split(":")[0]
    recent: dict[str, float] = {}
    started = time.time()
    if args.watch is None:
        sync(workspace, live_managers(), recent)
        return

    def release(*_: object) -> None:
        herdr("pane", "release-agent", pane, "--source", SOURCE, "--agent", SELF_LABEL)
        sys.exit(0)

    signal.signal(signal.SIGINT, release)
    herdr("pane", "report-agent", pane, "--source", SOURCE, "--agent", SELF_LABEL, "--state", "idle",
          "--seq", seq(), "--", "python3", os.path.join(HERE, "drive-panes.py"), "--watch", str(args.watch))
    herdr("pane", "report-metadata", pane, "--source", SOURCE, "--agent", SELF_LABEL, "--seq", seq(),
          "--display-agent", "code-factory managers", "--state-label", "idle=watching")
    while True:
        try:
            managers = live_managers()
            if time.time() - started >= GRACE:
                sync(workspace, managers, recent)
            body = table(managers)
        except (ManagersError, RuntimeError) as e:
            body = "status unavailable: %s" % e
        print("\033[2J\033[Hcode-factory managers   (%s)\n" % datetime.datetime.now().strftime("%H:%M:%S"))
        print(body)
        sys.stdout.flush()
        time.sleep(args.watch)


if __name__ == "__main__":
    main()

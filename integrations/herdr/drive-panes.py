#!/usr/bin/env python3
"""Opens a herdr pane running drive-pane.py for each live code-factory drive that has none yet,
then prints a table of every live manager.

Usage: python3 drive-panes.py [SLUG ...]

Run it in any herdr pane. Each SLUG gets a pane even when its drive is not running (it shows
`stopped` until the drive starts); pin the projects you drive, because opening panes for drives
that start later is done by the drive panes, so it needs at least one. Drive panes go in a workspace labeled `drives` (created when missing). A
drive already shown by a pane anywhere in the session (found by its agent label) is skipped, so
running it again never duplicates a pane. Run it once per herdr session: after that the drive
panes open panes for new drives themselves, and herdr restarts them after a restart.
"""
from __future__ import annotations

import argparse

from herdr_cli import Manager, live_managers, require_herdr, sync


def table(managers: list[Manager]) -> str:
    rows = ["%-22s %-12s %-6s %s" % ("slug", "kind", "age", "phase")]
    for m in sorted(managers, key=lambda m: m.slug):
        kind = "design lane" if m.lane else m.kind
        rows.append("%-22s %-12s %-6s %s" % (m.slug[:22], kind, "%ds" % m.age_seconds(), m.phase[:90]))
    return "\n".join(rows) if managers else "no manager is running"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("slugs", nargs="*", metavar="SLUG")
    args = parser.parse_args()
    require_herdr()
    managers = live_managers()
    sync(managers, {}, tuple(args.slugs))
    print(table(managers))


if __name__ == "__main__":
    main()

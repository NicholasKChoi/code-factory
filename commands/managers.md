---
description: List the code-factory managers running now, on any repo, with their mode, phase, and last update.
---

# code-factory: managers

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/lock.py" status
```

Each output line is one live manager lock as JSON; locks whose lease lapsed are left out. Print a
table: slug, repo, kind (`interactive` or `drive`, or `design lane` for a line with `"lane": "design"`),
mode, phase, started, and how long since `updated`. With no lines, say no manager is running.

A lock stays held while its Claude Code session (or drive loop) is open and renewing it, even if
that session is idle; it lapses within a minute of the session ending. To take one over, tell the
next `/code-factory:manage` run the other manager is gone; it then acquires with `--force`.

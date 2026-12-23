# herdr integration

Shows code-factory drives in [herdr](https://herdr.dev). Each drive gets a pane in a `drives`
workspace, and so a row in herdr's Agents sidebar (state dot, `drive · <slug>`, phase, age). The
`drives` workspace's row in the Spaces section carries a one-line summary of every running drive.

Written against herdr 0.9.x. The scripts check `herdr --version` at start and refuse any other
series. When herdr breaks them, adapt these files, or split into `v0/` and `v1/` folders if both
versions need support.

## Use

Once per herdr session, in any herdr pane:

```bash
python3 <plugin root>/integrations/herdr/drive-panes.py engine strategy-game-sim
```

It opens a pane in the `drives` workspace (created when missing) for each running drive and each
slug you name, then prints a table of every live manager. Run it with no slugs to just see the
table; it never duplicates a pane.

Each pane runs `drive-pane.py <slug>`. While the drive's lock is live it reports `working` with the
current phase, and `idle` (`stopped`) once the lock is gone, for example after the 2AM shutdown.
When the drive restarts, the same pane picks it up again. The drive panes also open panes for
drives that start later. That needs at least one drive pane, so name the projects you drive.

## Restarts

Each drive pane registers its script as the pane's resume command (`herdr pane report-agent ...
--`), so herdr starts it again after a restart. Drive panes wait 20 seconds after starting before
opening new panes, so restored panes re-report first and are not duplicated.

Ctrl-C in a pane stops its script and clears its sidebar row. Closing the pane stops it for good.

## Sidebar

Without any config, herdr's default rows show each drive's state dot and `drive · <slug>`. To add
each drive's phase and age, and the summary under the `drives` workspace, merge `sidebar.toml` into
`~/.config/herdr/config.toml`, then run `herdr server reload-config`. The snippet only adds tokens
this integration reports, so other rows don't change.

## Boundaries

These scripts read engine state only through `scripts/managers.py` (`Manager`, `live_managers()`).
They have no behavior tests. CI type-checks them with pyright in strict mode, so a change to
`Manager` that breaks them fails the build.

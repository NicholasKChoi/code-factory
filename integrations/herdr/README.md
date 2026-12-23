# herdr integration

Shows code-factory drives in [herdr](https://herdr.dev): one pane per running drive, each with a
row in herdr's sidebar (state dot, `drive · <slug>`, phase, age), plus one overview pane listing
every live manager.

Written against herdr 0.9.x. The scripts check `herdr --version` at start and refuse any other
series. When herdr breaks them, adapt these files, or split into `v0/` and `v1/` folders if both
versions need support.

## Use

In any herdr pane:

```bash
python3 <plugin root>/integrations/herdr/drive-panes.py --watch 10
```

That pane becomes the overview. Every 10 seconds it opens a pane in a `drives` tab for each drive
that has none yet. Each drive pane runs `drive-pane.py <slug>`. While the drive's lock is live it
reports `working` with the current phase, and `idle` (`stopped`) once the lock is gone, for
example after the 2AM shutdown. When the drive restarts, the same pane picks it up again.

Without `--watch`, `drive-panes.py` opens any missing panes once and exits.

## Restarts

Both scripts register themselves as their pane's resume command (`herdr pane report-agent ... --`).
After a herdr restart, herdr starts them again in the same panes, so this is a one-time setup per
session. The overview waits 20 seconds after it starts before opening panes, so a restored drive
pane re-reports first and is not duplicated.

Ctrl-C in a pane stops its script and clears its sidebar row. Closing the pane stops it for good.

## Sidebar

Without any config, herdr's default rows show the state dot and `drive · <slug>`. To add the phase
and age, merge `sidebar.toml` into `~/.config/herdr/config.toml`, then run `herdr server reload-config`.
The snippet only adds tokens that drive panes report, so other panes' rows don't change.

## Boundaries

These scripts read engine state only through `scripts/managers.py` (`Manager`, `live_managers()`).
They have no behavior tests. CI type-checks them with pyright in strict mode, so a change to
`Manager` that breaks them fails the build.

required: no

Add the `triage` block to `REPO.md`, if missing, right after `choreBudget` (its comment lines
included), copied from `${CLAUDE_PLUGIN_ROOT}/templates/REPO.md`:

```yaml
triage:
  auto: false                     # true: tag untagged BACKLOG.md items with the triage recommendation
                                  #   instead of asking (a drop is still asked); manage.md Backlog intake
```

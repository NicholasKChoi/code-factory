required: no
unattended: yes

Add the `upgrade` block to `REPO.md`, if missing, right after the `worktreeRoot` line (its comment
lines included), copied from `${CLAUDE_PLUGIN_ROOT}/templates/REPO.md`:

```yaml
upgrade:
  auto: true                      # true: a manager pass applies pending migrations that can run unattended
                                  #   (manage.md Load state); false: the owner runs /code-factory:upgrade
```

Skip any part already done. When `REPO.md` already has an `upgrade` block, leave it and its `auto`
value as they are, `true` or `false`; add only an `auto: true` line when the block lacks `auto`.
Change no other line. With `auto: true`, a manager pass that holds the lock applies the next pending
migrations itself; the owner sets `auto: false` to keep running `/code-factory:upgrade` by hand.

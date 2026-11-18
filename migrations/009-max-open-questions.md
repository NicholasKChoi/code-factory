required: no
unattended: yes

Add `maxOpenQuestions` to each `projects/*/PROJECT.md` that lacks it, right after the `driveOnAnswer`
line (after `questionBoard` when there is no `driveOnAnswer` line), with its comment lines, copied from
`${CLAUDE_PLUGIN_ROOT}/templates/PROJECT.md`:

```yaml
maxOpenQuestions: 5               # board items open at once; board.py queues the rest (handoffs and repros
                                  #   always post), and stages size their questions to the free slots;
                                  #   none or 0: no cap
```

Leave a `maxOpenQuestions` line that is already there as it is. Change no other line. Items already
open on a board stay open; once the field is set, new questions past the cap queue until enough of
them are answered.

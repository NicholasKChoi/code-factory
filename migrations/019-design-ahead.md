required: no
unattended: yes

Each project may now hold `design-ahead.json`, the record of a `design-ahead` session
(`${CLAUDE_PLUGIN_ROOT}/pipelines/milestone.md`, Design ahead): `{"id": "<milestone>", "step":
"<stage>"}`, written and deleted only by `scripts/design-ahead.sh`. A design-ahead session also holds
a second lock per project beside the manager lock (`lock.sh --lane design`).

No state needs rewriting: a missing file means no milestone is being designed ahead. Change nothing.
Tell the owner that `/code-factory:manage design-ahead` designs the next milestone in chat while the
current one is delivered, and that the manager picks the design up once the current milestone
closes.

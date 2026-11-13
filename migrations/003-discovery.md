required: no

Add the `discovery` block to `REPO.md`, if missing, right after the `triage` block (its comment lines
included), copied from `${CLAUDE_PLUGIN_ROOT}/templates/REPO.md`:

```yaml
discovery:                        # scheduled scanners that file backlog items (pipelines/discovery.md);
                                  #   each runs at most once per interval (30m, 24h, 7d); "" turns it off
  docs: 24h                       # docs made stale or missing by merges (only when the base moved)
  standalone: 24h                 # base CI failures, open issues, dependency alerts, new TODOs, lint drift
  milestone: 7d                   # where the product stands in its field; web research, always asked
  maxItems: 5                     # most items one scanner files per run; none (or 0): no cap
```

Ask the owner before adding it whether to keep each default or turn a scanner off (`""`); the
milestone scanner runs web research weekly. For `maxItems`, `none` (or `0`) means no cap. An
existing `maxItems` keeps its value; refresh only its comment.

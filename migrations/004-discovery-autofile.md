required: no

Add `autoFile` under the `discovery` block of `REPO.md`, if missing, after `maxItems` (its comment
lines included), copied from `${CLAUDE_PLUGIN_ROOT}/templates/REPO.md`:

```yaml
  autoFile:                       # item confidences tagged into their pipeline without asking, per
                                  #   scanner; the rest get the triage question; low is never filed
    docs: [high, standard]
    standalone: [high]
    milestone: []                 # [high] lets a clear idea feed the next milestone's criteria
```

Also drop "always asked" from the `milestone:` line's comment if it is there. Show the owner the
defaults: high-confidence docs and standalone items, and standard docs items, now go to their
pipeline without a question; milestone ideas are still asked. Keep any change they ask for.

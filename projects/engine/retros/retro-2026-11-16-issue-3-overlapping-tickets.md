# standalone ticket stage: write tickets that edit the same file section one after another

Confidence: high. Source: engine retro 2026-11-16, pattern 4.

## Problem

`pipelines/standalone.md` `## ticket`: "`run` step 0 does this for every tagged item, in parallel". When
two items of one wave change the same section of a file, each ticket agent writes against the base and
cannot see the other: there is no ticket file or graph row yet. `agents/ticket.md` ("Check the design
and the open tickets for code this ticket would change that another ticket deletes or replaces") and
spec-gate check 14 exist, but the author has nothing to read, and spec-gate finds one sibling per round.

In the engine project this produced eight re-spec sections on four tickets in two waves:

- Wave of 2026-11-15 19:56 (ENG-031..035, all written within two minutes): ENG-033 Re-spec 1 ("Depends
  on said none while the change edits the step 1 ENG-031 rewrites"), Re-spec 2 (quoted an ENG-031 clause
  that ENG-031 does not contain), Re-spec 3; ENG-034 Re-spec 2 (overlap with ENG-031 undeclared),
  Re-spec 3 (ENG-033 edits the same sentences).
- Wave of 2026-11-16 10:22 (ENG-052..057): ENG-054 Re-spec 1 ("the ticket ignored ENG-053, which
  rewrites the same Auto-merge and step 5 sentences"); ENG-056 Re-spec 2 (ignored ENG-053 and ENG-054),
  Re-spec 3 (ENG-054's reason classes had none for its case).

## Suggested edit

`pipelines/standalone.md`, `## ticket`, replace the first sentence's "in parallel" rule:

```diff
-`run` step 0 does this for every tagged item, in parallel: launch `code-factory:ticket` with the
-item (...)
+`run` step 0 does this for every tagged item: launch `code-factory:ticket` with the item (...)
+Before launching, group the items by what they change: two items are in one group when they name the
+same file and the same section, heading, step, or function, or when one names a rule the other
+rewrites. Items alone in their group launch in parallel. Within a group, launch one item at a time
+in backlog order, and give each later launch the ids and ticket paths of the group's earlier tickets
+as open tickets it must read; its ticket states the earlier ticket's end state and sets `Depends on`
+when it edits the same text. Add each row before launching the next item of its group.
```

`commands/manage.md` `run` step 0 points at this section already; if it restates "in parallel", make it
agree. The same rule applies to the docs pipeline's ticket stage if it launches in parallel.

## Would it have stopped each occurrence

- ENG-033 and ENG-034 would have been written after ENG-031 (and ENG-034 after ENG-033), reading the
  finished tickets: the `Depends on` lines and end-state wording of Re-specs 1 to 3 would be in the
  first draft, and ENG-033 could not have quoted a clause ENG-031 lacks.
- ENG-054 would have been written after ENG-053, and ENG-056 after ENG-054, so its reason class would
  have been added against ENG-054's list.

Side effect: a wave with an overlapping group takes a few minutes longer to ticket. Unrelated items are
unaffected.

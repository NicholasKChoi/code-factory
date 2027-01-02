# M8: owner answers for ticket checks

## ENG-333 (applied)

Acceptance 1 (urgent post over a pending entry, then a stop and a restart): state the observable as a
rule. Across both runs the log's notice posts exactly once in total, and never both in the urgent path
and again in a digest. By stop point:

- Stop at the write that drops the pending entry (before it takes effect): the entry is still pending
  after the restart, the log is quiet there (mtime at or before `started`), so the urgent path does not
  post it, and the restart's digest flush posts it once.
- Stop after the urgent post and before the record write: the pending file holds no entry for the log,
  and no digest posts it.

The test still fails when the urgent post comes before the drop is saved.

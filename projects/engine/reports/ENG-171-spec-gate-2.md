# ENG-171 spec gate (report 2)

Verdict: NEEDS_SPEC

ticket-lint (`--graph`, `--spec`, origin/main): no errors, no warnings. Read at origin/main: scripts/next.sh,
scripts/merge.sh, scripts/rebase.sh, scripts/drive-loop.sh, commands/manage.md, docs/guide.md,
tests/acceptance/test_next.py, fixture.py. The named files and the three named tests exist; scripts/declines.py
is absent and the ticket says it is new.

## Gaps

1. **Scope, `merge` pick and repeat rule (item 8, 16) - a final-class retry never converges.** A `risk`, `gate`,
   or `stale-body` decline fires `merge` when the recorded head differs from the head the decline line
   carries. The retry runs the unchanged Auto-merge conditions; on the new head it usually declines with the
   same class. The repeat rule (unchanged, out of scope) logs nothing for a same-class decline, so the
   carried head stays the old one, and `next.sh` picks `merge` on every later pass and every drive start,
   each a full manager session that changes nothing. Criterion 57 only stops one loop after one pass. The
   implementer must guess whether a same-class decline at a new head logs a new line (making the repeat
   rule compare the head for final classes) or whether the standing re-pick is accepted. Fix: decide it.
   Either say a final-class decline whose head differs from the carried head is logged (the repeat rule
   compares class and head for the final classes only; retryable classes stay class-only), with a
   `merge.sh decline` test for it and a `next.sh` test that the pick stops after that line is logged; or
   record the standing re-pick as accepted and say what bounds its cost. Unmarked: it changes the repeat
   rule the ticket lists as out of scope, so the author or owner picks.

2. **Acceptance criterion 57 - not testable as written (item 2).** "A test pins that the pass does not change
   any file the drive loop's change check watches" describes a manager pass, which is prompt text; no
   acceptance test runs it. Rewrite as what a script test sees: (a) `merge.sh decline` with the same class
   prints nothing whatever the head (already in criterion 56); (b) `next.sh` keeps printing `pick: merge`
   with `forced: no` after that repeat; (c) a `test_drive_loop.py` case with the fake claude shows that an
   unchanged pass on an unforced `merge` pick ends the loop after one pass with no "skipped next.sh pick"
   line. Drop the claim about the manager's file changes, or move it to the reviewer-checked prose
   criterion.

3. **Scope, `next.sh` REPO.md hand reader (item 2, 12, 16) - outcomes unspecified and untested.** The ticket
   says `next.sh` reads `maxMergeRisk` "by a hand reader that rejects forms it does not know", but does not
   say what "reject" does: exit 1 (the header's "state file cannot be read")? treat as empty? What happens
   when `REPO.md` is missing or has no `autoMerge` block (the fixture writes REPO.md from the template, but a
   real factory dir may differ)? What values are known (`low|medium|high|""`)? The same applies to reading
   `openPRs.<PR>.headSha` from a `checkpoint.json` whose `openPRs` entry is not an object or has a
   non-string head. An implementer guesses, and a wrong guess makes every existing next.sh case exit 1 or
   silently disable the pick. Fix: state the outcome for each unreadable or unknown form and add a criterion
   table over them (unknown value, missing block, missing file, non-object `openPRs` entry, non-string
   `headSha`), each naming the exit code or pick. The empty-`maxMergeRisk` case in criterion 53 stays.

4. **Mode `merge` prose, Behind PRs rebase (item 16, high risk) - a push action with a reviewer-only
   criterion.** Mode `merge` runs the base-behind rebase (a force-push that revert does not undo) for
   candidates "whether or not the base moved this pass". Criterion 58 is reviewer-confirmed only, so
   tech-lead would return NEEDS_SPEC for an untested hotspot. Three specifics the implementer must otherwise
   guess:
   - Run step 0.2's batched `gh pr list --json ...mergeStateStatus` read only runs when the base tip moved
     (`If the base tip equals lastBaseSha ... only check for un-drafted PRs`). Mode `merge` has no
     `mergeStateStatus` to read when the base did not move, so the ticket must say it makes the batched
     read with `mergeStateStatus` on every `merge` pass, and how `UNKNOWN` (0.4) is handled there.
   - `rebase.sh` fork form accepts only a row with status `in_review` (rebase.sh line ~223, exit 4
     otherwise) and the Behind PRs pre-filter is `in_review` only, but the ticket says "every candidate PR"
     (candidates include `awaiting_merge`). Say `in_review` only, or accept the logged non-zero `behind:`
     line for `awaiting_merge`.
   - Move the selection into code the prose calls (for example a mode of an existing script that prints the
     PR numbers to rebase, from the batched read, the graph, and the `behind:` dedupe), with a test that
     fails when a non-`DIRTY`/`BEHIND` PR, a non-`in_review` row, a milestone row, or a PR whose latest
     `behind:` line has a non-zero exit at the current base tip is selected. If the author keeps it as
     prose, the criterion must at least name the `rebase.sh` guard tests that already refuse these cases
     and say Mode `merge` adds no selection beyond the pre-filter.

5. **Scope, rule exceptions and stale statements (item 11, 17) - delegated to the implementer's search.**
   "Search other statements ... and fix each" leaves the list to the implementer. My search at origin/main
   finds these statements the new mode makes untrue or incomplete, beyond the ones the ticket names. Name
   them in Scope:
   - `commands/manage.md` line 3 `argument-hint` (mode list; add `merge` if the mode is user-invokable, or
     say it is pick-only and stays out).
   - `commands/manage.md` line ~90 Auto-upgrade step 1 (the list of mode lock names `run`, `drive`, `babysit`,
     ... ; add `merge`).
   - `commands/manage.md` Backlog intake placement (lines ~366-376): "A pick other than `run` gets intake only,
     not `run`'s reconcile. The one exception is a drive's terminal `retro` with open-PR pass candidates".
     A `merge` pick runs reconcile, so this becomes a second exception on a rule stated in several places;
     the ticket's "intake" wording for Mode `merge` must edit every statement of the rule (the "next that
     picks milestone/debug/retro" placement bullets and this sentence), not only add the mode.
   - `commands/manage.md` Mode `drive` closing prose (~1100): "open standalone and docs PRs are reconciled by
     the open-PR pass" (the `retro` path only).
   - `commands/manage.md` Mode `next` final bullet "Otherwise: `run` (its reconcile picks up merges ...)":
     the script now picks `merge` before it.
   - `pipelines/retro.md` line 13 ("the open-PR pass ... then ends"), and `docs/guide.md` "Files behind the
     boxes" `NEXT`/`LOOP` rows if `merge.sh`/`rebase.sh` now run under a `merge` pick (check, name if so).
   - `scripts/drive-loop.sh` header (~line 44): says drained/wait end the loop; unchanged, but confirm.
   Mark: mechanical (adding sites to the Scope list; the statement to change is named above).

6. **Scope, `declines.py` and `merge.sh decline` head format (item 2, 13) - parse rule not stated.** The line
   ends ` head <head>`, but a detail may itself end in text, and `merge.sh run` details already contain
   `head moved from <pin> to <head>`. The ticket does not say how `declines.py` finds the carried head (end
   of line only? first match?), what it returns for an unreadable class with a head, or the return shape the
   two callers share. Fix: state the rule (the carried head is the 7-40 hex digits after a final ` head `
   at end of line; a `head moved from ... to ...` detail never counts) and add a criterion that a
   `merge-failed` decline whose detail holds `head moved from A to B` and no carried head yields no head in
   `next.sh`. The criterion 56 sentence "a test that changes how declines.py reads a line changes both"
   describes a mutation, not an outcome; replace it with: one log fixture classified identically by
   `merge.sh decline` (repeat or print) and `next.sh` (fire or not), including a `resolved:` line and an
   unreadable class.

## Notes

- Item 16 hotspots otherwise covered by tests: the head-differs decision and the ordering are pinned by
  criteria 52 to 55. The `merge` pick's `forced: no` is covered by gap 2.
- A retryable decline that never clears (`checks-pending` on a check that never finishes, `stack`) re-picks
  `merge` at every loop start (one unchanged session each). The ticket accepts this implicitly; say so under
  Open questions or Scope so review does not flag it.
- `merge.sh decline` runs its python as `python3 -`, so `import declines` needs `sys.path` to hold
  `$here`; the ticket should mention it to avoid a cwd-dependent import (`next.sh` has the same issue).
- Type Bug, risk high, Depends on none, On merge `none`, diagrams present, Unverified assumptions listed,
  PROJECT.md Decisions (hand readers) agrees: no gaps found there.

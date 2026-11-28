# ENG-172 spec-gate report 2

Verdict: NEEDS_SPEC

ticket-lint (--spec, origin/main): no errors. One warning, review-only on the criterion that
covers `agents/retro.md`, `pipelines/retro.md`, `docs/guide.md`, and `allow.sh` agreeing. That text has no
test, so the warning is acceptable for the prose part. See gap 3 for the part that can be tested.

## Gaps

1. Contracts / Correct as written: the ticket invents a checkpoint field. Scope and Out of scope say the pipeline
   records the pinned SHA as `retro.sha` in `checkpoint.json` and that "`retro.sha` keeps its meaning".
   No `retro.sha` exists at origin/main. Grep over `agents/`, `commands/`, `pipelines/`, `templates/`,
   `scripts/` finds only `retro.lastRun`, "a date and a state-branch SHA". `commands/manage.md` lines
   979 and 985 (the `next` retro trigger) and `agents/retro.md` Window read `retro.lastRun`. A new
   `retro.sha` field would leave step 1's Window and `manage.md` reading a field the pipeline no longer
   writes, or add a second field with an undefined relation to `lastRun`. It also breaks "no migration:
   field keeps its meaning". Fix: state that step 4 still sets `retro.lastRun` to today and the pinned
   SHA instead of the `HEAD` read at step 4, and delete every `retro.sha` mention. Also say how the agent
   splits `retro.lastRun` into `--since-date` and `--since-sha`; the stored shape is not defined in any
   repo file, so the ticket must state it (or point at where it is defined).

2. Untested hotspots (high risk): item 16.
   a. Criterion 1 proves only that the ticket-section collector reads at the pin. The same ticket says the
      PR-number list from `TASK-GRAPH.md`, `LESSONS.md` entries, `retros/`, the `reports/` evidence listings,
      and graph history are read at the pin. A working-tree read in any of those passes every listed
      criterion. Fix: add a criterion, as a table over those sources, that commits a change to each source
      after the pin and asserts the bundle holds the pinned content. Examples: a PR number added to
      `TASK-GRAPH.md` after the pin gets no `gh` call; a new `LESSONS.md` `Retire when:` entry is absent;
      a report added after the pin is not listed.
   b. The decision "record the pinned SHA, not `HEAD` at step 4" lives only in prose (agent report to
      pipeline step 4). No test fails if the pipeline or agent goes back to `HEAD`, and a wrong value
      silently skips or repeats a window. Fix: move the recording into code. For example the script, or a
      small tested script the pipeline calls, writes `retro.lastRun` into `checkpoint.json` from the
      bundle's pin file. Add a test that the value written is the pinned SHA after a later state commit.
      Otherwise the ticket must say why the hotspot is covered.
   c. The `--since-sha` boundary (criterion 2) is covered. Add one case where `--since-sha` equals the pin
      (empty window) and one where it is not an ancestor of the pin. The ticket must say whether the second
      is a collector failure or a script failure.

3. Testable criteria: criterion "Review reads these against the script's header" for `docs/guide.md` and
   `allow.sh` agreement. The `allow.sh` part is testable. Name it: `allow.sh` output and settings contain
   the `retro-gather.sh` rule, in the style of `AllowRuleTest` in `tests/acceptance/test_pass_context.py`.
   `test_allow_coverage.py` only checks prompt calls against rules, so it does not prove the rule exists
   unless `agents/retro.md` carries the call. Also, "other tests keep their assertions" is a rule, which is
   fine, but the ticket does not name `test_pass_context.py::AllowRuleTest`, which pins the base allow
   group. Add it, or confirm it needs no change. Searching `tests/` shows it pins only
   `pass-context.sh` and `drive-cost.py`, so it stays valid unless the ticket extends it.

4. Testable criteria / Scope: test setup is underspecified. Criterion 3 and 6 need a fake `drive-cost.py`,
   but the script runs `scripts/drive-cost.py` from its own directory and nothing in Scope lets a test
   substitute it. The implementer must invent an override such as an env var, or copy the script tree.
   Fix: state the mechanism, which is a header-documented test seam or a scratch copy of `scripts/`
   holding the fake. Criterion 6 can be tested by recording the argv the fake receives.

5. Decisions / Chore claim: the ticket says no finding changes, but the existing PR-comments step covers
   "PRs recorded in any project's TASK-GRAPH.md **or merged in the window**". The new collector reads only
   the TASK-GRAPH numbers at the pin. This drops a source. Fix: either keep merged-in-the-window PRs, with
   a test, or say the narrowing is intended and update the Chore rationale. Gate reports in
   `projects/*/reports/` that step 3 read on demand also are not in the bundle. Say whether the agent
   reads them from the working tree (not at the pin) or from the pin through `git show`.

6. Correct as written (Type): Scope moves the retro agent's window-end value and changes which ticket
   sections the next retro sees. The ticket's own Context says a commit mid-retro was skipped; after this
   change it is not skipped. That is an owner-visible behavior change of retro output, not a pure refactor.
   Judge: this is a Bug fix for a standalone ticket (the recorded window silently loses commits). Fix: set
   Type to Bug and state the base's wrong behavior in Context. Add a criterion that reproduces it
   (criterion 1 does, once Type is Bug).

## Notes

- Unverified assumptions list looks complete for gh concurrency and git concurrent reads. `gh api
  --paginate` under parallel runs and a missing `gh` in the sandbox are both covered by the failure path.
- Criterion 5 (no process survives) should also cover the script receiving SIGTERM or INT while the collectors
  run. State whether it must.
- The diagram is present and fits.
- Lint warning and criterion 10 "No INVARIANTS.md regressions" are acceptable.
- Docs sweep: grep over `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md` at
  origin/main found no other statement that retro gathers inline or records `HEAD`. The stale statements
  are `agents/retro.md` Gather and Window, `pipelines/retro.md` step 4, `docs/guide.md` line 138, and
  `scripts/allow.sh` header line 7-9. All are in Scope. `commands/manage.md` 979 and 985 read
  `retro.lastRun` and stay valid only if gap 1 is fixed by keeping that field.

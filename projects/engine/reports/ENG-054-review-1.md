# ENG-054 review 1

- Branch: eng-054-auto-merge-callers-not-auto-merged-line, tip df1eec093fa576c44a871f112a656c4d28e8b86f
- Base: origin/main b1028c1 (ENG-053 integrated)
- Diff: `CHANGELOG.md`, `commands/manage.md` (prose only)

## Verdict: NEEDS_SPEC

One spec gap (single-session drive handoffs) needs a ticket decision. The branch also has two blocking
findings the implementer can fix now with the text below. Apply them in the same rework as the re-spec.

## Blocking findings

1. `commands/manage.md:1180-1181` (babysit On GREEN), with `:1112` (Decline line) - contract / invariant
   (Rules agree across agents) (text) - The new babysit sentence "merge the PR if it qualifies under
   Auto-merge, or log its decline per Auto-merge (Decline line) if it does not" has no
   `maxMergeRisk` guard, and neither does Decline line's "every caller logs a PR that does not
   qualify". With `autoMerge.maxMergeRisk` empty, no PR qualifies, so every babysit GREEN now logs a
   `needs-you: #<n> not auto-merged:` line. No class fits that case (`risk` is "merge risk above
   `maxMergeRisk`"). It shows under Needs you, and in a drive with `questionBoard` true it is filed as
   a handoff item for every PR. That is the template default (`templates/REPO.md:57` `babysit: true`,
   `:75` `maxMergeRisk: ""`). It contradicts the open-PR pass (`manage.md:804-806`: with
   `maxMergeRisk` empty there is "no `needs-you: #<n> not auto-merged` line or handoff item") and Batch
   gate step 5, which only runs with `maxMergeRisk` set. The base babysit sentence ("Otherwise never
   merge or un-draft") told the caller to log nothing. Direction, verbatim:
   - line 1180: replace with
     "On GREEN, with `autoMerge.maxMergeRisk` set, merge the PR if it qualifies under Auto-merge, or log its decline per Auto-merge (Decline line) if it does not. Never merge or un-draft outside Auto-merge."
   - line 1112: replace "**Decline line**: every caller logs a PR that does not qualify as" with
     "**Decline line**: with `maxMergeRisk` set, every caller logs a PR that does not qualify as"
   Facts to keep: GREEN merges a qualifying PR; a decline is logged per Decline line; no merge or
   un-draft outside Auto-merge; the line form `needs-you: #<n> not auto-merged: <reason>`.

2. `commands/manage.md:262-263` (Final summary, "open" bullet) - contract (text) - "a PR reopened and
   declined after its `(closed)` line" is listed as open. Under the repeat rule (`:1133-1137`), a
   reopened PR declined again with the same class as its last pre-close decline logs no new line.
   Its latest decline line is then earlier than the `(closed)` line, and the "not open" bullet
   (`:258-261`) drops it. So the sentence claims a case is listed that the rules do not list. The
   ticket's criterion speaks of the latest decline *line*, not the decline event. Direction, verbatim:
   replace "a PR reopened and declined after its `(closed)` line" with
   "a reopened PR whose latest decline line is later than its `(closed)` line"
   Facts to keep: rows still `in_review` or `awaiting_merge` are listed; a PR closed unmerged with no
   such line is listed; `checkpoint.json` `openPRs` decides neither way.

## Spec gaps (NEEDS_SPEC)

1. Handoffs in a single-session `drive` (`commands/manage.md:786-788`; ticket Scope "(respec 3)
   Handoffs" and scenario 6). The ticket and the diff say a decline is filed "only in the pass that
   logs its `not auto-merged:` line". Handoff filing happens only at Final summary step 4 (`:234`).
   In a single-session `drive`, Final summary runs once, after the terminal pass (`:730`, `:761`), and
   every pass writes the same run log. So a Batch gate or babysit decline logged in pass 1 of a
   multi-pass session is never filed: its pass never runs a Final summary, and the last pass did not
   log it. The base filed it, because it filed everything under Needs you. The sentence's second
   clause excludes only lines that "an earlier log holds", which suggests the intended unit is the
   run log or session. That reading contradicts the first clause, and also scenario 6's "a PR
   declined in an earlier pass ... files no `kind=handoff` item" when that earlier pass is in the same
   session. For `drive once` and `drive-loop.sh`, pass, session, and log coincide, so they are fine.
   Ticket author (re-spec) must decide: is a decline filed when the current run log (this session)
   holds its line, whichever pass logged it? Suggested rule: "filed only when the session's run log
   holds its `not auto-merged:` line; not for a decline listed from a line an earlier log holds". The
   CHANGELOG entry's "a drive files a handoff item only in the pass that logs the line" follows
   whatever is decided.
2. (Same re-spec; decide it or accept it explicitly.) A reopened PR. Suppose a PR was declined, then
   closed with a `resolved: PR #<n> <file> (closed)` line, then reopened and declined again with the
   same class. The repeat rule logs no line, so the Final summary never lists it while it is open.
   Options: a later `resolved: ... (merged|closed)` line for the PR counts as "none exists" in the
   repeat rule, or accept the gap (it is rare: `resolved:` lines exist only for PRs that had a
   stale-body file). Blocking finding 2 fixes only the sentence that currently claims otherwise.

## Acceptance criteria

- Scenario 1 (Batch gate, requireChecks, pending): pass. Step 5 (`:1023-1024`) points at Decline line,
  the gate bullet (`:1102`) and Decline line (`:1113-1115`) make the line never open, and the open-PR
  pass step 3 (`:819-820`) re-checks.
- Scenario 2 (babysit risk, push, same class): pass with `maxMergeRisk` set. Babysit logs the form
  (`:1180`), class `risk` (`:1122`), and the repeat rule ignores the head SHA (`:1133-1134`). No new
  line means no handoff (`:786`). See blocking finding 1 for the `maxMergeRisk`-empty case.
- Scenario 3 (pending -> failed -> pending): pass. The `checks-pending` and `checks-failed` classes
  ignore the bound, and the Final summary lists only the latest line (`:254-257`).
- Scenario 5 (still open): pass for the cases the criterion states (`integrated` wins; decline line
  later or earlier than `(closed)`; no `openPRs` entry). See blocking finding 2 and spec gap 2.
- Scenario 6 (handoffs): pass for `drive once` and `drive-loop.sh` passes; unverified for a
  single-session multi-pass `drive` (spec gap 1).
- Scenario 4 (still blocks): pass (`:1115-1116`, `:1101-1102`).
- Stated once under Auto-merge, callers refer to it: pass. Batch gate, babysit, open-PR pass steps 3
  and 5, Handoffs, and Final summary all point at Decline line. No caller states another form.
- Implementer's base/changed prose record: pass. The quotes match base b1028c1 (checked step 3,
  step 5, babysit, and Handoffs lines at the base), and the changed prose is quoted per scenario.
- Doc search: pass. I re-ran the search on agents/, pipelines/, references/, templates/, and docs/.
  Only `templates/REPO.md:81` (chore budget, waiting PRs) and `pipelines/retro.md:12` (open-PR pass
  merges qualifying PRs) relate to this change, and both stay true.
- CHANGELOG entry: pass. It needs an edit if spec gap 1 changes the Handoffs wording.
- No INVARIANTS.md regressions: fail. "Rules agree across agents" is broken by finding 1 (see
  below).

## Invariants

- Merging stays gated: holds. The diff adds no merge or un-draft path. Decline lines stop blocking,
  but every consideration re-checks every Auto-merge condition, and human-stops and open stale-body
  lines still block (`:1115-1116`).
- Rules agree across agents: does not hold until finding 1 is fixed. The babysit caller logs a
  decline with `maxMergeRisk` empty, and the open-PR pass says no such line is logged. Every other
  statement agrees.
- Plugin paths stay portable: holds; no new paths.
- State upgrades: not touched. A run-log line form is not a REPO.md field or state file format, and
  old free-form lines are handled by "class cannot be read counts as a different class".

## Spec checklist

- Key surfaces: no change. Scope: nothing out of scope (ENG-055/056, checks-evidence.sh, the
  stale-body rules are untouched). No invented constants. Names: class labels state the cause.
- Engine invariants items: see Invariants. No new `gh pr` call.

## Linter

`commands.lint`: exit 0, no output. `git diff --check`: clean.

## Bot reconciliation

No `reviewBot` block in REPO.md; section skipped.

## Non-blocking notes

- `:1129` `checks-pending` cites "`ci-wait.sh` ... exit 124". `ci-wait.sh` has no bound of its own
  (`gh pr checks --watch`); it exits 124 only under a caller's `timeout`, as in
  `checks-evidence.sh:55`. Auto-merge states no bound for Batch gate's checks wait, so the
  Batch-gate pending decline in scenario 1 depends on the manager choosing one. This is pre-existing,
  and the ticket names "checks still pending at the bound".
- `:788` was not re-wrapped after the insertion (the line is about 150 columns). The file already has
  about 70 long lines, so this is cosmetic.
- The `gate` class also covers an open stale-body `needs-you:` line, so `stale-body` is reached only
  while the file exists before its line is logged. This is deterministic and matches the ticket's
  ordering, but the label rarely appears.

## Coverage

Read in full: the diff; manage.md Run log, Final summary, Graph chore budget, Mode: drive (Handoffs,
Open-PR pass), Stale PR body (open rule, resolved forms), Auto-merge, babysit; `scripts/checks-evidence.sh`;
`scripts/ci-wait.sh` header; `templates/REPO.md` defaults. Grepped agents/, pipelines/, references/,
templates/, docs/guide.md. REVIEW.md: none in the repo. REPO.md Review checklist: Every diff and
Engine prompts applied; the Engine prompts headless-drive check is what found spec gap 1. No UI;
`commands.preview` is empty, so no inspection ran. LSP not used (prose diff).

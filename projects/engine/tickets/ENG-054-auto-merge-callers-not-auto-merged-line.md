# ENG-054: Every Auto-merge caller logs a declined PR as a `not auto-merged:` line

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: standard
- **Risk**: high
- **Invariants**: Merging stays gated; Rules agree across agents
- **Unverified assumptions**: none
- **LOC estimate**: 30 (prose in commands/manage.md Auto-merge, Batch gate step 5, Mode: babysit, Mode: drive Handoffs, open-PR pass, Final summary; no code)
- **Depends on**: ENG-053
- **On merge**: none
- **Source**: BACKLOG.md item "callers other than the open-PR pass ... not auto-merged: <reason>" (found by ENG-049 review 2)

## Context

The fix is prose only: manage.md is a prompt, and no script, migration, or code a test can run changes.
manage.md Auto-merge lists three callers (Batch gate step 5, babysit GREEN, the open-PR pass) and says a
PR that does not qualify is listed under Needs you with the reason, with no line form. Only the open-PR
pass (Mode: `drive`, step 5) fixes the form `needs-you: #<n> not auto-merged: <reason>`, and its step 3
says such a line is never open. The other two callers log free-form (for example `needs-you: #69 ... not
merged (requireChecks)`). Auto-merge's qualification rule says a PR qualifies only when "no human-stop or
`needs-you:` line is open on it", and the open rule (Stale PR body, Batch gate) closes only stale-body
lines. A free-form decline line from Batch gate or babysit therefore reads as an open stop that nothing
closes, so the open-PR pass never re-checks and merges that PR (it fails safe, but the PR waits on the
owner for a reason that may be gone, such as checks that were pending and are now green). The existing
gates did not catch it because the open-PR pass's tests and review covered only the pass's own step 5 line.

The Final summary builds Needs you from every run log of the session, and states a listing rule only for
stale-body lines. Once decline lines are never open, nothing says whether an earlier decline line is
still listed, so a PR re-declined in each pass, or merged since, could appear several times or after it
is gone.

ENG-053 (Depends on) rewrites the same sentences first: after it, Auto-merge says a PR that does not
qualify keeps its current state (a draft stays a draft, a ready PR stays ready) and is listed under Needs
you with the reason, and open-PR pass step 5 states the same keep-its-state rule. This ticket adds the
line form and its rules on top of that wording and keeps ENG-053's state rule as it is.

## Scope

- `commands/manage.md` Auto-merge, the declined-PR sentence as ENG-053 leaves it (keeps its current
  state, listed under Needs you with the reason): keep the state rule and add, once, for all three
  callers:
  - (respec 4) with `autoMerge.maxMergeRisk` set, the decline is logged as
    `needs-you: #<n> not auto-merged: <reason>`. With it empty, no PR qualifies and no caller logs a
    decline line or files a handoff item for one, as the open-PR pass already states for itself;
    babysit On GREEN, which runs whatever `maxMergeRisk` holds, then merges nothing and logs no
    decline, as at the base. The guard sits in this rule and in babysit's On GREEN sentence;
  - such a line is never open: it records the decision at that moment, no caller reads it as a
    human-stop or an open `needs-you:` line, and every later Auto-merge consideration re-checks the
    conditions. This resolves the backlog's "is it ever open" question as "never"; it is the existing
    open-PR pass behavior made the rule for every caller;
  - reason class: every `<reason>` names one cause class first, then any detail (for the open-PR pass,
    the `scripts/checks-evidence.sh` output line). The rule names the classes; the implementer picks
    their labels. They are, one per unmet Auto-merge condition or checks-evidence outcome: merge risk
    above `maxMergeRisk`; a gate not passed, or a human-stop or open `needs-you:` line on it; a
    stale-body file exists; a PR below it in the stack is unmerged; checks still pending at the bound;
    a check failed or missing or the check call errored (any non-zero `ci-wait.sh` exit other than the
    pending bound, whatever the code); no logged babysit GREEN at the current head with `babysit`
    false; no current head (the PR view failed). When several conditions fail, the reason names the
    first in the Auto-merge list order, so the class is deterministic;
  - repeat rule: two decline reasons are the same when their class is the same; the head SHA, a
    duration or bound, an exit code, and the wording of the detail are ignored, so a push alone is
    not a new reason. A caller logs a new decline line for a PR only when the latest decline line for
    that PR in any run log of the project (`$PROJECT_DIR/reports/run-*.md`; latest as "later" is
    defined in the open rule, Stale PR body) has a different class, or none exists; a decline line
    whose class cannot be read (one logged before this change) counts as a different class.
    (respec 4) A `resolved: PR #<n> <file> (merged)` or `(closed)` line for that PR later than its
    latest decline line counts as none existing, so a PR closed and reopened logs a new decline line
    on its first decline after the reopen even when the class is unchanged, and the Final summary
    lists it. Whether a decline becomes a handoff item is decided by the Handoffs rule below, not here.
- (respec 3) `commands/manage.md` Mode: `drive`, Handoffs: its "everything under Needs you that the
  board does not already carry is filed" sentence lists no decline, and read alone it files every decline
  the Final summary lists. State there, once, that in a drive pass with `questionBoard` true a decline
  is filed as a `kind=handoff` item only when the session's own run log holds its `not auto-merged:`
  line, whichever pass of the session logged it, and not for a decline listed under Needs you only
  from a line an earlier session's run log holds; "everything under Needs you" excludes that case.
  (respec 4) The unit is the session's run log because handoff filing happens only at Final summary
  step 4: a single-session `drive` runs it once, after its terminal pass, and all its passes write one
  log, so a decline logged in its first pass is filed at its end. For `drive once` and each
  `drive-loop.sh` pass, pass, session, and log coincide. The existing skip (an
  item `$B list` already shows open for the same action) and the delete-on-answer rule stay as they
  are.
- `commands/manage.md` Final summary, Needs you item: state the listing rule for decline lines, next to
  the existing stale-body sentence: for each PR, only its latest decline line (across every run log of
  the project) is listed, once, and only while the PR is still open. The base sentence that lists
  stale-body lines only while open stays. The rule states the records that decide "still open", read
  after the session's last reconcile, with no new `gh` call:
  - (respec 3) the PR is not open when its task row is `integrated` (merged, per `run` step 0 Merges),
    or when a run log of the project holds, later than its latest decline line, a
    `resolved: PR #<n> <file> (merged)` or `resolved: PR #<n> <file> (closed)` line for that PR (the
    form Stale PR body, Batch gate, fixes). These are the only run-log line forms at the base that
    record a PR merged or closed: Auto-merge's "Log each merge" and the reconcile's status changes
    have no fixed form and do not count, and a merge is covered by the `integrated` row;
  - otherwise it is open, including a PR whose row is still `in_review` or `awaiting_merge`;
    `checkpoint.json` `openPRs` decides neither way (an open PR may have no entry: the open-PR pass
    reads `""` when none);
  - on disagreement, the later record wins (order as "later" in the open rule), except that an
    `integrated` row always wins, since a merge is final: (respec 4) a reopened PR whose latest decline line is
    later than its `(closed)` line is listed, and a merge or close record later than the latest
    decline line is not. Under the repeat rule's reopen clause, a reopened PR declined again always
    has such a later line; no sentence may claim a listed case these rules do not produce;
  - a PR closed unmerged with no such record and a row still `in_review` or `awaiting_merge` stays
    listed; the owner acts on that row anyway.
- `commands/manage.md` Batch gate step 5 and Mode: `babysit` (On GREEN): each points at the Auto-merge
  rule for the decline line instead of leaving the form unstated. (respec 4) Babysit's On GREEN
  sentence considers Auto-merge only with `maxMergeRisk` set and keeps the base rule that nothing is
  merged or un-drafted outside Auto-merge.
- `commands/manage.md` open-PR pass steps 3 and 5 (step 5 as ENG-053 leaves it): remove any restatement
  that now duplicates the Auto-merge rule (the line form, never-open) so each fact is stated once; step 5
  keeps the pass-specific handoff and `milestone close` behavior, and step 3 may point at the Auto-merge
  rule.
- Keep every other `needs-you:` line unchanged in effect: a human-stop, a stale-body line open per the
  open rule, and an owner-decision line still block Auto-merge for that PR. Only the `not auto-merged:`
  form is exempt.
- Other statements that become untrue: search `commands/`, `pipelines/`, `agents/`, `references/`, and
  `templates/` for "does not qualify", "stays draft", and `needs-you:`, read each hit that relates to
  Auto-merge or Needs you, and fix any that describes a free-form decline line or calls a decline an open
  stop. Scope names the statements; the implementer writes the replacements. (At the base, the chore
  budget's "does not qualify for Auto-merge" in Graph rules describes a waiting PR, not a decline line,
  and needs no change.)
- `CHANGELOG.md` `## Unreleased`: add the change; (respec 4) any statement of when a decline becomes a
  handoff item names the session's run log as the unit, matching Handoffs, and any statement of when a
  decline line is logged says it needs `maxMergeRisk` set.

**Out of scope:** the `maxMergeRisk`-empty cost of the open-PR pass's `ci-wait.sh` (ENG-055),
`--match-head-commit` on `gh pr merge` (ENG-056), and the `allow.sh` upgrade check (separate BACKLOG
items); ENG-053's keep-its-state rule; any change to `scripts/checks-evidence.sh`; the stale-body open
rule and once-per-file rule.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Prose-only scenario 1: Batch gate step 5 declines a PR because `requireChecks` is true and its checks are pending. Base prose gives no line form, so the free-form line it logs is an open `needs-you:` line that blocks a later open-PR pass. Corrected prose states the line is `needs-you: #<n> not auto-merged: <reason>` and that a later open-PR pass does not treat it as open, so it re-checks the conditions and merges the PR when they now hold.
- [ ] (respec 4) Prose-only scenario 2: with `maxMergeRisk` set, babysit GREEN declines a PR whose merge risk is above `maxMergeRisk`; the owner then pushes a commit (new head SHA) without changing the risk, and a later open-PR pass, with `questionBoard` true, declines it again for the same risk. Corrected prose has babysit log the `not auto-merged:` form naming the risk class; the later pass re-checks without treating the earlier line as a stop, logs no new line and files no new handoff item, because the class is the same and the head SHA is ignored. Base prose gives babysit no line form and no repeat rule or reason comparison.
- [ ] (respec 2) Prose-only scenario 3: a PR is declined in one pass with checks pending at the bound and in a later pass, in another run log, with `ci-wait.sh` exiting non-zero for a failed check; in a third pass it is declined pending again at a new head with a different bound. Corrected prose has the second pass log a new line (class changed), the third log a new line (class changed back), and the Final summary list the PR once under Needs you with the pending reason only. Two pending declines at different heads or bounds count as the same class. Base prose states no class comparison and no listing rule for decline lines.
- [ ] (respec 4) Prose-only scenario 5 (still open): a PR's row is `integrated` after the session's reconcile while no run log holds a `resolved:` line for it: the Final summary lists no decline item for it. A PR whose latest decline line is later than a `resolved: PR #<n> <file> (closed)` line for it, with its row `in_review`, is listed; the same PR with the `(closed)` line later than its latest decline line is not. A PR with no `openPRs` entry and its row `in_review` is listed. A PR declined, then closed with a `(closed)` line, then reopened and declined again with the same class as before: corrected prose logs a new decline line (the later `resolved:` line counts as no prior decline) and the Final summary lists it. Base prose names no record for "still open" and no repeat rule.
- [ ] (respec 4) Prose-only scenario 6 (handoffs), `questionBoard` true: (i) a `drive once` session declines a PR that an earlier session's run log already declined with the same class, so it logs no line, and its Final summary lists the earlier decline under Needs you: corrected prose files no `kind=handoff` item for it; a later session in which the class changes logs a new line and files one item (unless `$B list` already shows one open for the same action). (ii) A single-session `drive` whose first pass logs a decline line and whose third pass is terminal: corrected prose files one handoff item for that decline at the session's Final summary. Base Handoffs prose files everything under Needs you the board does not carry, so in (i) it would file the re-listed decline.
- [ ] (respec 4) With `autoMerge.maxMergeRisk` empty, no caller logs a `not auto-merged:` line or files a handoff item for a decline: babysit GREEN merges nothing and logs no decline, agreeing with the open-PR pass's statement for itself. The implementer's report quotes the Auto-merge and babysit On GREEN sentences that state this.
- [ ] Prose-only scenario 4 (still blocks): a PR with an open stale-body `needs-you:` line, or an open human-stop, is not merged by any caller even when a `not auto-merged:` line also exists for it. Corrected prose keeps these blocking.
- [ ] (respec 2) manage.md states the `not auto-merged:` form, its never-open rule, its reason classes, and its repeat rule once, under Auto-merge, alongside ENG-053's keep-its-state rule; every caller section refers to it; no caller section describes a different decline line form.
- [ ] The implementer's report quotes the base prose (file and base SHA, the base being `origin/main` with ENG-053 integrated) and the changed prose for each scenario above; a missing or non-discriminating record is a `test` finding.
- [ ] (respec 1) No doc under `commands/`, `pipelines/`, `agents/`, `references/`, or `templates/` describes a PR's own decline line as an open stop that blocks a later Auto-merge, nor a free-form decline line. Verified by searching those paths for "does not qualify", "stays draft", and `needs-you:` and reading each hit; the report names the hits it judged related to Auto-merge, with no match count.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry for the change.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-16

- Underspecified: the ticket ignored ENG-053, which rewrites the same Auto-merge and step 5 sentences; it gave no Final summary listing rule or repeat-decline rule for decline lines; the doc-search criterion named no terms.
- Changed: `Depends on: ENG-053` and Scope builds on its wording; Scope adds the repeat rule (new line only on a changed reason) and the Final summary rule (latest decline, once per PR, only while the PR is open); scenario 2 rewritten, scenario 3 added for the summary; the search criterion names its terms and is checked by reading each hit.
- No branch work exists yet; nothing to keep or discard.

## Re-spec 2 - 2026-11-16

- Underspecified: the repeat rule's "same reason" had no definition, so a head SHA or bound in the checks-evidence line made every re-check a new reason; the Final summary's "still open" named no record and no tie-break; a repeat re-check's handoff item was unstated.
- Changed: Scope names the decline cause classes and compares reasons by class only (SHA, duration, exit code, wording ignored), says a repeat files no handoff item, and states the records that decide "still open" (`integrated` row, later merge/close/resolved line; not `openPRs`) with later-record-wins and `integrated` always winning; scenarios 2 and 3 rewritten, scenario 5 added.
- No branch work exists yet; nothing to keep or discard.

## Re-spec 3 - 2026-11-16

- Underspecified: the repeat rule said a repeat files no handoff item, but Handoffs (Mode: `drive`) files everything under Needs you, which the Final summary fills with the latest decline every pass, and Scope did not edit Handoffs; "still open" named a merge or reconcile line that has no fixed form at the base.
- Changed: Scope adds a Handoffs edit (a decline is filed only in the pass that logs its line, not when re-listed from an earlier log) and scenario 6 covers it; "still open" now names only the `integrated` row and the `resolved: PR #<n> <file> (merged|closed)` forms, and scenario 5 uses them.
- No branch work exists yet; nothing to keep or discard.

## Re-spec 4 - 2026-11-16

- Underspecified: the decline-line rule had no `maxMergeRisk` guard, so babysit GREEN would log a decline for every PR at the template default; the Handoffs unit "the pass that logs the line" dropped a first-pass decline in a single-session `drive`, whose Final summary runs once; a closed-then-reopened PR declined with the same class logged no line and was never listed.
- Changed: decline lines need `maxMergeRisk` set (Auto-merge rule and babysit On GREEN) with a new criterion; Handoffs files a decline when the session's run log holds its line, and scenario 6 and the CHANGELOG rule follow; a later `resolved: ... (merged|closed)` line counts as no prior decline in the repeat rule, and the Final summary wording names the latest decline line, with scenario 5 extended.
- Branch work at df1eec0 stands (Decline line, classes, repeat rule, Final summary listing, caller pointers, doc search); the rework adds the guard, the Handoffs unit, the reopen clause, the "open" bullet wording, and the CHANGELOG wording.

## Rework 1 - 2026-11-16 (review)

Branch tip review bounced: df1eec093fa576c44a871f112a656c4d28e8b86f. No earlier gate had passed it (spec-gate passed the ticket, not the branch).

Findings (see reports/ENG-054-review-1.md):
- `commands/manage.md` Decline line and babysit On GREEN log a decline when `maxMergeRisk` is empty; the open-PR pass says they do not.
- Final summary "open" bullet claims a reopened-and-redeclined PR is listed, which the repeat rule did not produce.
- Handoffs "only in the pass that logs its line" misses a decline logged in an earlier pass of a single-session `drive`.

Required fixes:
- [x] Add "with `autoMerge.maxMergeRisk` set" to the Decline line rule and to the babysit On GREEN sentence, per Scope (re-spec 4).
- [x] Reword the Final summary "open" bullet to "a reopened PR whose latest decline line is later than its `(closed)` line".
- [x] Make Handoffs file a decline when the session's own run log holds its line (not one only in an earlier session's log); update the CHANGELOG entry to the same unit.
- [x] Add the repeat-rule clause: a `resolved: PR #<n> <file> (merged|closed)` line later than the PR's latest decline line counts as no prior decline.
- [x] Scenarios 2, 5, 6 per the corrected Acceptance criteria (rework 1).

## Rework 2 - 2026-11-16 (review, text)

Review 2 bounced tip 5c35a1b9c55b07a696db7d865bdb0a20a21b4254 (see reports/ENG-054-review-2.md). Every other criterion passed there.

Findings:
- `commands/manage.md` Handoffs (about lines 790-791): "Filing happens only at Final summary step 4" contradicts the same paragraph, which files a required-upgrade handoff at once. (text)
- `CHANGELOG.md` (about lines 10-12): the entry omits the "PR has no earlier decline line" case that manage.md's repeat rule includes. (text)

Required fixes:
- [x] In Handoffs, replace the opening words "Filing happens only at Final summary step 4" with "A decline is filed only at Final summary step 4", keeping the rest of the sentence.
- [x] In the CHANGELOG entry, replace the condition with: "and only when the PR has no earlier decline line, its class differs from the PR's latest decline line, or a later `resolved: ... (merged|closed)` line follows that line;"

# ENG-054 review 2

- Branch: eng-054-auto-merge-callers-not-auto-merged-line, tip 5c35a1b9c55b07a696db7d865bdb0a20a21b4254
- Base: origin/main b1028c1 (ENG-053 integrated)
- Mode: full review (review-1 bounced df1eec0). Diff `origin/main...HEAD`: `CHANGELOG.md`, `commands/manage.md` (prose only)

## Verdict: REQUEST CHANGES

All five Rework 1 required fixes landed as written. The re-spec 4 rules (the `maxMergeRisk` guard,
the session run log as the handoff unit, the reopen clause) are in place and agree with each other.
Two text-only findings remain. Each is a sentence the diff adds that other prose contradicts.

## Blocking findings

1. `commands/manage.md:790-791` (Mode: `drive`, Handoffs) - contract / invariant (Rules agree across
   agents) (text) - The new sentence "Filing happens only at Final summary step 4, so a single-session
   `drive` files a decline its first pass logged at the session's end." states a general rule that
   the same paragraph contradicts. Lines 781-782 file a required upgrade found while loading state
   "at once before the pass stops", not at Final summary step 4. The implementer's Doc claims entry
   notes this exception but treats it as out of scope because it is not a decline. The sentence does
   not limit itself to declines, though, so a reader can apply it to the upgrade item and defer that
   item. Direction, verbatim: replace
   "Filing happens only at Final summary step 4, so a single-session `drive` files a decline its first pass logged at the session's end."
   with
   "A decline is filed only at Final summary step 4, so a single-session `drive` files a decline its first pass logged at the session's end."
   Facts to keep: filing happens at Final summary step 4; a single-session `drive` files a decline
   from its first pass at the session's end.

2. `CHANGELOG.md:10-12` - contract (text) - "A decline line is logged only with
   `autoMerge.maxMergeRisk` set, and only when the class differs from the PR's latest decline line or
   a later `resolved: ... (merged|closed)` line follows that line" leaves out the case where no decline
   line exists. The manage.md repeat rule (`commands/manage.md:1139-1141`) logs a line when the latest
   decline line "has a different class, or none exists". Read strictly, the CHANGELOG's "only when"
   means a PR's first decline is never logged. Direction, verbatim: replace
   "and only when the class differs from the PR's latest decline line or a later `resolved: ... (merged|closed)` line follows that line;"
   with
   "and only when the PR has no earlier decline line, its class differs from the PR's latest decline line, or a later `resolved: ... (merged|closed)` line follows that line;"
   (re-wrap to the file's 100 columns). Facts to keep: a line needs `maxMergeRisk` set; a line is logged
   when the class differs; a line is logged when a later `resolved: ... (merged|closed)` line follows.

## Spec gaps (NEEDS_SPEC)

None.

## Rework 1 required fixes (verified in `git diff df1eec0..HEAD`)

- maxMergeRisk guard: landed. Decline line (`:1115-1117`) begins "with `maxMergeRisk` set" and adds
  "With it empty, no PR qualifies, and no caller logs a decline line or files a handoff item for one."
  Babysit On GREEN (`:1187-1188`) is the review-1 text verbatim.
- Final summary "open" bullet (`:262-264`): reads "a reopened PR whose latest decline line is later
  than its `(closed)` line", verbatim.
- Handoffs (`:787-791`) uses the session's own run log as the unit. CHANGELOG follows.
- Repeat-rule reopen clause (`:1142-1144`): present.
- Scenario records 2, 5, and 6 are in implementer-2. I checked the base quotes for babysit and
  Handoffs against b1028c1 (`:1139`, `:767`), and they match.

## Acceptance criteria

- Scenario 1 (Batch gate, requireChecks, pending): pass. Step 5 (`:1026-1027`) logs per Decline
  line. The gate condition (`:1104-1106`) and Decline line (`:1117-1119`) make the line never open,
  and open-PR pass step 3 (`:822-823`) re-checks the conditions.
- Scenario 2 (babysit risk, then a push, same class): pass. Babysit logs the decline (`:1187`) with
  class `risk` (`:1125`). The repeat rule ignores the head SHA (`:1137-1138`), so no new line is
  logged. The session's log does not hold the line, so no handoff is filed (`:787-790`).
- Scenario 3 (pending, then failed, then pending): pass. The classes `checks-pending` and
  `checks-failed` ignore the bound and exit code. The Final summary lists only the latest line
  (`:254-257`).
- Scenario 5 (still open): pass.
  - An `integrated` row wins (`:258`).
  - A decline line later than `(closed)` is listed; a `(closed)` line later than the decline is not
    listed (`:258-264`).
  - A PR with no `openPRs` entry is listed (`:265`).
  - A PR that is reopened and declined with the same class logs a line (`:1142-1144`), and that line
    is listed.
- Scenario 6 (handoffs): pass for (i) and (ii) (`:787-791`). Blocking finding 1 concerns the wording
  of the added sentence, not the outcome for declines.
- maxMergeRisk empty: pass. Decline line (`:1116-1117`), babysit (`:1187`), Batch gate step 5
  (`:1026`, runs only when set), and the open-PR pass (`:807-809`) agree. The implementer's report
  quotes the sentences.
- Scenario 4 (still blocks): pass (`:1104-1106`, `:1119-1120`).
- Rule stated once under Auto-merge, with callers pointing at it: pass. Batch gate, babysit, open-PR
  pass steps 3 and 5, Handoffs, and the Final summary all refer to Decline line. No caller states
  another line form.
- Base and changed prose record: pass. Base SHA b1028c1 is quoted, the quotes match, and each
  scenario discriminates.
- Doc search: pass. I re-ran "does not qualify", "stays draft", `needs-you:`, "not auto-merged", and
  "decline" over commands, agents, pipelines, references, templates, and docs. Related hits outside
  the edited sections:
  - `manage.md:445` (chore budget) describes waiting PRs and stays true.
  - `templates/REPO.md:81` stays true.
  - `pipelines/retro.md:12` stays true.
  - `agents/retro.md:32` uses "declined" for PR review comments and is unrelated.
- CHANGELOG entry: present. Fail until blocking finding 2 is fixed.
- No INVARIANTS.md regressions: fail on "Rules agree across agents" until blocking finding 1 is
  fixed (a self-contradiction inside Handoffs). Every other invariant holds; see below.

## Invariants

- Merging stays gated: holds. No new `gh pr ready` or `gh pr merge` path. Babysit still says "Never
  merge or un-draft outside Auto-merge", and the guard only narrows when Auto-merge is considered.
- Rules agree across agents: holds for every decline rule. Babysit, Batch gate, the open-PR pass, and
  Decline line agree on the `maxMergeRisk`-empty case. Handoffs and CHANGELOG agree on the session
  log unit. The Final summary "open" bullet agrees with the repeat rule. Exception: blocking finding 1.
- Plugin paths stay portable: holds; the diff adds no paths.
- State upgrades are never skipped: not touched. A run-log line form is not a REPO.md field or a state
  file format. Old free-form lines are covered by "class cannot be read counts as a different class".
- No owner answer is lost: not touched.

## Spec checklist

- Key surfaces: unchanged.
- Out of scope: nothing out of scope is implemented. ENG-055 and ENG-056, `checks-evidence.sh`, and
  the stale-body open and once-per-file rules are untouched.
- Open questions: none answered with an invented constant.
- Naming: the class labels state their causes, and every label maps to a condition or an exit code
  (checked against `scripts/checks-evidence.sh:14-18,33-60`).
- Engine invariants items: see Invariants. No new gh merge or ready call.

## Linter

`commands.lint` exited 0 with no output. `git diff --check origin/main...HEAD` is clean.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- `manage.md:791-792`: the implementer joined "open for the same action. On an answer, or once its
  condition clears (...), delete it." into one line of about 130 columns. `manage.md:264-265`: the
  `checkpoint.json` `openPRs` sentence starts on its own continuation line inside the "open" bullet,
  but it applies to both bullets. Both are cosmetic; consider re-wrapping when applying finding 1.
- Decline line says "every caller logs a PR that does not qualify", and the repeat rule then limits
  when a line is logged. Together they read correctly. A short "subject to the repeat rule below"
  would remove the momentary tension. Not required.
- The Final summary judges "open" "after the session's last reconcile". A standalone `babysit <PR>`
  session runs no reconcile. This is the ticket's wording and is harmless, since only recorded state
  is read.
- In Handoffs case (i), suppose the earlier session that logged the decline was not a drive with
  `questionBoard` true (an interactive `run`, say). Then that decline is never filed on the board, and
  later drive sessions only re-list it in the log summary. The ticket chose this unit. Raise it in the
  backlog if the owner wants board coverage for it.
- Carried over from review 1: the `checks-pending` class for Batch gate depends on a wait bound that
  Auto-merge does not state. This is pre-existing.

## Coverage

Files read in full:
- the diff (`origin/main...HEAD` and the delta `df1eec0..HEAD`)
- manage.md: Run log, Final summary, Graph chore budget, Mode: `drive` (Handoffs, Open-PR pass),
  Stale PR body (open rule, `resolved:` forms, once-per-file), Auto-merge, Mode: `babysit`
- `scripts/checks-evidence.sh` (header and output lines)
- `agents/babysitter.md` GREEN lines

Grepped agents/, pipelines/, references/, templates/, docs/, and scripts/ for Auto-merge and decline
wording.

- REVIEW.md: none in the repo.
- REPO.md Review checklist: applied Every diff (no REPO.md field change, so no migration needed;
  CHANGELOG entry present; no plugin paths) and Engine prompts (each step traced to the manager; works
  headless). The Scripts, Bot, and Hook sections were not touched.
- UI inspection: none. There is no UI, and `commands.preview` is empty.
- LSP: not used (prose diff).

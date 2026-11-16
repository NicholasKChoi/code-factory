# ENG-049: Reconcile and auto-merge open standalone and docs PRs before a terminal retro pick

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: medium
- **Risk**: high
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: `gh pr ready <n>` on a PR that is already ready for review (an `awaiting_merge` row under `humanReviewSignal: undraft`) prints a notice and exits 0 rather than failing, so the unchanged Auto-merge sequence (`gh pr ready`, then `gh pr merge`) still reaches the merge (gh 2.45.0 here; source not read at a pinned version); `gh pr merge --<method>` (with `--admin` when set) merges a standalone PR whose base branch moved since its checks ran, when GitHub reports no conflict; `gh pr checks <n> --watch` (what `scripts/ci-wait.sh` runs) reports the checks of the PR's current head commit, so an exit 0 is evidence for that head; `gh pr view <n> --json headRefOid` returns the SHA of the PR's head commit on GitHub as of the call, including commits pushed outside the factory (the same call manage.md already relies on in `run` step 0 and agents/babysitter.md); `gh pr checks --watch` exits non-zero while it is killed at the bound or when a check fails or is still pending, never 0 for a head whose checks have not all passed (the acceptance tests stub `gh`, so only the exit-code contract of `scripts/ci-wait.sh` is exercised); `gh pr view <n> --json headRefOid --jq .headRefOid` prints the bare lowercase hex SHA on one line (the acceptance stub prints it that way; `scripts/checks-evidence.sh` fails closed with exit 1 on anything else)
- **LOC estimate**: 110 (new `scripts/checks-evidence.sh`, about 40 lines; `scripts/allow.sh` rule and header; prose in commands/manage.md Mode: `drive`, `next` step 2, Backlog intake, Auto-merge; pipelines/retro.md Intake line; doc lines the sweep finds; CHANGELOG; tests excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #71; discovery/standalone-2026-11-15-4.md item 1

## Context

When a milestone's retro is due, `commands/manage.md` `next` step 2 picks `retro`, and in a drive that pick is terminal. A standalone or docs row that is `in_review` or `awaiting_merge` is not gate-eligible, so it never matches the earlier `run` pick, and "A pick other than `run` gets intake only, not `run`'s reconcile" (Backlog intake). Its open PR is then never reconciled, recorded as merged, or auto-merged, and the drive ends. Each later pass does the same until the owner runs the retro or calls `run` by name. The retro should hold back only the milestone pipeline, not open non-milestone PRs.

### Cause

`next` step 2 orders the picks by gate-eligible status only. Open-PR rows are neither gate-eligible nor a pick of their own, so both `retro` branches of step 2 (every criterion `done`, and "No graph row has `milestone=<id>`" with the previous milestone's retro due) win over the fallback `run`, and a terminal pick skips `run`'s step 0 reconcile and Auto-merge. Auto-merge today runs only from Batch gate step 5 (PRs that batch just opened) and from babysit GREEN, so nothing else reaches a PR opened in an earlier pass. No test covers it: `next` and `drive` pick logic is prose in a command prompt, and `tests/acceptance/test_drive_loop.py` covers only the loop script.

## Scope

Fix direction: the issue's second proposal. The retro stays the terminal pick and nothing new is picked ahead of it; the drive's terminal retro pass reconciles and auto-merges open standalone and docs PRs first. The issue asks only about `retro`, so only `retro` is covered (see Out of scope for `new milestone`). The pass this ticket defines is called the open-PR pass below; the implementer names it in manage.md.

- **Where it applies**: a `drive` pass (single-session `drive`, `drive once`, and so each `drive-loop.sh` pass) whose `next` step 2 pick is `retro` from either branch. An interactive `next` that picks `retro` is unchanged: it runs the retro in the session, and the owner's next `next` or `run` reconciles. State that limit where the rule is stated.
- **Trigger and candidates**: the open-PR pass runs only when at least one graph row with `milestone=none` is `in_review` or `awaiting_merge`. Those rows are the Auto-merge candidates; milestone rows are never candidates. `checkpoint.json` `openPRs` is only where a candidate's recorded head (`openPRs.<PR>.headSha`) is read, not a trigger. With no such row, the pass is as today: intake, then end on the terminal pick.
- **Steps, in order**, under the drive lock the terminal pick already holds:
  1. `run` step 0 reconcile (0.1 to 0.4) exactly as `run` does it, over every tracked PR. Recording a milestone PR's merge there is bookkeeping, as in any `run`: it starts no milestone stage and runs no gate.
  2. Auto-merge each candidate still open after reconcile, against the unchanged Auto-merge conditions, with the evidence read from what already records it: the tech-lead merge risk in the PR body; gates passed and human-stops from the row's status, the ticket, and the run logs; open `needs-you:` lines per the existing open rule, except that a `not auto-merged:` line (step 5) is never open: a later Auto-merge re-checks the conditions instead of reading it as a stop; the stale-body check point Auto-merge already includes; stack position (a standalone PR never stacks, so it bases on the base branch); and, with `requireChecks` true, the checks evidence decided by `scripts/checks-evidence.sh` (below). The pass runs that script once per candidate, in the foreground with the Bash tool timeout above the script's bound, and the checks condition holds only on its exit 0; any other exit means the PR does not qualify this pass, and a later pass checks it again. The decision lives in the script, not in prose, so an acceptance test pins it; manage.md states the call and what its exits mean, and no longer spells out the head comparison or a `timeout ... ci-wait.sh` command of its own. The rule the script applies: the current head is the PR's `headRefOid` from `gh pr view`, read in the call; the recorded head (`openPRs.<PR>.headSha`) is never taken as the current head, because a push made outside the factory leaves it stale. Evidence is either a logged babysit GREEN for that PR at the current head, when the current head equals the recorded head, or a bounded `ci-wait.sh` exit 0 in the call, only when `REPO.md` `babysit` is true. Launch no babysitter from the open-PR pass. With `requireChecks` false the pass does not call the script.
  3. Skip a candidate whose babysitting, started earlier in this same session, has not returned its verdict: babysit's own GREEN merges it under Auto-merge, so the open-PR pass does not race it. Log the skip.
  4. A candidate that merges is reconciled per `run` step 0 (Merges): its row turns `integrated`, its `openPRs` entry is removed, its `On merge` items are applied. No Rebases step follows, since no PR stacks on a standalone PR.
  5. A candidate that does not qualify stays as it is (a draft stays draft) and goes under Needs you with its reason, as Auto-merge already requires, logged in the fixed form `needs-you: #<n> not auto-merged: <reason>`. That form is not an open `needs-you:` line (step 2), so it never blocks the PR in a later pass. In a drive with `questionBoard` true it is a handoff only where Handoffs already says so.
  6. Backlog intake, once, after reconcile.
  7. The pick is not re-evaluated after reconcile, even if reconcile 0.1 added a row: the pass ends on `milestone close` with the same log line, final summary, and retro handoff as today.
- `commands/manage.md` Mode: `drive` table: the `retro` row covers both `next` step 2 `retro` branches (reword the pick cell, or add a row for the "No graph row has `milestone=<id>`" branch) so the table and step 2 agree, and its drive cell says the pass first runs the open-PR pass. The paragraph after the table states that `retro` is terminal only for the milestone pipeline: gate-eligible standalone, docs, and debug work still runs while a retro is pending (picked as `run` or `debug` before `retro`, as today), open standalone and docs PRs are reconciled and auto-merged by the open-PR pass, and the next milestone still does not start before the retro.
- `commands/manage.md` `next` step 2: at both `retro` branches, a pointer that in a drive the pick runs the open-PR pass (Mode: `drive`).
- `commands/manage.md` Backlog intake: "A pick other than `run` gets intake only, not `run`'s reconcile" names the drive's terminal `retro` as the exception, and the terminal-pick bullet of the intake placement list says that for the drive's terminal `retro` with candidates, intake runs after the reconcile, once. The `retro` entry of the "picked by `next`" bullet must not contradict that bullet for the drive case.
- `commands/manage.md` Auto-merge: its sources (today "the opened PRs" of Batch gate step 5 and babysit GREEN) name the open-PR pass as a third caller. The qualifying conditions, the merge sequence, the denied-permission handling, and the human-review and babysit rules do not change.
- `pipelines/retro.md` Intake line ("`next` picks `retro` at milestone close"): state that the retro blocks only the milestone pipeline and that in a drive with open standalone or docs PRs, those PRs are reconciled and auto-merged before the pass ends (the pass reconciles nothing extra when there are none).
- `REPO.md` `babysit` false keeps its meaning: manage.md Mode: `babysit` ("When `REPO.md` `babysit` is false, the factory never watches CI on its own") and the `templates/REPO.md` `babysit` comment ("false leaves CI on open PRs entirely to humans") stay true without edits, because the open-PR pass runs `ci-wait.sh` only when `babysit` is true.
- Babysit's exit-0 line in the run log names the PR and the SHA it is green at, so a later open-PR pass can match it against the PR's current head. Which SHA it logs is the implementer's call (the recorded head, or the `headRefOid` babysit reads); the open-PR pass's `headRefOid` comparison is what makes either safe.
- New `scripts/checks-evidence.sh`, small, shaped like `scripts/ci-wait.sh` and the `scripts/discovery.sh` exemplar (usage header listing arguments and exit codes, `set -euo pipefail` or `set -uo pipefail` as ci-wait.sh does). Arguments: `<host/owner/repo> <pr> <recorded-head> <project-dir> <babysit true|false> [bound-seconds]`; the bound defaults to the 5 minutes the branch's manage.md text already uses and is an argument so a test can shorten it. It decides, in order:
  1. Reads the PR's current head with `gh pr view <pr> --repo <repo> --json headRefOid`. A failed call or an empty head fails closed: non-zero exit, and no `gh pr checks` call.
  2. Logged GREEN: when the current head equals the recorded head (an empty recorded head equals nothing) and a line of some `<project-dir>/reports/run-*.md` holds `#<pr> babysit: GREEN at <current head>` (the Mode: `babysit` form, after the run log's time prefix), exit 0 without calling `gh pr checks`. The PR number and the SHA match whole tokens: `#123` is not `#12`, and a SHA that is only a prefix or extension of the current head is not it.
  3. Otherwise, with babysit `true`, run `ci-wait.sh` (from the script's own directory) on the PR under the bound, and exit with its result: 0 passes through, the bound expiring exits 124 (the `timeout` convention the branch's manage.md text already names), and any other non-zero exit passes through.
  4. Otherwise (babysit `false`), exit 3 without calling `gh pr checks`: not qualified, no CI watched.
  A babysit value other than `true` or `false`, or a missing argument, is a usage error with exit 2 and no `gh` call. The script prints one line naming the outcome and the head it judged, which the pass uses as the `<reason>` of a `not auto-merged:` line. It never runs `gh pr ready`, `gh pr merge`, or any other write.
- `scripts/allow.sh`: the new script joins the always-allowed bookkeeping scripts (its `rules` array and the "Always allowed:" header list), so a headless drive pass runs it without a permission stop. The rule matches the exact command form manage.md uses (`bash ${CLAUDE_PLUGIN_ROOT}/scripts/checks-evidence.sh ...`), which is why the bound sits inside the script instead of a `timeout` prefix in manage.md.
- New `tests/acceptance/test_checks_evidence.py` on `tests/acceptance/fixture.py` (`ScratchCase`, table cases over the exit codes as in the `tests/acceptance/test_lock.py` exemplar). The tests need a `gh` stub that answers `pr view` and `pr checks` differently and records which subcommands ran; it either extends `Scratch.stub_gh` without changing what existing callers get, or lives in the test file. Cases (PR numbers and SHAs are inputs; `A`, `B`, `C` stand for distinct full SHAs):
  1. current head `B`, recorded head `A`, run log `#12 babysit: GREEN at A`, babysit false: not qualified, `gh pr checks` never called (catches trusting a stale recorded head or a GREEN at an older SHA).
  2. current head `A`, recorded `A`, run log `#12 babysit: GREEN at A`: exit 0 with no `gh pr checks` call (catches ignoring the logged GREEN, which forces a wait every pass).
  3. current head `A`, recorded `A`, only GREEN is `#12 babysit: GREEN at C`, babysit true, `gh pr checks` stub exits 1: not qualified, and `gh pr checks` was called (catches a GREEN at another SHA counting).
  4. as case 3 with babysit false: not qualified, no `gh pr checks` call (catches watching CI when `babysit` is false).
  5. the GREEN line is `#13 babysit: GREEN at A` for PR 12 (and a `#123` line likewise): not evidence for `#12` (catches matching the SHA without the PR, or a PR-number prefix).
  6. no logged GREEN, babysit true, `gh pr checks` stub exits 0: exit 0 (catches a script that never qualifies through the wait).
  7. `gh pr checks` stub still running at a short bound: exit 124, not 0 (catches an unbounded or ignored wait).
  8. `gh pr view` stub fails: non-zero, no `gh pr checks` call (catches qualifying or watching on an unknown head).
  Each test first asserts the run-log fixture it relies on exists, per common.md Tests.
- Sweep addition: any doc or header that lists the plugin's scripts or the always-allowed scripts (for example the `scripts/allow.sh` header) names the new script where the list claims to be complete.
- Sweep: grep `commands/`, `pipelines/`, `agents/`, `references/`, `docs/`, `templates/`, and `README.md` for statements about the retro pick, terminal picks, what a terminal pick does, which paths reach Auto-merge, or when the factory watches CI, and fix each one the new rule makes untrue. Examples to check, not a closed list: `pipelines/milestone.md` "delivery and close" (the retro at milestone close, which a drive leaves to the owner), `docs/guide.md` Answering-from-Discord paragraph ("stops when a milestone closes (retro)"), `docs/guide.md` pipeline table `retro` row. A sentence that stays true needs no edit.
- Add the entry to `## Unreleased` in `CHANGELOG.md`.

**Out of scope:** a new pick ahead of `retro` (the issue's first proposal); the `milestone <id>` start pick and its `new milestone` terminal (the issue covers only `retro`; open standalone PRs at a `new milestone` stop are a separate follow-up); an interactive (non-drive) `next` that picks `retro`; changing which statuses are gate-eligible; running any gate (spec-gate, implementer, review, acceptance-test, simplify, suite, tech-lead) or launching a babysitter from the open-PR pass; changing the Auto-merge conditions; changes to `scripts/drive-loop.sh`, `scripts/ci-wait.sh`, or any script other than the new `scripts/checks-evidence.sh` and the `scripts/allow.sh` rule; using the new script from Mode: `babysit` or Batch gate step 5 (they keep their own `ci-wait.sh` runs); adding `--match-head-commit` to the Auto-merge merge sequence (tech-lead note, backlog candidate).

## Diagrams

Changes the `next` pick and drive-pass order (a core control loop), grouped into read, act, record phases:

```mermaid
flowchart TD
  subgraph read
    A[drive pass: next step 2 picks retro, either branch] --> B{a milestone=none row in_review or awaiting_merge?}
  end
  subgraph act
    B -- yes --> C[run step 0 reconcile 0.1-0.4]
    C --> D{each candidate still open}
    D -- babysit in flight this session --> S[skip, log]
    D -- else --> K{"checks-evidence.sh exit 0: reads headRefOid; logged GREEN at it when it equals the recorded head, or bounded ci-wait.sh exit 0 only when babysit true"}
    K -- qualifies under unchanged Auto-merge --> M[gh pr ready, gh pr merge]
    K -- does not qualify or checks pending --> N["stays as is, logged needs-you not auto-merged with reason"]
  end
  subgraph record
    M --> E[reconcile per Merges: row integrated, openPRs entry removed, On merge applied]
    E --> F[intake once]
    S --> F
    N --> F
    B -- no --> F
    F --> G[end drive: milestone close, retro handoff]
  end
```

## Acceptance criteria

- [ ] (respec 1) manage.md Mode: `drive` states that a drive pass whose pick is `retro`, from either `next` step 2 `retro` branch, with a `milestone=none` row `in_review` or `awaiting_merge`, runs `run`'s step 0 reconcile (0.1 to 0.4) and then Auto-merge over those rows only, before it ends on `milestone close`.
- [ ] (respec 1) The drive table's terminal `retro` entry covers both `next` step 2 `retro` branches, and `next` step 2 points from each of them to the drive rule; no sentence of manage.md describes a drive `retro` pick that skips the open-PR pass.
- [ ] (respec 1) manage.md states the candidate set as `milestone=none` rows that are `in_review` or `awaiting_merge`, that `openPRs` is read only for a candidate's recorded head, and that milestone rows are never auto-merged by this pass.
- [ ] (respec 3) manage.md states where each other Auto-merge condition's evidence (merge risk, gates and human-stops, stale body, stack) is read for a PR opened in an earlier pass, as Scope step 2 lists. Its open-PR pass decides the checks condition (with `requireChecks` true) only by calling `${CLAUDE_PLUGIN_ROOT}/scripts/checks-evidence.sh` per candidate with the PR, its recorded head (`openPRs.<PR>.headSha`), `PROJECT_DIR`, and `REPO.md` `babysit`, in the foreground with a Bash tool timeout above the script's bound; it states that only exit 0 meets the condition and every other exit means the PR does not qualify this pass and is re-checked in a later pass. The pass text holds no head comparison, run-log GREEN match, or `ci-wait.sh` command of its own that a reader could follow instead of the script.
- [ ] (respec 3) `scripts/checks-evidence.sh` reads the PR's current head from `gh pr view` and never treats the recorded head as the current head: a logged `#<pr> babysit: GREEN at <sha>` line qualifies only when `<sha>` is the current head, the current head equals the recorded head, and the PR number matches as a whole token; otherwise it runs `ci-wait.sh` under its bound only when babysit is `true`, and exits 3 without calling `gh pr checks` when babysit is `false`. Each of the eight Scope cases is a test in `tests/acceptance/test_checks_evidence.py` that fails against a script that trusts the recorded head, accepts a GREEN at another SHA or for another PR, ignores a GREEN at the current head, watches CI with babysit false, never qualifies through the wait, waits past its bound, or qualifies when `gh pr view` fails.
- [ ] (respec 3) `scripts/checks-evidence.sh` exits 2 on a missing argument or a babysit value other than `true`/`false` without calling `gh`, fails closed (non-zero, no `gh pr checks`) when `gh pr view` fails or returns an empty head, prints one line naming the outcome and the head it judged, and its usage header lists the arguments and every exit code the pass branches on. It runs no `gh pr ready`, `gh pr merge`, or other write.
- [ ] (respec 3) `scripts/allow.sh` adds a rule for the new script in the always-allowed set that matches the exact command form manage.md uses, and its header's "Always allowed:" list names it; an acceptance test fails if a plain `allow.sh` run does not add that rule.
- [ ] (respec 3) manage.md states that the open-PR pass runs `ci-wait.sh` (through the script) only when `REPO.md` `babysit` is true, and that with `babysit` false and `requireChecks` true a candidate with no logged GREEN at its current head does not qualify and is listed under Needs you. manage.md Mode: `babysit`'s "never watches CI on its own" sentence and the `templates/REPO.md` `babysit` comment are unchanged from the base and stay true.
- [ ] (respec 2) manage.md states that a candidate whose babysitting this session started and has not returned is skipped by the open-PR pass, and that a candidate that does not qualify stays as it is (a draft stays draft), is logged as `needs-you: #<n> not auto-merged: <reason>`, and is listed under Needs you while the drive still ends on `milestone close`.
- [ ] (respec 2) manage.md states that a `not auto-merged:` line is not an open `needs-you:` line for the open-PR pass's Auto-merge evidence, so a PR left unqualified in one pass (for example checks pending at the bound) is re-checked against the Auto-merge conditions in a later pass instead of being blocked by its own earlier line.
- [ ] (respec 1) manage.md states that a candidate merged by the open-PR pass is reconciled per `run` step 0 Merges (row `integrated`, `openPRs` entry removed, `On merge` items applied) and that no Rebases step follows it.
- [ ] (respec 1) Backlog intake's "A pick other than `run`" sentence and its terminal-pick bullet both state that the drive's terminal `retro` with candidates reconciles before intake, and that intake still runs exactly once in that pass; with no candidate, the terminal-pick bullet still places intake before the drive ends, as today.
- [ ] (respec 1) manage.md states that the pick is not re-evaluated after the open-PR pass's reconcile, that the next milestone still does not start before the retro, and that the retro still never runs inside a drive pass.
- [ ] (respec 1) manage.md states that an interactive (non-drive) `next` that picks `retro` is unchanged, and the statement "A pick other than `run` gets intake only" stays true for every pick but the drive's terminal `retro`.
- [ ] (respec 3) The Auto-merge section lists the open-PR pass as a caller, and its qualifying conditions, merge sequence, and denied-permission handling read the same as at the base; no new path in the diff, the new script included, runs `gh pr ready` or `gh pr merge` outside Auto-merge, and no gate or babysitter launches from the open-PR pass (Merging stays gated).
- [ ] (respec 2) The drive table paragraph, `next` step 2, Backlog intake, Auto-merge, and `pipelines/retro.md` state the same scope of the retro block (milestone pipeline only), and `pipelines/retro.md` states the reconcile and auto-merge as conditional on open standalone or docs PRs; the sweep over `commands/`, `pipelines/`, `agents/`, `references/`, `docs/`, `templates/`, and `README.md` leaves no sentence that says a drive's terminal `retro` reconciles nothing, merges nothing, or blocks standalone or docs PRs, and none that the open-PR pass makes untrue about when the factory watches CI; the implementer's report lists each file it checked and each sentence it changed.
- [ ] (respec 3) `CHANGELOG.md` `## Unreleased` has an entry for the fix that describes the checks evidence as decided by `scripts/checks-evidence.sh` and names the `scripts/allow.sh` rule it adds, and no longer describes a `ci-wait.sh` run spelled out in manage.md.
- [ ] (respec 3) `bash -n` and `shellcheck -S warning` pass on `scripts/checks-evidence.sh` and every other script, and the lint and acceptance commands in REPO.md pass with the new test file included.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-15

- Underspecified: which terminal picks are covered (`new milestone` was both in and out of scope), the trigger (`openPRs` pulled milestone PRs in), the Auto-merge candidate set and evidence for PRs from earlier passes, live-babysit races, how the table shows the second `retro` branch, the interactive `next` path, and criteria with no checkable outcome in prose.
- Changed: covers only `retro` (both branches) in a drive, per the issue; candidates are `milestone=none` rows `in_review`/`awaiting_merge`; evidence sources, the bounded checks wait, the babysit skip, non-qualifying handling, no re-pick, and intake order are stated; the sweep adds `docs/` and `README.md`; criteria restated as checkable manage.md content; Unverified assumptions lists the gh behaviors the merge path rests on.
- No branch work exists (no branch or PR on the row); nothing to keep.

## Re-spec 2 - 2026-11-15

- Underspecified: the checks evidence trusted the recorded `openPRs` head as the PR's current head, the pass's own Needs-you lines had no closure and blocked the PR forever, and the pass's `ci-wait.sh` run ignored `REPO.md` `babysit` false (contradicting manage.md Mode: `babysit` and the `templates/REPO.md` comment).
- Changed: the current head is `headRefOid` from `gh pr view`, and a logged GREEN counts only at that SHA when it equals the recorded head; non-qualifying candidates log `needs-you: #<n> not auto-merged: <reason>`, which is never open; `ci-wait.sh` runs in the pass only when `babysit` is true (review option a); `templates/` joins the sweep; `pipelines/retro.md` wording is conditional on open PRs.
- Branch work at ffe20c6 stands: the open-PR pass section, drive table and paragraph, `next` step 2 pointers, Backlog intake, Auto-merge callers paragraph, babysit GREEN line, and CHANGELOG entry; only the edits in Rework 1 are needed.

## Rework 1 - 2026-11-15 (review)

Findings (review 1, `reports/ENG-049-review-1.md`, branch tip ffe20c6c68f0c0a3866c280ea196eec8f3e2be5f; no earlier gate passed a tip):

- `commands/manage.md:769-770` (Open-PR pass step 3, checks bullet): "on the PR's current head, the recorded head" trusts `openPRs.<PR>.headSha`, which goes stale on a push made outside the factory; a GREEN logged at an earlier head then qualifies a head whose checks never ran (with `admin: true`, past branch protection).
- `commands/manage.md:764-765`, `:774`, `:780-781` (steps 3 and 5): step 5's Needs-you entries become `needs-you:` run-log lines that no rule closes, so step 3 reads them as open and the PR never qualifies again, contradicting "a later pass checks it again".
- `commands/manage.md:771-774` against `:1058` and `templates/REPO.md:57`: the pass runs `ci-wait.sh` with `babysit` false, adding a merge path where both statements say the factory never watches CI.

Required fixes:

- [x] Checks bullet: the current head is the PR's `headRefOid` from `gh pr view <PR> --json headRefOid`, read in this pass. A logged babysit GREEN counts only when that SHA equals the recorded head (`openPRs.<PR>.headSha`) and a run log holds a babysit GREEN line for that PR at that SHA; otherwise the bounded foreground `ci-wait.sh` run is the source. Keep: exit 0 on the current head required, the exact `timeout 300 ... ci-wait.sh` command, the matching Bash timeout, exit 124 or any non-zero exit means not qualified this pass, and a later pass checks again.
- [x] Checks bullet: run the bounded `ci-wait.sh` only when `REPO.md` `babysit` is true. With `babysit` false, a candidate needing checks and having no logged GREEN at its current head does not qualify and goes under Needs you. Leave manage.md Mode: `babysit` "never watches CI on its own" and the `templates/REPO.md` `babysit` comment unchanged.
- [x] Step 5: log a non-qualifying candidate as `needs-you: #<n> not auto-merged: <reason>`. Step 3 gates bullet: a `not auto-merged:` line is not open; a later Auto-merge re-checks its conditions instead.
- [x] `pipelines/retro.md` Intake line: make the drive's reconcile and auto-merge conditional on open standalone or docs PRs.
- [x] Re-run the sweep with `templates/` added and the CI-watching statements included; update the CHANGELOG entry so it matches the corrected behavior; list each file checked and each sentence changed in the report.

Optional (non-blocking in review 1): name the pass's phases in `$L phase` as other modes do.

## Rework 2 - 2026-11-15 (review, text)

Review of tip 06cc700943c43e31ae010bac43f3b847dee44ea7 (report `reports/ENG-049-review-2.md`) returned REQUEST CHANGES with one text-only finding. Every other criterion passed; acceptance criterion 14 (the CHANGELOG entry) failed. Scope and Acceptance above are unchanged: they already state this end state.

### Findings

- `CHANGELOG.md:16-19` (text): the Unreleased entry says `docs/guide.md` states that a pending retro blocks only the milestone pipeline (it only says a drive merges the qualifying open PRs before it stops), and says that before this change open PRs "sat unmerged until the owner ran the retro" (running the retro never merged them; the defect was that a drive ended on the retro pick without reconciling or auto-merging them).

### Required fixes

- [x] (text) In `CHANGELOG.md`, replace lines 16-19, from "Before, open standalone" through "pipeline.", with exactly: "Before, a drive ended on the retro pick without reconciling or auto-merging them. Babysit's GREEN log line now names the PR and the head SHA. `pipelines/retro.md` states that a pending retro blocks only the milestone pipeline, and `docs/guide.md` says a drive merges the open standalone and docs PRs that qualify before it stops at milestone close." Wrap at the entry's existing width with a two-space continuation indent. Change nothing else.

## Re-spec 3 - 2026-11-15

- Underspecified: the checks-evidence decision for an unattended `gh pr merge --admin` was left as prose in manage.md, so no test fails if a later edit or a misreading trusts the recorded head, matches a GREEN at another SHA or PR, or watches CI with `babysit` false (tech-lead untested hotspot).
- Changed: the decision moves into a new `scripts/checks-evidence.sh` (exit 0 qualified, 3 not qualified without a CI watch, 124 at the bound, 2 usage, other non-zero passed through from `gh`), pinned by `tests/acceptance/test_checks_evidence.py` with the tech-lead's five cases plus a wait-qualifies case, a bound case, and a failed `gh pr view` case; manage.md's open-PR pass calls it; `scripts/allow.sh` always allows it; CHANGELOG and the script-list sweep follow; the checks criteria are restated as respec 3.
- Branch work at a006e40 stands: every manage.md section, `pipelines/retro.md`, and `docs/guide.md` edit; only the open-PR pass's checks bullet is rewritten to call the script, plus the new script, test, allow rule, and CHANGELOG update in Rework 3.

## Rework 3 - 2026-11-15 (tech-lead)

Findings (tech-lead 1, `reports/batch-ENG-049-ENG-049-tech-lead-1.md`, branch tip a006e40e699d08d88997c6bf76551573e030d514; review, acceptance-test or its skip, simplify, and suite passed this tip):

- `commands/manage.md:771-785` (open-PR pass step 3, checks bullet): untested hotspot. The text alone decides whether an unattended pass treats a PR's CI as green before `gh pr merge --squash --admin` (REPO.md `admin: true`, `maxMergeRisk: high`); no test fails if it regresses to trusting `openPRs.<PR>.headSha`, a GREEN at an earlier SHA, or a `ci-wait.sh` run with `babysit` false. `tests/acceptance/test_drive_loop.py` covers only the loop script.
- Same bullet: `timeout 300 bash "${CLAUDE_PLUGIN_ROOT}/scripts/ci-wait.sh" ...` does not match the `scripts/allow.sh` rule `Bash(bash $scripts/ci-wait.sh *)`, so a headless pass stops for permission on it; the bound moves into the script.

Required fixes:

- [x] Add `scripts/checks-evidence.sh` with the arguments, decision order, exit codes, output line, and fail-closed behavior in Scope; usage header lists every argument and exit code; `bash -n` and `shellcheck -S warning` clean.
- [x] Add `tests/acceptance/test_checks_evidence.py` on `fixture.py` with the eight Scope cases as table rows where they differ only in inputs; the `gh` stub tells `pr view` from `pr checks` and records which ran, without changing `Scratch.stub_gh` for existing callers. Confirm each case fails against a deliberately wrong script (trust the recorded head; ignore babysit; drop the PR-number match) and record that in the report.
- [x] `scripts/allow.sh`: always-allow the new script and name it in the header's "Always allowed:" list; add an acceptance case in the `InstallDocsTest` style that a plain `allow.sh` run adds its rule.
- [x] `commands/manage.md` open-PR pass step 3 checks bullet: replace the head comparison, GREEN match, and `timeout 300 ... ci-wait.sh` command with the call to `bash "${CLAUDE_PLUGIN_ROOT}/scripts/checks-evidence.sh" <host>/<repo> <PR> <recorded head> "$PROJECT_DIR" <babysit>`, the Bash tool timeout above the script's bound, and what its exits mean; keep the `babysit` false rule, the `not auto-merged:` handling, and every other step as on the branch. Step 5's `<reason>` may use the script's output line.
- [x] Update the CHANGELOG entry so it names the script and the allow rule and no longer describes a `ci-wait.sh` run spelled out in manage.md; re-run the sweep for script lists and the CI-watching statements, and list each file checked and sentence changed in the report.

## Rework 4 - 2026-11-16 (review, text)

Gate: review (report ENG-049-review-4.md). Earlier gates passed a006e40; this rework's tip is 6086b19.

### Findings
- `scripts/checks-evidence.sh:14`: header says exit 1 is only a `gh pr view` failure, but `ci-wait.sh`'s exit 1 (failed check) passes through. (text)
- `commands/manage.md:778`: checks bullet gives the same wrong meaning for exit 1. (text)

### Required fixes
- [x] `scripts/checks-evidence.sh:14`: replace the line with exactly: `# Exit 1: gh pr view failed or returned no head (nothing else ran), or ci-wait.sh exited 1.`
- [x] `commands/manage.md:778`: replace `1 no current head,` with exactly `1 no current head or a failed or missing check,` and re-wrap the paragraph at its existing width.

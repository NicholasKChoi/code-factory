# ENG-049 review 1

- Branch: eng-049-retro-pick-reconciles-open-prs, tip ffe20c6c68f0c0a3866c280ea196eec8f3e2be5f
- Base: origin/main (diff `origin/main...HEAD`, one commit)
- Mode: full review (first review)
- Verdict: **NEEDS_SPEC**. There is one spec gap (`babysit: false`) and two blocking findings that the rework must carry.

## Blocking findings

1. `commands/manage.md:769-770` - contract / correctness (Merging stays gated, merge path) - The text says "a `ci-wait.sh` exit 0 on the PR's current head, the recorded head", which treats `openPRs.<PR>.headSha` as the PR's current head. Recorded PR head (manage.md:964-970) is updated only when the factory learns that the head moved (tech-lead push, babysitter FIXED, rebase). A push made outside the factory (for example the owner pushing a fixup to an `in_review` standalone PR) leaves it stale. The logged-GREEN path compares one recorded value with another (the babysit line now logs `openPRs.<PR>.headSha` too, manage.md:1071-1072). So a GREEN from an earlier head would satisfy "ci-wait exited 0 on its current head" for a head whose checks never ran. With `admin: true`, `gh pr merge --admin` then merges past branch protection. The `ci-wait.sh` run path is fine, because `gh pr checks` reads GitHub's head. Direction (text): replace the bullet's opening with
   "- checks, with `requireChecks` true: a `ci-wait.sh` exit 0 on the PR's current head, its `headRefOid` from `gh pr view <PR> --json headRefOid`. Either that SHA equals the recorded head (`openPRs.<PR>.headSha`) and a run log (`reports/run-*.md`) holds a babysit GREEN line for that PR at that SHA (Mode: `babysit`), or this pass runs `ci-wait.sh` in the foreground, bounded at 5 minutes:"
   and keep the rest of the bullet unchanged. Facts that must survive: an exit 0 on the current head is required, a logged babysit GREEN at that head is one source, the bounded foreground `ci-wait.sh` run is the other with its exact command, the Bash timeout matches, exit 124 or any non-zero exit means not qualified this pass, and a later pass checks again.

2. `commands/manage.md:764-765` together with `:780-781` and `:774` - contract / correctness (the open-PR pass blocks itself) - Step 3 reads `needs-you:` lines from earlier passes' run logs and judges them "per the open rule (Stale PR body)". That open rule (manage.md:1011-1015) defines closure only for stale-body lines (a later `resolved: PR #<n> <file>`). Step 5 puts every non-qualifying candidate under Needs you. In a drive, that is a `needs-you:` run-log line (Run log, manage.md:216), for example "checks pending at the 5-minute bound". No rule ever closes that line, so the next pass finds an open `needs-you:` line on the PR and the PR can never qualify again. This contradicts step 3's own "a later pass checks it again" and defeats the ticket's fix for any PR whose CI runs longer than 5 minutes. Direction: give step 5's line a fixed form and exclude it from step 3's evidence. Add to step 5: "Log it as `needs-you: #<n> not auto-merged: <reason>`." Add to the step 3 gates bullet: "a `not auto-merged:` line is not open; a later Auto-merge re-checks its conditions instead." If the manager judges this a policy call rather than a fix, fold it into the re-spec below.

## Spec gaps (NEEDS_SPEC)

- `babysit: false` versus the open-PR pass's `ci-wait.sh` run. Step 3 (manage.md:771-774) runs `ci-wait.sh` regardless of `REPO.md` `babysit`. Two existing statements say the opposite, and the diff leaves both standing:
  - manage.md:1058: "When `REPO.md` `babysit` is false, the factory never watches CI on its own: PRs stay `in_review` until a human acts".
  - the `templates/REPO.md:57` comment (copied into every user's REPO.md): "false leaves CI on open PRs entirely to humans".

  At the base, `babysit: false` together with `requireChecks: true` means nothing ever produces a `ci-wait.sh` exit 0, so no PR auto-merges. The open-PR pass would add a merge path in that configuration. This breaks the "Rules agree across agents" invariant and fails AC 11 (the sweep must fix sentences the new rule makes untrue). The ticket does not say which way to go. The ticket author (spec-gate or the ticket agent, or the owner if it is treated as product policy) must decide one of these:
  - (a) Run the bounded `ci-wait.sh` only when `babysit` is true. This is the recommendation: every existing statement stays true, and no new merge path appears in a config that opted out of CI watching.
  - (b) Keep the run unconditional. Then manage.md:1058 and the template comment must be reworded. A template comment edit reaches existing repos only through a migration, or stays stale in them.

## Acceptance criteria

1. Mode `drive` states the open-PR pass for both `retro` branches, then reconcile 0.1-0.4, then Auto-merge over candidates only, before **milestone close** (manage.md:743-756): **pass**.
2. The drive table row covers both branches (manage.md:699), and `next` step 2 points from both (manage.md:625-626, 631). No sentence describes a drive `retro` that skips the pass: **pass**.
3. The candidate set, `openPRs` read only for the head, and milestone rows never candidates are all stated (manage.md:748-751): **pass**.
4. Evidence sources and the checks condition, with a logged GREEN or a bounded run stated at 5 minutes, and pending or failing means not qualified (manage.md:761-774): **pass** as text. The logged-GREEN head check is unsound (finding 1).
5. The babysit-in-flight skip, and "stays as it is (a draft stays draft)" under Needs you while the drive still ends on milestone close (manage.md:757-760, 780-782): **pass**.
6. Merged means reconciled per Merges, and no Rebases step follows (manage.md:777-779): **pass**.
7. The "A pick other than `run`" sentence and the terminal-pick bullet both state reconcile before intake, once. With no candidate, intake still runs before the drive ends (manage.md:176-182): **pass**.
8. No re-evaluation, the next milestone does not start before the retro, and the retro never runs inside a drive pass (manage.md:784-787): **pass**.
9. The interactive `next` is unchanged (manage.md:745-746), and "A pick other than `run`" holds for every other pick (manage.md:181-182): **pass**.
10. Auto-merge lists three callers (manage.md:1024-1025). Its conditions, sequence, and denied handling match the base byte for byte (the diff adds only the callers paragraph). No new `gh pr ready` or `gh pr merge` outside Auto-merge, and no gate or babysitter is launched from the pass (manage.md:776): **pass**.
11. The scope of the retro block is consistent across the five places, and the sweep leaves no untrue sentence: **fail**. manage.md:1058 ("never watches CI on its own") and the `templates/REPO.md:57` comment are made untrue by the unconditional `ci-wait.sh` run (spec gap above). The implementer's sweep list is otherwise present and accurate.
12. CHANGELOG `## Unreleased` entry: **pass**. Its content matches the diff: the 5-minute bound and the babysit GREEN line naming the head.
13. Lint: **pass**. I ran `commands.lint` with shellcheck present and it exited 0. Acceptance and unit: not run by me (review runs no acceptance). The implementer records 272 OK and 71 OK, and no script or test file changed.
14. No INVARIANTS.md regressions: **fail**. See Invariants.

Bug-type check: the implementer report has no regression test record. The ticket's Cause states that the pick logic is prose with no harness ("No test covers it"), and the diff changes no executable code, so I raise no `test` finding. This is noted, not filed.

## Invariants touched

- Rules agree across agents: **does not hold**. manage.md:1058 and the `templates/REPO.md` babysit comment contradict the open-PR pass's unconditional `ci-wait.sh` run (spec gap). The Auto-merge "stays draft" wording against the pass's "stays as it is" is reconcilable (a draft stays draft; an `awaiting_merge` row is already ready). The implementer flagged it as out of scope. Not a finding.
- Merging stays gated: **holds** as to who merges. The pass merges only through Auto-merge, adds no `gh pr ready` or `gh pr merge` path, and launches no babysitter or gate. Finding 1 is a hole in the checks evidence of that gate.
- Plugin paths stay portable: **holds**. The new command uses `${CLAUDE_PLUGIN_ROOT}`.
- State upgrades are never skipped: **holds**. No REPO.md field, state file format, or layout changed. The babysit run-log line is log text, not a state file format.

## Implementer's two questions

- Babysit exit-0 log line naming the head SHA: within scope and needed. Without it, no logged GREEN can name a head. No migration is needed. However, the SHA it names is the recorded head, not the head `ci-wait.sh` observed, which is why finding 1 adds the `headRefOid` comparison at read time. Optionally, babysit could log `headRefOid` from `gh pr view` instead.
- Auto-merge change limited to naming its callers: confirmed. The diff in that section is only the new callers paragraph, which AC 10 requires.

## Bot reconciliation

REPO.md has no `reviewBot` block. Skipped.

## Non-blocking notes

- `pipelines/retro.md:10-13`: "in a drive, the pass first reconciles and auto-merges" reads as unconditional. It reconciles only when there is a candidate. Optional: "in a drive with open standalone or docs PRs, the pass first reconciles ...".
- A candidate with no CI checks: `gh pr checks` exits non-zero with no checks, so the bounded run never qualifies it. Only a babysitter GREEN ("there were no checks") does. This matches the base behavior under `requireChecks: true`. Note only.
- `timeout 300 bash ci-wait.sh`: coreutils `timeout` signals its whole process group on expiry, so the `gh` child does not outlive it. No leak.
- The open-PR pass sets no `$L phase` (for example `reconcile`, `auto-merge #<n>`). Other modes name their phases. Minor.
- Pre-existing, out of scope: Auto-merge's "no `needs-you:` line is open on it" has no closure rule for non-stale-body lines, which affects babysit GREEN in later sessions too. This is a backlog candidate, alongside the implementer's "stays draft" note.

## Coverage

- Reviewed in full: CHANGELOG.md, commands/manage.md (diff hunks, plus Backlog intake, Run log, Graph, `next`, `run`, `drive`, Batch gate step 4-5, Recorded PR head, Stale PR body, Auto-merge, Rebases, babysit, retro), pipelines/retro.md, docs/guide.md:330-340, scripts/ci-wait.sh, agents/babysitter.md (GREEN). I grepped commands/, pipelines/, agents/, references/, docs/, README.md, and templates/REPO.md for terminal, retro, milestone close, auto-merge, and babysit statements.
- Applied: INVARIANTS.md (all four engine-path entries), spec-checklist.md (all items), LESSONS.md (none match: no scripts or migrations touched), REPO.md Review checklist (Every diff and Engine prompts). No REVIEW.md exists.
- UI inspection: not applicable (`commands.preview` is empty, and there is no UI).
- Not run: acceptance and unit tests (review does not run them).

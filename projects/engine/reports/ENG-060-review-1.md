# ENG-060 review 1

- Ticket: ENG-060 (Bug, prose only, risk high)
- Branch: eng-060-batch-gate-recheck-simplify-rewrite, tip 01c52cd
- Base: origin/main ba7f9db (merge-base confirmed)
- Mode: full review
- Verdict: **APPROVE**

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

1. (respec 1) Scenario 1, two-task update stack, origin unmoved, simplify rewrote upper: **pass**.
   Implementer report quotes the base prose (commands/manage.md at ba7f9db, step 4 and step 2) and
   the changed prose. At the tip, step 1 (manage.md:916-919) records the synced origin head; step 4
   (manage.md:989-994) reads `ls-remote`, finds it equal, runs no `checkout.sh task`, no move, and
   tech-lead launches. Base prose called `checkout.sh task`, which exits 4 (traced in
   `scripts/checkout.sh` `decide_reconcile`:383-407 / `guard_replay`:411-427: the lower trim commit
   is always a `+` line in `git cherry`, so ahead > 0 and the guard runs; origin/<upper> is not an
   ancestor of the rewritten tip, so exit 4).
2. (respec 1) Scenario 2, origin moved after step 1: **pass**. `ls-remote` SHA differs, so
   manage.md:995-997 runs `checkout.sh task`; the rewritten branch does not descend from either the
   old or the newly fetched origin tip, guard exits 4, and manage.md:1003-1006 keeps a non-zero exit
   a human-stop.
3. (respec 1) Scenario 3, stale `headSha`: **pass**. The baseline is the post-sync
   `origin/<branch>` (manage.md:916-919), and Recorded PR head (manage.md:1056-1057) states
   step 4 does not compare against `headSha`.
4. (respec 1) Unreadable or unrecorded head runs `checkout.sh task`: **pass**. manage.md:995-996
   lists a different SHA, a failed call, empty output, any other output, and no recorded head.
   I confirmed `git -C <checkout> ls-remote origin refs/heads/main` prints one
   `<sha>\trefs/heads/main` line matching origin/main.
5. No statement that a rewritten branch with unmoved origin stops the re-check; steps 1, 2, 4 and
   Recorded PR head agree with each other and the script: **pass**. Grep of agents/, commands/,
   pipelines/, references/, docs/, README for re-check, replay guard, exit 4, local rewrite: only
   step 1's sync text (manage.md:893-899) still names a local rewrite as a guard stop, which is
   true for a sync and in scope to keep. tech-lead.md:107-111 updated to match. common.md:87 exit-4
   rule unchanged and still true.
6. `scripts/checkout.sh` and its tests unchanged: **pass** (`git diff --stat ba7f9db HEAD` lists
   only CHANGELOG.md, agents/tech-lead.md, commands/manage.md).
7. No INVARIANTS.md regressions: **pass** (below).

Prose-only Bug record: present and complete (scenario, base prose with file and base SHA, changed
prose). The base prose quoted does give the wrong behavior (exit 4 human-stop).

## Invariants touched

- Rules agree across agents: holds. Every statement of the re-check (manage.md steps 2 and 4,
  Recorded PR head, Checkouts table line "sync open-PR tasks (Batch gate steps 1 and 4)", which
  stays true because step 4 still may call the script, and tech-lead.md step 3) agrees.
- Merging stays gated: holds. No gh pr create/ready/merge or push added.
- Plugin paths stay portable: holds. No new plugin path; the new command is a plain git call.
- State upgrades are never skipped: not touched. Synced origin head is in-run only, not in
  `checkpoint.json`; no REPO.md or state format change, so no migration needed.

## Spec checklist

- Key surfaces: `openPRs.<PR>.headSha` keeps every current use; no new checkpoint field. Pass.
- Scope: nothing out of scope implemented (no script change, no sync decision change, no suite
  re-run rule change). Pass.
- No open question answered with an invented constant. Pass.
- Naming: "synced origin head" states intent. Pass.
- Engine invariants items: as above. Pass.

## Lint and tests

- `commands.lint`: exit 0 (bash -n, py_compile, shellcheck ran and passed). No findings.
- `commands.unit`: 71 run, OK (18 skipped, discord.py absent). Nothing in it covers this prose.
- No acceptance or browser tests run (not this gate's job). UI inspection: not applicable
  (`commands.preview` is empty and the diff has no UI).

## Bot reconciliation

REPO.md has no `reviewBot` block; section skipped.

## REPO.md Review checklist

- Every diff: no REPO.md field or section format changed; no state format change; no plugin path
  added; cross-agent consistency grep done (above); CHANGELOG `## Unreleased` entry present and
  accurate against the prose.
- Engine prompts: each new step is run by the manager; step 1 writes the synced origin head and
  step 4 reads it in the same run; `<task checkout>` and `<branch>` are available to the manager at
  both points. Headless pass: no dialog, no write outside the repo, nothing needing
  `.git/worktrees`.

## Non-blocking notes

- Headless permissions: `git -C <checkout> ls-remote ...` is not in `scripts/allow.sh`'s rule list.
  It ran here without a prompt, but I could not confirm it is auto-allowed in a headless drive pass.
  If it is denied, step 4 reads that as a failed call and runs `checkout.sh task`, which is the old
  behavior: safe, but the fix would not take effect there. Worth checking at the next drive.
- agents/tech-lead.md:110-111: "the head step 1's sync fetched" is slightly loose. When
  `fetch_origin` fails, the recorded head is the last-fetched ref, not one this sync fetched. This
  fails safe and matches the ticket's Unverified assumptions, so no change is needed.
- agents/tech-lead.md:111 is now a 181-character line. Lines over 100 characters already occur in
  the file and repo, and the rendered output is the same. A rewrap would be tidier.
- tech-lead.md:111: "It holds for a branch origin has not moved since that last sync" was already
  untrue for a simplify-rewritten upper branch before this change. The diff only rewrapped it and
  did not change its text. This is the non-fast-forward follow-on that BACKLOG.md:10 already holds,
  so it does not block, as instructed.
- CHANGELOG entry says "A different or unreadable head still runs `checkout.sh task`". It leaves out
  the no-recorded-head case, but nothing it says is untrue.

## Coverage

Reviewed: full diff of CHANGELOG.md, agents/tech-lead.md, commands/manage.md. I read all of the
Batch gate section (manage.md:883-1057) at the tip, the scripts/checkout.sh reconcile path
(decide_reconcile, guard_replay, reconcile), scripts/allow.sh rules, and BACKLOG.md for the
backlogged concern. I loaded REPO.md, LESSONS.md, CONTEXT.md, INVARIANTS.md, spec-checklist.md,
PROJECT.md, the ticket, and the implementer report. There is no design doc (Milestone none) and no
REVIEW.md. The manager removed the scratch checkout
(review-eng-060-batch-gate-recheck-simplify-rewrite) after the rate-limit stop. All evidence above
was gathered before that, so it was not recreated. Nothing left unreviewed.

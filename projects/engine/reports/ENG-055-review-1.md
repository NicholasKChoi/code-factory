# ENG-055 review 1

Verdict: **APPROVE**

Branch eng-055-open-pr-pass-skip-checks-without-max-merge-risk, tip 810dd3390640a1eb1d8d774910d5d9392ec1d2d2,
reviewed as `git diff origin/main...HEAD` (one commit, base main f774eaf) in the scratch checkout
review-eng-055-open-pr-pass-skip-checks-without-max-merge-risk. Full review, not delta mode.

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

- Prose-only bug scenario (maxMergeRisk empty, requireChecks true, babysit true, one standalone `in_review` row): **pass**.
  At the tip, the gate paragraph at commands/manage.md:766-768 sits just above the numbered steps. It says the pass
  runs only steps 1 (reconcile), 6 (intake), and 7 (end on milestone close), with no
  `checks-evidence.sh`/`ci-wait.sh` call and no `needs-you: #<n> not auto-merged` line or handoff item. At base,
  step 3 ("Auto-merge each other candidate still open, under the unchanged Auto-merge conditions") had no gate,
  so the scenario reached the `checks-evidence.sh` call. The implementer's record (ENG-055-implementer-2.md) quotes
  the base prose (commands/manage.md at f774eaf) and the changed prose. The base prose does not already give the
  right behavior. The record does not restate the scenario but points to it (an empty value reaches step 3,
  then step 5); see the notes.
- With maxMergeRisk set, behavior unchanged: **pass**. The text of steps 2-5 is unchanged except for the
  "(`maxMergeRisk` set)" label on step 3 (manage.md:777).
- Gate stated once; other statements agree: **pass**. The gate appears once (manage.md:766). manage.md:719 now reads
  "reconciled by the open-PR pass (and auto-merged when `autoMerge.maxMergeRisk` is set)". The Auto-merge caller
  list (manage.md:1055-1056) is qualified to match. pipelines/retro.md:12 is qualified too. manage.md:177-182
  (lock, reconcile then intake), 638, 643, and the stage table row at 711 never said the pass checks or merges,
  and they are still true. docs/, README.md, agents/, and references/ do not mention the pass
  (grep for "open-PR pass", "checks-evidence", "terminal retro").
- CHANGELOG `## Unreleased` bullet: **pass**. Its claims (skips the Auto-merge step, runs reconcile/intake/end,
  no checks-evidence/ci-wait wait, no not-auto-merged line, retro.md and caller list agree) all hold at the tip.
- commands.lint and commands.unit pass: **pass**. I ran lint myself: bash -n, py_compile, and shellcheck all ran with
  no output, exit 0. Unit: 71 tests OK, 18 skipped (discord.py absent).
- No INVARIANTS.md regressions: **pass** (below).

## Invariants touched

- Rules agree across agents: **holds**. I grepped every statement of the open-PR pass and of `maxMergeRisk` across
  agents/, commands/, pipelines/, references/, and docs/. They agree with the gate, including manage.md:411 (the
  chore budget counts every open PR when maxMergeRisk is empty) and Batch gate step 5 (manage.md:987).
- Merging stays gated: **holds**. The change removes a path that runs checks. It adds no gh pr ready/merge/create.
- Plugin paths stay portable: **holds**. No new plugin paths.
- State upgrades are never skipped: not touched (no REPO.md field or state format change), so no migration is needed.

## Spec checklist

Contracts/Key surfaces: no new names. Scope: the scripts, the Auto-merge conditions, Batch gate, and babysit are
untouched, as the ticket's Out of scope requires. No open question was answered with a constant. Engine invariants: covered above.

## Bot reconciliation

REPO.md has no `reviewBot` block, so I skipped this section.

## Review checklist (REPO.md)

- Every diff: no REPO.md field or format change, so no readers or migration to check. No `${CLAUDE_PLUGIN_ROOT}`
  paths were added. Rule consistency was grepped (above). The CHANGELOG entry is present.
- Engine prompts: the new step's executor is the manager in a drive pass. It reads `REPO.md`
  `autoMerge.maxMergeRisk`, which every launch already loads. It needs no new input and asks no question dialog.

## Non-blocking notes

1. commands/manage.md:764-768: the lead-in "With one or more, in order, under phases `reconcile` and
   `open-pr #<n>`:" now ends in a colon that introduces the gate paragraph instead of the list. A smoother order
   is to put the gate sentence before "With one or more", e.g. "...With no candidate, the pass is intake, then
   the end on **milestone close**. With `REPO.md` `autoMerge.maxMergeRisk` empty, nothing could qualify under
   Auto-merge, so the pass runs only steps 1, 6, and 7 below; it skips steps 2 to 5: no `checks-evidence.sh` or
   `ci-wait.sh` call, and no `needs-you: #<n> not auto-merged` line or handoff item. With one or more
   candidates, in order, under phases `reconcile` and `open-pr #<n>`:". Readability only; the meaning is clear.
2. commands/manage.md:801: "Launch no babysitter and run no gate from this pass." sits inside step 3, which the
   gate now skips. It is a rule for the whole pass. Steps 1, 6, and 7 launch neither, so nothing changes today. A
   later edit could move the rule out of step 3.
3. The changed lines at manage.md:719 and 777 and retro.md:12 are not rewrapped (about 130-157 columns, where the
   files mostly wrap near 100). manage.md:721 already has the same issue, so this does not block.
4. The implementer's prose-bug record does not restate the criterion's scenario in its own words. It describes
   the path the base text takes (step 3 runs checks-evidence.sh, step 5 logs needs-you). I accepted that as
   enough.

## UI inspection

Not run: `commands.preview` is empty and the diff has no UI.

## Coverage

Files reviewed: commands/manage.md (the diff, plus the Open-PR pass, the Mode drive stage table and end text, run
step 0, the chore budget, Batch gate step 5, and Auto-merge in full), pipelines/retro.md, and CHANGELOG.md. I also
grepped docs/, README.md, agents/, references/, commands/init.md, commands/upgrade.md, and templates/REPO.md for
related statements. I ran no acceptance tests (none apply; prose only). Nothing was left unreviewed.

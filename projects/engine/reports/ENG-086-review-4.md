# ENG-086 review 4

- Branch eng-086-stale-body-path-by-script, tip 3b22d63d14efe21e97ed83e6ea87b99b6d5d1862, base origin/main (full review, not delta)
- Verdict: **NEEDS_SPEC**

## Spec gaps (NEEDS_SPEC)

1. **Failed rewrite with no saved file has no manager handling.** The ticket's Scope requires tech-lead, when
   `next.sh report` fails, to "write no file and report the failed PATCH with the call's exit"
   (agents/tech-lead.md:97-98 now says so). Every manager rule that handles a failed rewrite keys on
   the file:
   - commands/manage.md:1174-1175: "each update whose rewrite failed is handled by Stale PR body
     (below), first retry now";
   - commands/manage.md:1206-1208: "Tech-lead saves one when a body rewrite fails ... The file, not a
     run-log line, is the record";
   - commands/manage.md:1272 (Auto-merge): "no stale-body file exists for it after the retry".

   With no file, Stale PR body finds no item, logs no `needs-you:` line, and the Auto-merge stale-body
   condition passes. That PR has a new head and its old body, including a Merge risk written for the old
   diff, and nothing stops Auto-merge from merging it on that stale Merge risk. The invariant "Rules agree across agents"
   (what an agent returns matches what the manager expects back) fails, and manage.md:1207 is no longer
   true as stated. Closing the gap is not a wording fix. Someone has to pick the record for an unsaved
   failed rewrite, decide whether it blocks Auto-merge, and say what closes it. The ticket is silent on
   all three and its Scope limits manage.md edits to `<k>` statements.
   **The spec must decide** what manage.md Batch gate / Stale PR body / Auto-merge do when tech-lead reports
   a failed PATCH with a failed `next.sh` call and no saved file. One option: log
   `needs-you: PR #<n> body rewrite failed and was not saved (next.sh exit <code>); replace the PR body by hand`
   under the once-per-file rule keyed on the PR. Under the Open rule it blocks Auto-merge until a later
   tech-lead report says the body was rewritten, or the owner resolves it. Then add that manage.md text
   to Scope with a test row. **Who decides**: the ticket agent on re-spec (an engine-internal rule, so the
   owner only needs to weigh in if the ticket agent wants an Auto-merge policy change).

## Blocking findings

- agents/tech-lead.md:98 - contract (text) - the sentence the diff inserts before "Its first line is
  `<!-- stale-body head: <SHA> -->`" is about the failed call and the failed-PATCH report. "Its" used to
  point at the saved file. Now the nearest antecedent is the report or the call's exit, and the new text
  just said "write no file". So the stale-body head line could be read as the first line of the report.
  Direction: replace "Its first line is" with exactly "The saved file's first line is". Facts to keep:
  the first line is `<!-- stale-body head: <SHA> -->`, `<SHA>` is the full SHA this run pushed for that
  PR, and the rest of the file is the complete body (the rest of the sentence stays as is).

## Acceptance criteria

- [pass] Test fails at base: `test_tech_lead_takes_the_stale_body_path_from_the_counter`. At base the
  section holds no `... report pr-<PR number> stale-body`` text and holds "next free number", so
  both `missing(...) == []` and the `assertNotIn` fail. The implementer's report records 3 failures with
  the base prose swapped in, including the named row and `'next free number' unexpectedly found`.
- [pass] Moved-text break: `test_a_tech_lead_item_moved_to_another_section_is_missing` moves each row's text
  from the step section to `## Load` and asserts exactly that row's `why` is missing. It checks first that the text is present (tests/acceptance/test_manage_next_calls.py:95-102).
- [pass] The failure statement is in tech-lead.md:97-98 and pinned by the second TECH_LEAD_REQUIRED row.
  (Its manager-side consequence is the spec gap above.)
- [pass] No doc says tech-lead picks `<k>` or that `<k>` counts per PR from 1. I grepped `stale-body`
  across agents/, commands/, references/, docs/, README.md, and scripts/. manage.md "keep the highest `<k>`"
  (1214-1215) stays true, because a higher n on the shared counter is newer.
- [pass] Pre-existing tests keep their assertions. `missing()` gained a defaulted `required` param, and
  the existing tests are unchanged.
- [pass] The CHANGELOG `## Unreleased` entry (CHANGELOG.md:5-7) states the change and matches the
  whole branch diff.
- [fail] No INVARIANTS.md regressions: see the invariants list below.

## Invariants touched

- Rules agree across agents: **does not hold** on the failure path (spec gap 1). On the success path
  it holds: tech-lead.md and manage.md describe one name form, `reports/pr-<n>-stale-body-<k>.md`, and
  the glob readers (scripts/drive-loop.sh:88, manage.md:1018-1019) still match it.
- Merging stays gated: no new gh pr create/ready/merge. It holds, except that the unsaved-failure path
  weakens the Auto-merge stale-body condition (same gap).
- Plugin paths stay portable: the new call uses `${CLAUDE_PLUGIN_ROOT}`. It holds.

## Checks run

- spec-checklist: the cross-agent agreement item fails as above. The `${CLAUDE_PLUGIN_ROOT}` item
  holds. No REPO.md field or state format changed (`next.sh report` already counts any kind), so no
  migration is needed. Nothing out of scope was implemented: no change to next.sh and no report-path.sh.
- LESSONS (script call in a prompt): next.sh's stdout and exits are in its header. The tech-lead
  action on a non-zero exit is stated. Headless permission is covered: allow.sh:51 always allows
  `bash $scripts/next.sh *`, and tech-lead has `PROJECT_DIR` from its launch.
- next.sh accepts id `pr-<n>` (no `/`) and agent `stale-body` (matches `^[a-z][a-z-]*$`). The result is
  `reports/pr-<n>-stale-body-<k>.md`, the form manage.md reads.
- Bug-type regression record: present and on the named assertion.
- Lint (`commands.lint`, shellcheck present): exit 0, no output.
- Review bot: REPO.md has no `reviewBot` block, so this was skipped.
- UI inspection: none. `commands.preview` is empty and there is no UI.
- REPO.md Review checklist: Every diff, Engine prompts, and Scripts (no script changed) were applied.
  No REPO.md field changed, and CHANGELOG has its entry. The "rules agree" grep found the gap above.

## Bot reconciliation

None: there is no review bot configured.

## Non-blocking notes

- tests/acceptance/test_manage_next_calls.py:90-102 copies the shape of the two manage.md tests
  (77-88) with another file and table. If a third prompt file gets rows, fold them into one table of
  (sections loader, required rows, spare heading) and loop.
- tech-lead.md:105 still says the report gives each failed rewrite "with the saved file". Once the
  spec decides gap 1, that clause should also cover the no-file case ("or the failed `next.sh` exit").

## Coverage

Reviewed: agents/tech-lead.md (step 3 in full), tests/acceptance/test_manage_next_calls.py (whole file),
CHANGELOG.md entry, scripts/next.sh header and argument checks, scripts/allow.sh rules, and
commands/manage.md Batch gate tech-lead handling, Stale PR body, and Auto-merge. I did not run
acceptance tests (that role belongs to acceptance-test). Test failing at base was judged by reading
and from the implementer's record.

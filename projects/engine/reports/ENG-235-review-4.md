# ENG-235 review 4

- Branch: eng-235-babysitter-draft-pr-not-misread, tip bb702e7f97cdb51b8a25eee4b48ded3e78377a56
- Base: origin/main (merge-base 1da05795ef35a90a356678ee4543e69c98e4f237)
- Mode: first review, full diff (one file, `agents/babysitter.md` Tick step 1)

## Blocking findings

none

## Acceptance criteria

1. Pass. The implementer report quotes base step 1 with file and base SHA 1da05795; I checked the quote
   against `git show 1da05795:agents/babysitter.md` and it matches word for word. The changed step
   matches the tip. Scenario A (`OPEN`, `isDraft: true`, SHA equal, a failed required check): step 1 now
   names exactly this as "the normal case, so go on to step 2". Step 2 (not all pass) and step 3
   (nothing running) do not apply, so step 4 reads the failed log and classifies it. The base prose
   ("Not open, not a draft, ...") names only `isDraft` among the fields, so it can be read as stopping
   on a draft, which is the ambiguity the ticket's Context describes.
2. Pass. With `isDraft: false` it stops with "PR is no longer a draft, not babysitting". A state other
   than `OPEN` (closed or merged) stops with "PR is <state>, not babysitting", and a SHA mismatch stops
   with "head SHA changed to <sha>, expected <sha>". Each of the three has its own text.
3. Pass. The stop conditions are field values (`state` is not `OPEN`, `isDraft` is `false`,
   `headRefOid` differs from the expected SHA), and the step says "A draft PR is the PR this agent
   watches".
4. Pass. The frontmatter description ("one open draft PR", "never un-drafts") and the rest of the file
   agree with the reworded step. Outside the file, no babysitter "draft" statement disagrees: I grepped
   `agents/`, `commands/`, `pipelines/`, `docs/`, and `README.md`, which covers the README and
   guide.md diagrams and the guide.md:298 babysitter row.
5. Pass. See Invariants.

Bug record (prose-only): the record has the scenario, the base prose with its file and SHA, and the
changed prose. The base prose does not already give the right behavior without ambiguity. The fix
lands at the cause the Context names (step 1's wording). Risk is standard, so the high-risk
untested-hotspot rule does not apply.

## Invariants touched

- Rules agree across agents: holds. manage.md:2199-2214 handles the babysitter's GREEN, PENDING,
  RERAN, FIXED, and ESCALATE verdicts. A step 1 stop was a free-text report with no verdict word
  before this change and still is, so the behavior is the same. No other prompt states the step 1
  stop texts.
- Merging stays gated: holds. The change adds no `gh pr create`, `ready`, or `merge` call.
- Plugin paths stay portable: holds. The change adds no paths.

Spec checklist: the Engine invariants items for agents/** (rule agreement, no gated gh calls, plugin
paths) all hold. The diff changes no CONTEXT.md Key surface names. Nothing it adds is out of scope
(it does not touch `commands/manage.md` or `ci-wait.sh`), and it adds no invented constants.

## Mutation record

`mutation-items.sh` over origin/main..HEAD prints no items (`at bb702e7f e3b0c44298fc1c14`). The
diff adds no tests, so there are no rows to check. The implementer report quotes no `at` hash. With
zero items, no record could be stale, so I raise no finding.

## Lint

`commands.lint` passed: bash -n, py_compile, shellcheck/skip line, 19 allow-coverage tests OK, and
migration-check. The diff touches no script.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section does not apply.

## UI inspection

Did not run: `commands.preview` is empty and the diff changes no UI.

## Non-blocking notes

- agents/babysitter.md:22-23: "`state` is `OPEN`, `isDraft` is `true`, and `headRefOid` equals the
  expected SHA is the normal case" is grammatically awkward, but its meaning is clear.
- agents/babysitter.md:26: both placeholders are named `<sha>`. "changed to <sha>" reads as the
  current head, so a reader can still tell them apart. `<head sha>` / `<expected sha>` would be clearer.
- Pre-existing, out of scope (ticket excludes the launch side): manage.md:2201-2214 has no route for
  a step 1 stop report, because it carries none of the five verdict words. A PR that Auto-merge
  un-drafted therefore gets an unrouted report. This was true at the base too.

## Coverage

Reviewed: `agents/babysitter.md` (whole file at the tip), base step 1 at 1da05795, how
`commands/manage.md` handles babysitter results, and the babysitter references in `agents/`,
`commands/`, `pipelines/`, `docs/guide.md`, and `README.md`. Also checked: INVARIANTS.md,
spec-checklist.md, LESSONS.md (no entry's Paths match agents/babysitter.md apart from the script-contract
lesson, which does not apply because no script was added), and the REPO.md review checklist (Every diff
and Engine prompts: there is no new step, input, or file read, and it runs headless). There is no
REVIEW.md in the repo, and LSP does not apply to prose.

## Verdict
verdict: APPROVE
tip: bb702e7f97cdb51b8a25eee4b48ded3e78377a56

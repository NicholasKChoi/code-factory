# ENG-063 review 1

- Branch: eng-063-simplify-skips-branch-below-update-task, tip 0a90b37
- Base: origin/main a3b938e (merge-base confirmed)
- Mode: full review (first review)
- Verdict: **APPROVE**

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

1. Prose-only scenario, L (update) below U (update), origin unchanged: **pass**. The new step 2 text at
   commands/manage.md:1028-1031 has the brief name L (update task U directly above it), so `/simplify` does
   not run there, L's tip does not move, and nothing is rebased onto it. The implementer's report quotes
   the base prose, and I checked it against `git show a3b938e:commands/manage.md` (lines 1028-1030 at
   base): the quote is verbatim. The base prose does produce the wrong behavior (trim L, rebase U, exit 4).
   The changed prose is quoted verbatim too.
2. Step 4 trace: **pass**. L's tip and U's tip (U trimmed in place, not rebased) both equal the tips the
   suite ran on. U's trim is a commit on a tip that descends from origin/U, so the re-check finds no move
   and no replay-guard stop. Tech-lead (agents/tech-lead.md:106-111, plain push.sh, never force) pushes
   L, which is unchanged, then U as a fast-forward. The report records this trace.
3. Only new tasks, or an update task at the top of the stack: **pass**. No member has an update task above
   it, so all are simplified and rebased as before (manage.md:1031-1032). The base-only sentence at
   manage.md:1045-1046 is unchanged.
4. **pass**. Step 2 no longer says the rebase rewrites an update task's branch. Step 4 (manage.md:1063-1066)
   still lists a non-zero exit, exit 4 included, as a human-stop. No `ls-remote` or synced-origin-head
   re-check prose was added.
5. Agreement across files: **pass**. A grep of agents/, commands/, pipelines/, references/, README.md, and
   docs/ for simplify, rewrite, replay guard, and exit 4 finds no remaining statement that simplify
   rewrites an update branch or relies on step 4 stopping for it. tech-lead.md:107-111 ("holds for a
   branch origin has not moved since that last sync") is now fully true. README.md:49 is a batch-level
   summary that stays true.
6. **pass**. tech-lead.md is unchanged, and the diff adds no push, PR, or merge step.
7. **pass**. CHANGELOG.md has an `## Unreleased` entry.
8. No INVARIANTS.md regressions: **pass** (see below).

## Invariants touched

- Rules agree across agents: holds. Step 2, step 4, tech-lead step 3, and the CHANGELOG agree. The skip set
  is closed downward: if X has an update task above it, so does every member below X. So the claim that
  "the rebase rewrites only new tasks' branches" holds. Rebases then happen only onto a trimmed lower member,
  and the next member up from a trimmed member cannot be an update task.
- Merging stays gated: holds. No gh pr create, ready, or merge call is added.
- Plugin paths stay portable: holds. No new paths.

## Checklist

- spec-checklist: Key surfaces have no new names. Nothing in CONTEXT.md or PROJECT.md is out of scope. No open
  question was answered with a constant. Engine-invariants items hold. No REPO.md field or state format
  changed, so no migration is needed.
- REPO.md Every diff: no REPO.md field changed; plugin paths are fine; the rules-consistency grep is done (above);
  the CHANGELOG entry is present.
- Engine prompts: the new step has an owner. The manager writes the brief from step 1's new/update
  marks, and the general-purpose simplify agent follows it and lists skipped trims in its report. That uses
  no input the launch lacks. Nothing interactive was added, and nothing writes outside the repo.
- Bug (prose-only) record: present and correct (scenario, base prose with file and SHA, changed prose).
- Doc claims: each one checked against manage.md steps 1, 2, 4 and tech-lead.md step 3. All are true. The step 4
  parenthetical restates step 1's replay-guard text (manage.md:960-966).

## Linter

`commands.lint` exit 0. `git diff --check` is clean. Commit message and CHANGELOG contain no ticket ids.

## Review bot

REPO.md has no `reviewBot` block, so this section was skipped.

## UI inspection

Not run. `commands.preview` is empty, and the diff is prompt prose only.

## Non-blocking notes

- manage.md:1031 and CHANGELOG.md's new lines run past the roughly 100-column wrap used around them. The
  file already has long lines (manage.md:973, 1020, 1045), so this is not a finding.
- "Every other member follows the rest of this step" (manage.md:1031): the `/simplify`-and-rebase
  instruction comes before this sentence, so "the rest of this step" reads slightly backwards.
  "follows this step as written" would be clearer. It does not change the meaning.
- CHANGELOG glosses an update task as "one with an open PR". Inside a batch that is accurate, because same-head
  open-PR tasks are skipped in step 1 and never become members.
- The implementer found that manage.md:1048-1049 says "with the verbatim report line above" with no report
  line above it. This is pre-existing and out of scope here. I confirmed the text is present at the base.

## Coverage

Reviewed: CHANGELOG.md and commands/manage.md (the whole Batch gate, lines 950-1104, at the tip and at the
base). Read for consistency: agents/tech-lead.md:95-124, plus grep hits in README.md, docs/guide.md,
pipelines/docs.md, references/common.md, and agents/retro.md. LESSONS.md has no entry for these paths. No
LSP, because there is no code. Nothing was left unreviewed.

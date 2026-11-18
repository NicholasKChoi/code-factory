# ENG-091 review 8

Branch eng-091-squash-commit-type-badge-and-body, tip 3c189a9e1bf155f1e871e4727c256042c301fe62, base origin/main (aa5e663). Full review (not delta). Type Chore, prose-only.

**Verdict: NEEDS_SPEC** (finding 2 needs a spec decision; finding 1 is a REQUEST CHANGES text fix to fold into the same rework).

## Blocking findings

1. `agents/tech-lead.md:139-140` - contract / invariant (Rules agree across agents) (text) - The new sentence "A failed PATCH is handled as step 3 says for a stale body; the title needs no separate save." applies stale-body saving to every step 5 PATCH, the normal path and new tasks included. At the base, a stale-body file is saved only for step 3's rewrite on a non-fast-forward stop. `commands/manage.md:1210-1211` still says so ("Tech-lead saves one when a body rewrite fails on a non-fast-forward stop"). Tech-lead's Report back (`agents/tech-lead.md:240-244`) has no normal-path field for a failed or saved body, and step 3's handling also includes the `NEEDS HUMAN REVIEW - no PRs opened` report, which "as step 3 says" now drags into the normal path. The ticket's "A failed PATCH keeps today's stale-body handling" is already met without the sentence: step 3 rewrites update bodies "with step 5's `gh api` PATCH", which now carries `-F title=`, and step 3 saves only the body. Direction: replace the sentence with exactly:
   "When step 3's rewrite PATCH fails, the stale-body file it saves holds the body only; the title needs no separate save."
   Facts kept: a failed PATCH falls under step 3's stale-body handling (now scoped to the step 3 rewrite, which is where that handling exists), and the title needs no separate save. Dropped fact (the defect): that a normal-path step 5 failure is saved as a stale body.

2. `commands/manage.md:1343-1345` - contract / invariant (Rules agree across agents) - "When `next.sh` fails or prints no path, run no merge call for the PR and log its decline line with the `merge-failed` class and the detail `no merge body file`." This contradicts the Decline line rules in the same file. `:1364` says `merge-failed` is "for a merge that ran after every condition held and failed". `:1377-1379` defines it as "`gh pr merge` exited non-zero", with the detail "the first line of its stderr". Batch gate step 5 (`:1194-1196`) logs only PRs that do not qualify "or whose merge fails". The same paragraph then says "the ... Decline line rules are unchanged", and the ticket's Scope and Out of scope forbid changing Decline line meaning (criterion 5). So the implementer had to choose between widening `merge-failed`, adding a class, or merging without `--body-file` (which breaks criterion 4: "with `squash` or `merge` it passes both"). Each choice breaks a ticket statement, so this is a spec gap, not something rework alone can fix. See Spec gaps.

## Spec gaps (NEEDS_SPEC)

The ticket author (manager re-spec) must decide. No owner question is needed unless the manager wants one.

- **What Auto-merge does when it cannot name the body file** (`next.sh report pr-<n> merge-body` exits non-zero or prints no path). Options:
  - (a) Skip the merge and log `merge-failed`. This needs the ticket to permit an edit to the Decline line `merge-failed` bullet and to the class preamble at `manage.md:1364`, for example "`merge-failed`: `gh pr merge` exited non-zero for a reason other than a permission denial (Failed merge), or no merge body file could be named (detail `no merge body file`)". Batch gate step 5's "or whose merge fails" must cover it too.
  - (b) A new decline class.
  - (c) Merge with `--subject` only.
  The spec must also say whether the body file is named before `gh pr ready`. If it is named after, a skipped merge leaves the PR un-drafted, like a Failed merge (`:1307-1308`).
- **The same decision for a failed `gh pr view <n> --json title` read at merge time.** The prose does not say what happens when there is no title to pass as `--subject`.

## Acceptance criteria

1. (respec 1) Prose-only record: **pass**. Implementer report 7 quotes the base prose (`commands/manage.md` Auto-merge at aa5e663: no subject or body) and the changed prose. On the example input, the changed rule gives the subject `chore: trim drive log` with no ` (#<n>)`, `Source: GitHub issue`, `Pipeline: standalone` (milestone `none`, not Docs), and drops `Fixes #86` (the summary skips the issue line). The record discriminates.
2. (respec 2) Step 4 `--title "<badge> <text>"`, badge by Type, highest wins feat > fix > chore > docs, text rules, no id: **pass** (`tech-lead.md:129`, `:142-146`).
3. (respec 1, 2) Update PATCH rewrites the title in the same call; a new task's title is set only at create: **pass** (`tech-lead.md:137-139`). The failure sentence that follows is finding 1.
4. `rebase` passes neither flag; `squash`/`merge` pass both: **pass** (`manage.md:1298-1300`). Finding 2's option (c) would break this.
5. Pin and `--admin` kept; no qualification, pin, failed-merge, or decline rule changes meaning; a PR without the badge still merges: **fail**. Pin, `--admin`, and the badge-less merge pass (`manage.md:1297-1298`, `:1324-1325`). The `next.sh`-failure clause stretches `merge-failed` past its definition (finding 2).
6. (respec 1) No ids, PR numbers, `#<n>`, or factory paths in the subject or body; an empty `Source` omits the line; distinct kinds listed once: **pass** (`manage.md:1328-1339`).
7. (respec 1) The derivation of each body line is stated: **pass** (`manage.md:1327-1337`).
8. (respec 1) Body file under `$PROJECT_DIR/reports/` as `pr-<n>-merge-body-<k>.md` (not matched by `pr-*-stale-body-*.md`; also checked `scripts/drive-loop.sh:88` and `manage.md:1021`), removed after the call on success and failure: **pass**.
9. (respec 1) The common.md no-PR-number rule is unchanged (not in the diff), and the grep-found statements agree: **pass** for the title, merge-line, and commit-content statements (`manage.md:386-387`, the Batch gate step 5 merge wording aside, which is finding 2). My own grep of agents, commands, pipelines, references, README.md, docs, templates, and scripts found no other PR-title or merge-command statement, and only tech-lead creates PRs.
10. `commands.lint` passes: **pass** (rc 0; shellcheck present and clean).
11. No INVARIANTS.md regressions: **fail** (Rules agree across agents, findings 1 and 2).

Chore check: no pre-existing test changed; no owner-visible product behavior beyond commit and PR text. Passes.

## Invariants touched

- Rules agree across agents: **does not hold** (findings 1 and 2).
- Merging stays gated: **holds**. The diff only adds arguments to the existing `gh pr merge` and `gh pr create` calls; there is no new create, ready, or merge site.
- Plugin paths stay portable: **holds** (`${CLAUDE_PLUGIN_ROOT}/scripts/next.sh`).
- State upgrades are never skipped: not touched (no REPO.md field or state format change; the merge-body file is transient and outside any reader's glob).

## Bot reconciliation

No `reviewBot` block in REPO.md; section skipped.

## Non-blocking notes

- `manage.md:1337`: "the co-author trailer your commit attribution gives, when it gives one" hedges the ticket's unconditional "The co-author trailer". This is acceptable, since the manager's trailer comes from its session attribution.
- `-F title="<PR title>"` (`tech-lead.md:137`): `gh api -F` type-converts `true`/`false`/`null`/integers and reads `@file`. A badged title can never be one of those, so there is no impact today. `-f title=` would be the safer form if the badge ever becomes optional.
- Implementer report 7 says a full acceptance suite run (background task bf9zp8m3t) was started and could not be stopped. The manager may want to confirm that nothing from it is still running.
- The CHANGELOG entry matches the branch diff (LESSONS rule re-read). It does not mention the `next.sh`-failure path, which is fine while that path is in question.

## Coverage

- Files reviewed: `CHANGELOG.md`, `agents/tech-lead.md` (steps 2-6, PR body, Report back), `commands/manage.md` (Commits, Batch gate step 5, Stale PR body, Auto-merge in full).
- Cross-checked: `scripts/next.sh` (usage and exits), `scripts/allow.sh` (the `next.sh` and `gh pr merge *` rules cover the new calls; the Write tool is allowed under the factory dir), `scripts/drive-loop.sh`.
- Review checklist: Every diff (no REPO.md field change, so no migration needed; CHANGELOG present; `${CLAUDE_PLUGIN_ROOT}` used; cross-agent grep done) and Engine prompts (traced: the manager runs `next.sh`, writes and removes the file, and reads the title; tech-lead sets the title; works headless) applied.
- No UI (`commands.preview` empty), so no UI inspection. No tests in the diff. No LSP needed (prose).

# ENG-045 review 1

Verdict: **APPROVE**
Branch: eng-045-agent-task-sync-own-commit-check, tip 9dcffd894fa8fcb6f548ee7ac316fe2ac264708f, base origin/main (full review, not delta).
Type: Chore (prompt text only).

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

1. implementer.md and docs.md take the pre-call record, run the check, and stop as `blocked` naming the branch, pre-call tip, and that the sync changed its own commits (failed check defined in common.md as unequal lists or a failed list command); acceptance-test.md and debugger.md have no diff. **pass** (agents/implementer.md:46-49, agents/docs.md:34-37; `git diff --stat` on both agent files is empty).
2. common.md skips: checkout did not exist, no `origin/<branch>` before the call, tip did not move; a list command can fail the check only when `origin/<branch>` existed before. **pass** (references/common.md:105-109).
3. The pipeline appears in references/common.md and in no file under agents/ or commands/; manage.md steps 1 and 4 point to the common.md definition. **pass** (grep: only references/common.md:99; commands/manage.md:772-774 and :846-847 ("as in step 1", which points to common.md)).
4. manage.md still states the recorded-head skip, the human-stop with Needs you naming the branch, and dependents leaving the batch. **pass** (commands/manage.md:784-788).
5. Patch-id context-line note is in common.md. **pass** (references/common.md:110-111; removed from manage.md).
6. No doc or prompt says that only the manager checks own commits. **pass** (grep "only the manager" over docs/, README.md, pipelines/, agents/, commands/, references/ finds only common.md:231 on TASK-GRAPH.md; agents/tech-lead.md:108-113 describes the manager's sync without "only" and still reads correctly).
7. scripts/checkout.sh and its acceptance tests unchanged; pre-existing tests keep their assertions. **pass** (`git diff --stat origin/main...HEAD -- scripts tests` is empty).
8. CHANGELOG.md `## Unreleased` has an entry. **pass** (CHANGELOG.md:5-9).
9. No INVARIANTS.md regressions. **pass** (below).

Chore check: no pre-existing test assertion changes (no test files in the diff). The only owner-visible change is the new stop, which the ticket allows. The manager's behavior is unchanged in practice. The one new generic skip the manager now inherits (no `origin/<branch>` before the call) cannot apply to its syncs: it syncs only open-PR tasks, and after each push it runs `checkout.sh task` (tech-lead.md:112-113), so the checkout always holds `origin/<branch>`.

## Invariants

- Rules agree across agents: **holds**. Every statement of the own-commit check (common.md, implementer.md, docs.md, manage.md steps 1 and 4, tech-lead.md:108-113, CHANGELOG) agrees. "Pre-call tip" in common.md and "pre-sync tip" in manage.md are tied together explicitly (manage.md:774). implementer and docs return `blocked`, a status manage.md:418 already accepts from them.
- Merging stays gated: **holds** (no gh calls added).
- Plugin paths stay portable: **holds** (no new plugin paths; common.md is referenced by name, as the surrounding text already does).
- State upgrades / No owner answer is lost: paths not touched.

Doc claims checked against the code:
- common.md:105-108 "the script replays only onto an `origin/<branch>` the checkout held before the call, so no local commit can be rewritten then". This is true: `guard_replay` exits 4 on an empty `prev` (scripts/checkout.sh:405), and `prev` is the checkout's pre-fetch `origin/<branch>` (:523). Without `prev` the remaining moves are ff (keeps local commits) and reset, which runs only when no local-only commit lacks a patch-identical commit on origin (:391-396), so no content is lost.
- common.md:91-93 "can rebase ... which rewrites or drops them": matches `decide_reconcile`/`replay` (:373-426).
- CHANGELOG.md:5-9: each claim matches the diff.

## Linter

`commands.lint` run in the scratch checkout: exit 0, no output (shellcheck ran; no scripts changed).

## Bot reconciliation

REPO.md has no `reviewBot` block; skipped.

## Non-blocking notes

- A failed own-commit check is reported after the replay already happened, so the task checkout holds the rewritten branch. manage.md:507 resumes a `blocked` task from the existing branch once the user reports the problem fixed. On that rerun `prev` now equals the new origin and the tip does not move, so the check is skipped and the implementer continues on the rewritten commits unless the human restored the pre-call tip. This matches the manager's human-stop (also post-replay) and the ticket asks for no restore step. Also, manage.md:418 labels implementer `blocked` as "(missing prerequisite)", which this stop (like the existing non-zero-exit stop) is not. Both are worth a BACKLOG item if the owner wants the restore instruction spelled out.
- CHANGELOG.md:9 says manage.md "keeps only the manager's extra skip and human-stop"; it also keeps "dependents leave the batch", which can be read as part of the human-stop. Fine as written.

## Coverage

Reviewed: references/common.md, agents/implementer.md, agents/docs.md, commands/manage.md (Batch gate steps 1, 4 and the status table), CHANGELOG.md, agents/tech-lead.md push step, scripts/checkout.sh `decide_reconcile`/`guard_replay`/`reconcile`/`cmd_task`/`reconcile_existing`. Grepped agents/, commands/, pipelines/, references/, docs/, README.md for own-commit, pre-call, pre-sync, patch-id, "only the manager", and `checkout.sh task` callers (acceptance-test.md and debugger.md are correctly left unchanged per ticket Scope; rebase.md uses "own commits" in its own unrelated sense).
REPO.md Review checklist: applied Every diff and Engine prompts. The pre-call record needs the task checkout path before the call, and implementer.md and docs.md give it (`$FACTORY_DIR/<worktreeRoot>/<branch>`). It runs in a headless drive pass.
No REVIEW.md at the repo root. LESSONS.md has one entry (Paths scripts/**, migrations/**), which does not apply. No UI; inspection not applicable (`commands.preview` empty). Milestone `none`, so no design doc.

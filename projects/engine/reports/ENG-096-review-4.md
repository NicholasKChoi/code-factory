# ENG-096 review 4

Verdict: **APPROVE**

Branch eng-096-open-pr-pass-step-5-failed-merge, tip 5ce7e88def6b11915a677d39e7fad5c7701d124d, base origin/main. Full review (not delta mode).

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

- Step 5 covers a preparation failure and a failed merge, logged and listed per Auto-merge (Decline line): **pass**. commands/manage.md:1010-1012 ("a candidate that does not qualify, or whose commit message preparation or merge fails, is logged and listed per Auto-merge (Decline line)") matches Batch gate step 5 (manage.md:1231-1233) and Decline line's `merge-failed` class (manage.md:1399-1400, 1413-1417).
- Step 5 does not say a failed-merge PR keeps its state; a non-qualifying or preparation-failed draft stays a draft: **pass**. manage.md:1012-1015 limits "keeps its current state" to those two cases and says a failed-merge PR "already ran `gh pr ready`, so it is ready for review and open; the pass does not re-draft it", which agrees with Auto-merge manage.md:1363-1366 and the preparation-failure bullet manage.md:1351-1353.
- Chore, no behavior change, only the two files: **pass**. `git diff --stat origin/main...HEAD` shows CHANGELOG.md (+3) and commands/manage.md (+6/-3) only. No test file changed. The change is wording only; no step, condition, or call was added.
- CHANGELOG `## Unreleased` bullet: **pass**. Each clause in it matches the diff.
- No INVARIANTS.md regressions: **pass** (see below).
- bash -n / shellcheck / acceptance: **pass** for lint (I ran `commands.lint`: exit 0, shellcheck present, no output). For acceptance I relied on the implementer's record (431 tests OK) and did not run it myself, per my role. No script changed.

## Invariants

- Rules agree across agents: **holds**. I grepped agents/, commands/, pipelines/, references/ and docs/ for the open-PR pass, "re-draft", and the decline handling. The only other statements are Auto-merge (manage.md:1316-1425) and Batch gate step 5, and both agree. Step 3 (whose checks-evidence output is the detail of the step 5 decline reason) and the opening paragraph (empty `maxMergeRisk` skips steps 2-5 and logs no decline line) do not contradict the new wording. pipelines/retro.md:13 only names the pass.
- Merging stays gated: **holds**. No gh pr create, ready, or merge call was added. The new sentence describes the `gh pr ready` that Auto-merge already ran.
- Plugin paths stay portable: **holds**. No path was added.

## Spec checklist

Engine invariants items: the rules agree (above), and no new gh pr calls were added. The remaining items do not apply: no Key surface names changed, no out-of-scope work was done, no open question was answered, and no names were introduced.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Doc claims checked

All three implementer Doc claims match the cited Auto-merge text (lines 1351-1353, 1363-1366, 1390-1417). Shipped-artifact hygiene holds: there are no ticket ids or factory pointers in the diff or the commit message.

## Non-blocking notes

- The step label is still **Not qualified** even though the step now also covers preparation and merge failures. Batch gate step 5 is labelled **Auto-merge**, so this is not a contradiction. Renaming the label was outside the ticket's scope.
- This is pre-existing and outside this ticket's scope (Auto-merge is out of scope): Auto-merge does not say which decline class or state applies when `gh pr ready` itself fails (not a permission denial) after preparation succeeded. Its only mention is the `clean` call at manage.md:1347-1349. A later ticket that edits Auto-merge could settle it.

## Coverage

- Reviewed: commands/manage.md (Open-PR pass in full, Batch gate step 5, Auto-merge in full, Handoffs decline paragraph) and CHANGELOG.md.
- REPO.md Review checklist: I applied Every diff and Engine prompts. No REPO.md field or state format changed, so no migration was needed. The Scripts, Bot, and Hook sections do not apply.
- UI inspection: skipped, because the diff has no UI and `commands.preview` is empty.
- REVIEW.md: absent at the repo root.
- LSP: not applicable (prose only).

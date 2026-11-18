# ENG-095 spec gate (report 2)

Verdict: NEEDS_SPEC

Read at origin/main: commands/manage.md, tests/acceptance/test_merge_message.py, tests/acceptance/test_manage_next_calls.py, scripts/merge-message.sh, INVARIANTS.md.

## Gaps

1. Scope / criteria 1 and 3 - "closed" has no hook in reconcile - Scope says to clean "when the batched PR read finds a tracked PR merged or closed, in addition to the existing merged handling". `Mode: run` step 0 Merges handles only "Merged -> integrated"; no closed-PR handling exists in that step. It also reads PRs only when the base tip moved. Otherwise it makes one `gh pr list` call "for un-drafted PRs". A PR closed unmerged does not move the base tip. The sub-step also does not say whether `gh pr list` is run with `--state all`. An implementer must guess one of three things: where a closed PR is detected, whether the unmoved-tip branch also cleans, and what reconcile does with a closed PR's `openPRs` entry. Out of scope forbids "any other edit to Merges or reconcile handling", so they cannot add detection. Proposed fix: choose one.
   - (a) Narrow the ticket to merged PRs. A merge needs a moved base tip, so the existing batched read already covers it. Criteria 1 and 3 then drop "closed".
   - (b) Keep closed. Scope then states which read reports a closed tracked PR, including in the unmoved-tip branch, and what reconcile records for it (the `openPRs` entry), so "records as closed" refers to something that exists.
   Either way, state the trigger as "each tracked PR the reconcile read reports merged (or closed, if kept)" and state it once.

2. Scope / criterion 2 - test placement - Scope says to add the pin "beside the existing `PROSE` pins on the Auto-merge section". `PROSE`, `prose_problems`, and `AutoMergeProseTest` are checked only against the `### Auto-merge` section (`AUTO_MERGE`). The new instruction lives under `## Mode: \`run\``, so a row added to `PROSE` fails against the current text. Criterion 2 correctly says "inside the reconcile section". Proposed fix: say the pin is a separate table or test keyed on the `## Mode: \`run\`` heading via `manage_sections()`. It reuses the file's `CLEAN` constant and `norm`, and has a dropped-phrase case like `test_each_dropped_phrase_is_missing`. The pin must also check that the phrase sits in step 0 and not elsewhere in the section.

## Checked and fine

- Scope files exist; `clean` removes only `pr-<n>-merge-body-<k>.md` and exits 0 when none exist (script lines 57-70). Its stdout path line on failure matches "naming the path the script printed".
- Auto-merge's own `clean` call and its `issue:` wording exist as the ticket describes. The reconcile after an auto-merge will clean a second time; this is harmless because `clean` is idempotent.
- The drive open-PR pass runs `run` step 0 "exactly as `run` does it" (manage.md line 970), so no second edit is needed.
- Invariants: touching manage.md is adjacent to "Rules agree across agents" and "Merging stays gated"; the ticket names both and adds no `gh pr create`, `ready`, or `merge`. Risk `standard` is right: no criticalPaths item or strong-model trigger. Size, Depends-on, On merge, Unverified assumptions (none is right: no external service behavior is faked), diagrams, input validation, and docs are all fine. No other open ticket overlaps. Existing tests are unaffected: the addition does not touch Auto-merge text or any `REQUIRED` entry.

## Notes

- Criterion 3 ("states the PR number the call is made for") is met by `<n>` in the command and needs no separate assertion.
- The TASK-GRAPH row title says "merged PR's merge-body file" while the ticket title says "merged or closed"; align them once gap 1 is settled.

# ENG-034 spec gate 1

**Verdict: NEEDS_SPEC**

Read at origin/main (95c4177): agents/tech-lead.md (steps 3-6, Blockers found, Report back, description), commands/manage.md (Batch gate step 4, Auto-merge, headSha), INVARIANTS.md, TASK-GRAPH.md.

## Gaps

1. **Scope / criteria 4 (Auto-merge eligibility has no mechanism)** - The ticket says a PR whose rewrite failed is "not eligible for Auto-merge until a tech-lead run rewrites it", but the Auto-merge section (manage.md ~814) defines qualification by a closed list of conditions, and none can express this. The manager has no recorded marker, because the row, checkpoint and headSha carry nothing about body staleness. The babysit GREEN path (manage.md ~870) merges "if it qualifies under Auto-merge", so a sentence confined to step 4 does nothing. The implementer would have to invent a field or condition. Fix: state where the failure is recorded (for example a `needs-you:` line on the PR, which the Auto-merge list already excludes with "no human-stop or `needs-you:` line is open on it"), and when it clears. This ties into the existing condition without a new field.
2. **Scope / criteria 4 ("until a tech-lead run rewrites it" is unreachable)** - Batch gate "Skip a task whose open PR's recorded head equals its branch tip" (manage.md 803). The pushed head is recorded as `headSha`, so the next pass skips the task, and no tech-lead run ever launches to rewrite the body. The same applies to the rewrite-succeeded case being fine, but the failed case is stuck. Fix: say how a body-only retry is triggered (for example the manager relaunches tech-lead for that update, or surfaces the failed PR under Needs you for the owner to fix), and that step 1's skip does not apply. If step 1 must change, note that sibling tickets (ENG-031/033) edit it and decide the ordering; if the owner's choice is needed, mark it `owner`.
3. **Criterion 5 (vague)** - "Neither file claims 'no PRs opened' in a way that contradicts..." has no observable outcome. The report verdict string `NEEDS HUMAN REVIEW - no PRs opened` is kept at tech-lead.md step 3, and "no PRs opened" also appears in Blockers found. Fix: "tech-lead.md step 3 states the verdict keeps the `no PRs opened` wording and that it means no PR was created, and its Blockers-found 'push nothing' paragraph is unchanged because nothing was pushed there."
4. **Scope, Docs** - The front matter statement "with blockers it pushes and opens nothing" is about the pre-push blockers path and stays true. Say that explicitly and require the `description` to mention the partial-push body rewrite only if needed, rather than "keep it true or adjust it". Pick one. Minor.
5. **Criterion 6 (ordering with siblings)** - manage.md step 4 is also edited by ENG-031/033 (per the ticket's own note). That is fine if the hunk stays one sentence, but gap 1 or 2 may widen it past the single-sentence limit in criterion 4. Reconcile: either allow the Auto-merge section edit, or drop the "touches only that sentence" criterion.

## Notes

- Grounding passed: the tech-lead steps 3 and 5, manage.md step 4 non-ff sentence, and `tests/acceptance/test_push.py` (script only; no test asserts these prompts) all match the ticket's description.
- Invariants, risk (high, as it touches the merge gate), diagram, On merge, Unverified assumptions (the `gh api` PATCH is already used by step 5) and LOC estimate look fine.
- Changelog criterion is fine as a rule.

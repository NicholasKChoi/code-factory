# ENG-086 review 10

- Branch eng-086-stale-body-path-by-script, tip a0d25b2b5712f7ce0e46eb53d4a220bc06fc92dd, base origin/main (full review of the whole branch: 3b22d63, a0d25b2)
- Verdict: **APPROVE**

## Blocking findings

None.

## Spec gaps

None. Review 4's gap (no manager record for an unsaved failed rewrite) is closed by the Re-spec 1/2 scope, and the branch implements that scope.

## Acceptance criteria

- [pass] Test fails at base: `test_tech_lead_takes_the_stale_body_path_from_the_counter` (tests/acceptance/test_manage_next_calls.py:103-107). At base the step section lacks the `... report pr-<PR number> stale-body`` call and holds "next free number" and "Its first line is", so `missing` and both `assertNotIn` fail. Implementer 9 records the branch test file run at base 1d2460b: 21 failures, including this test on the missing counter-call row.
- [pass] Moved-text break: `test_a_tech_lead_item_moved_to_another_section_is_missing` (:109-116) asserts each row's text is present first, moves it to `## Load` (which exists, tech-lead.md:14), and asserts exactly that row's `why` is missing. The four TECH_LEAD_REQUIRED texts are distinct, and none is a substring of another.
- [pass] Failed-call statement: tech-lead.md:97-98 "When that call exits non-zero or prints no path, write no file and report the failed PATCH with the call's exit". Pinned by the second TECH_LEAD_REQUIRED row.
- [pass] (respec 1) "The saved file's first line is `<!-- stale-body head: <SHA> -->`" (tech-lead.md:98-99) is pinned by a row, and `assertNotIn("Its first line is")` covers the old text. The facts are kept: the full SHA pushed, and the rest of the file is the body.
- [pass] (respec 1) Report not-saved case: tech-lead.md:105-106, pinned by the fourth row.
- [pass] (respec 1) Unsaved scenario. manage.md:1174-1176 (step 4) logs the unsaved line when tech-lead returns. Lines 1252-1255 give the line form under the once-per-file rule with key `unsaved`; it blocks Auto-merge through the open-`needs-you:` condition (1289-1290), class `gate` (1339). Line 1256 gives the closing form. The open rule (1266-1267) names `unsaved`. The sweep skip is at 1248-1249. Rows for the line form, the closing form, and the sweep skip sit in `## Batch gate`, and the existing moved-text test loops over them. Each row's text appears once, and the texts are distinct.
- [pass] (respec 2) State read: manage.md:1260-1264 reads `gh pr view <n> --json state` at each check point, including Batch gate entry with or without a file, and closes the line `merged`/`closed` with no PATCH. The Final summary sweep is read-only and does not read the PR (1249-1250, 1263-1264). The required-text row is in `## Batch gate`.
- [pass] (respec 1) No manage.md sentence says a failed rewrite always leaves a file, or that the file is the only record. 1208-1213 narrows both to a saved rewrite. The Auto-merge "no stale-body file exists" bullet (1291) stays true as one condition among several.
- [pass] No doc says tech-lead picks `<k>` or that `<k>` counts per PR from 1. Grep of `stale` across agents/, commands/, references/, pipelines/, docs/, README.md: only tech-lead.md and manage.md mention it. manage.md:1210-1211 states the shared counter, and "keep the highest `<k>`" (1219) stays true on that counter.
- [pass] Pre-existing tests keep their assertions. `missing()` only gained a defaulted `required` parameter, and REQUIRED only gained rows.
- [pass] CHANGELOG.md `## Unreleased` entry (lines 5-12). I reread it against the whole branch diff: each clause matches, including the unsaved record, its closures, the state read, and the sweep skip.
- [pass] No INVARIANTS.md regressions (below).

## Invariants touched

- Rules agree across agents: **holds**. tech-lead.md (save path, failed-call rule, the report's saved or not-saved case) matches manage.md step 4 and Stale PR body / Unsaved rewrite. The open-PR pass (manage.md:979-981), Final summary Needs you (356-357), the Decline repeat rule (1357), and Final summary merge records (361-364) read the open rule and the `resolved: PR #<n> <file> (merged|closed)` form. With `unsaved` in the `<file>` slot they remain consistent.
- Merging stays gated: **holds**. No new gh pr create, ready, or merge call. The unsaved line adds a block, not a path.
- Plugin paths stay portable: **holds**. The new call uses `${CLAUDE_PLUGIN_ROOT}`.
- State upgrades: not touched. The run-log line kinds are prose conventions, not a REPO.md field or state dir layout. next.sh already counts any kind.

## Checks run

- spec-checklist: the cross-agent agreement item holds (above). The `${CLAUDE_PLUGIN_ROOT}` item holds, and so does the no-new-merge-call item. Nothing Out of scope was built: no next.sh change, no report-path.sh, no drive-loop change. No invented constants.
- Bug regression record: present, on the named assertion.
- LESSONS (script call in a prompt): next.sh stdout and exit codes are in its header (scripts/next.sh:5-25). The caller's action on non-zero or empty output is stated. allow.sh already allows `next.sh` (review 4). id `pr-<n>` with kind `stale-body` fits next.sh's `<id>-<kind>-<n>.md` form. A longer PR number such as `pr-12-...` does not count for `pr-1` because a kind must start with a letter.
- LESSONS (CHANGELOG reread): done.
- Lint (`commands.lint`, via run.sh): exit 0, no output.
- Review bot: REPO.md has no `reviewBot` block, so this was skipped.
- UI inspection: not run. `commands.preview` is empty and the diff has no UI.
- REPO.md Review checklist: Every diff (no REPO.md field changed, no migration needed, CHANGELOG entry present, plugin-root paths) and Engine prompts. Each new step is traced to the manager. It reads tech-lead's report, the run logs, and `gh pr view`, and the board/handoff route covers the owner closure: Handoffs files the open line, and a "Done" answer is the board answer that logs `replaced by owner`. No step needs input its launch lacks. Scripts, Bot, and Hook sections: not touched.
- Conventions: the new test pieces mirror the file's existing manage.md table and moved-text tests (test_manage_next_calls.py:90-101). Prose follows the neighbouring Stale PR body paragraphs.

## Bot reconciliation

None: there is no review bot configured.

## Non-blocking notes

- agents/tech-lead.md:105-107: the edited sentence still ends "so the manager can record those heads and retry the failed bodies". An unsaved body has nothing to retry; the manager logs the unsaved line instead. Suggested text: "so the manager can record those heads and retry the saved bodies or log the unsaved ones (manage.md Batch gate, Stale PR body)".
- commands/manage.md:1274: the once-per-file rule says "while the file stays". For an `unsaved` line it would read better as "while the line stays open".
- commands/manage.md:1176, 1267, 1272 run well past the file's ~100-column wrap. This is cosmetic.
- tests/acceptance/test_manage_next_calls.py: review 4's note still applies. If a third prompt file gets rows, fold the per-file tests into one loop over (loader, table, spare heading).

## Coverage

Reviewed: the whole branch diff; agents/tech-lead.md step 3 and Report back; commands/manage.md Final summary, Handoffs, Open-PR pass, Owner answers, Batch gate step 4, Recorded PR head, Stale PR body, Unsaved rewrite, open and once-per-file rules, and Auto-merge (conditions, decline classes, repeat rule); the scripts/next.sh header and argument checks; tests/acceptance/test_manage_next_calls.py in full; CHANGELOG.md. I ran no acceptance tests (acceptance-test's role). I judged the test behaviour by reading it and from implementer 9's base-run and mutation records.

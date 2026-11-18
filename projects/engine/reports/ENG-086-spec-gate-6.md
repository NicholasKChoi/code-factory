# ENG-086 spec gate 6

Base: origin/main (manage.md Stale PR body, Auto-merge; agents/tech-lead.md step 3 read). Branch tip 3b22d63 not re-read beyond the log.

**Verdict: NEEDS_SPEC**

## Gaps

1. Testable criteria / closure by merge or close - the `merged` and `closed` closures of the `unsaved` line say "the PR found merged or closed at a check point that reads the PR". Today's check points read the PR only per stale-body file ("the checks below run for every file present"; Auto-merge reads it when it considers the PR). An `unsaved` item has no file, so no existing check point reads its PR. An implementer must guess whether the Batch gate entry and the Final summary read each PR that has an open `unsaved` line. Without such a read, a PR the owner merges or closes by hand keeps an open line forever, stays under Needs you, and the criterion cannot be confirmed by a required-text row. Proposed fix: add to Scope that at each Stale PR body check point the manager reads `gh pr view <n> --json state` for each PR with an open `unsaved` line (including the Batch gate entry, whether or not any file is present), and closes it `merged` or `closed` with no PATCH. The Final summary sweep stays read-only (it reads no PR and closes only file-deleted lines, and skips `unsaved`), so a merge or close is picked up at the next check point or Auto-merge consideration. Add a required-text row in `## Batch gate` for that read.

## Checks that passed

- Grounded scope: tech-lead.md failed-PATCH step, manage.md Batch gate step 4, Stale PR body, Open and Once-per-file rules, sweep, Final summary, and test_manage_next_calls.py (REQUIRED, TECH_LEAD_REQUIRED pattern) exist; the quoted phrases "The file, not a run-log line, is the record" and "Tech-lead saves one when a body rewrite fails" match the base.
- Closures `resolved: PR #<n> unsaved (...)` fit the existing `resolved:` form, the Decline-line repeat rule (`(merged)`/`(closed)` lines), and the open rule keyed on PR and file.
- Auto-merge: an open `needs-you:` line already blocks it (condition 2), and `gate` is the right decline class (a stale-body file does not exist, so `stale-body` does not apply).
- Invariants named (Rules agree across agents, Merging stays gated) are the right ones; Risk `standard` is right (no criticalPaths symbol, prompt prose and test rows).
- No scripts or bot code parse `needs-you:`/`resolved:` lines; drive-loop's glob on `pr-*-stale-body-*.md` is explicitly out of scope and unaffected.
- No state-format or REPO.md change, so no migration is needed. Docs: the `<k>` and "file is the record" fixes are in Scope; grep found no other doc stating either.
- No throwaway overlap and no open questions.

## Notes

- Closure by the owner ("replaced by owner" via message or board answer) depends on the manager noticing the answer; this is the same route as other owner-answer closures, so it is acceptable.
- Criterion "a test or the section check pins that statement" for the failed-call rule is loose; naming the `TECH_LEAD_REQUIRED` row (already in Scope) as the pin would tighten it.

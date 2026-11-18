Verdict: NEEDS_SPEC

Read at origin/main (after fetch): scripts/next.sh, scripts/checks-evidence.sh, scripts/allow.sh, tests/acceptance/test_allow_coverage.py, commands/manage.md (Auto-merge, Failed merge, Decline line, Stale PR body, Batch gate step 5), agents/tech-lead.md steps 3-6 and the PR body template, templates/REPO.md `autoMerge.method`, the engine PROJECT.md and TASK-GRAPH.md, spec-gate-10. The ticket branch was not read.

## Gaps

1. Testable criteria (item 2) - the no-id property contradicts other parts of the ticket. Three conflicts:
   - Criterion "No-id property" says that over a fixture whose titles hold ticket ids and `#<digits>`, neither the file nor stdout holds them. But `subject:` is "the title exactly as read", and the `subject:` line is on stdout. A title holding an id either reaches stdout or breaks the "exactly as read" criterion.
   - Scope says stdout holds no PR number. The preparation-failure line is `#<pr>: <step> failed: ...`, which holds the PR number.
   - The Summary skip rule drops only `#<digits>` lines, the issue line and `<idPrefix>-<digits>` lines. The property says Q-numbers and factory paths in the Summary never reach the file. Nothing in the skip rule removes a `Q108`, an `M1`, or a line naming `CONTEXT.md` or `.claude/code-factory/...`. An implementer must either guess the wider rule or fail the property.
   Proposed fix: state the property over the file and over stdout except the `subject:` line (the title is passed as read; tech-lead's title rule keeps ids out, and an owner edit is the owner's) and except the `#<pr>:` prefix of an exit-1 line. Widen the Summary skip rule to the tokens the property names (a `Q<digits>` token, a milestone id `M<digits>`, a factory-file name or path such as `.claude/code-factory`, `CONTEXT.md`, `INVARIANTS.md`, `PROJECT.md`, `TASK-GRAPH.md`), or narrow the property to what the skip rule removes.

2. Untested hotspots (item 16, risk `high`) - the manager-side decisions on the Auto-merge path are met only by reading. The script's logic is now tested. The prose decisions around it are pinned by criterion "The Auto-merge prose" (exit 0: ready then merge, with `--subject`/`--body-file` exactly when printed, `clean` after the merge on success and failure and after a failed or denied ready; exit 1: neither call, state kept, `merge-failed` logged with the script's line; denial: permission paragraph). The only test is the prose check, which fails on (a) no `prepare` call, (b) `prepare` after `gh pr ready <n>`, (c) no `clean` call. None of these fails when:
   - the merge line loses `--subject`/`--body-file` (an unmessaged squash would merge);
   - the exit-1 branch is dropped or still readies;
   - `clean` runs before the merge call or is missing on a branch;
   - the denial paragraph stops naming `merge-message.sh`.
   Each is a concrete failure where a defect merges a PR with the wrong message or leaves the PR in the wrong state, and a revert of a merge does not undo it. Review reading the prose does not count.
   Proposed fix: extend the prose check in `tests/acceptance/test_merge_message.py` to assert, within the Auto-merge section: the `gh pr merge` command line (or the sentence next to it) names `--subject` and `--body-file`; the `clean` call appears after the `gh pr merge` call; the section states that a non-zero prepare exit runs neither `gh pr ready` nor `gh pr merge` and logs `merge-failed`; the permission paragraph names `merge-message.sh`. Use anchored phrases, and add a mutation per assertion in the implementer's report. Do not move the ready/merge calls into the script: that would put `gh pr ready` and `gh pr merge` under scripts/ against the Merging stays gated invariant, so prose-with-a-text-check is the right place.

3. Unverified assumptions (item 15) - `gh pr view --json body` returns a body an owner edited on the web as stored, which GitHub commonly stores with `\r\n` line endings. The script parses `## Summary` and the bold tier of `## Merge risk` line by line, and an unstripped `\r` would fail the tier match (exit 1 on every owner-edited PR) or leak `\r` into the file. Not listed, and no criterion has a CRLF body. Proposed fix: add it to `Unverified assumptions` and require the script to treat `\r\n` as a line end, with one case in the Summary or Merge risk table using a CRLF body.

## Checks that passed

- Grounded scope: the Auto-merge merge line (manage.md ~1296), the ready-state sentence (~1302), Failed merge, Decline line preamble and `merge-failed` bullet, Batch gate step 5 ("or whose merge fails") and babysit GREEN wording exist as described. Tech-lead step 4 (`gh pr create --draft --base ... --head ...`, no title or body) and step 5 (`-F body=@<file>`) match the ticket. manage.md Stale PR body line 1210 says "(step 4)" while tech-lead.md puts the rewrite in step 3, so the correction is real. The method values are `squash | merge | rebase` (templates/REPO.md). `next.sh report pr-<n> merge-body` is a valid counter call (agent `merge-body` matches `^[a-z][a-z-]*$`) and its file name does not match the stale-body glob `pr-*-stale-body-*.md`.
- Docs: no README, docs/, references/ or pipelines/ file states the merge command line. The ticket's grep bullet and the Stale PR body fix cover the rest.
- Existing tests: `tests/acceptance/test_allow_coverage.py` derives calls from the prompts and the rules from a printed `allow.sh`, so the new call plus the `Bash(bash $scripts/merge-message.sh *)` rule pass without edits. Other tests name `checks-evidence` rules individually, not the rule count.
- Open questions: none. Q108 and the owner decisions on ids and the subject suffix are recorded.
- Invariants: the three listed are the right ones, and the script is read-only so it does not call `gh pr create`, `ready` or `merge`. No criterion contradicts them.
- Risk `high` is right (order of operations next to the irreversible merge; changes the `merge-failed` cross-component contract).
- Contracts and decisions: no design doc (Milestone `none`), no new schema; the widening adds no class. On merge `none` is valid. No migration: no REPO.md field or state format changes. Input validation: the script's inputs are CLI arguments of 4-5 fields and a flat text parse, no nesting.
- Size: about 190 LOC, under the cap. No overlap with an open ticket in TASK-GRAPH.md.
- Script test coverage: the criteria cover the rebase path, subject, Summary rules, `Source`, `Pipeline`, `Merge risk`, order and trailer, failures and `clean`, each with a named mutation.

## Notes

- A `Source` word match ("the word design", "review", "owner") should say whole-word, case-insensitive, so `reviewer` or `designer` do not match `review` or `design`. State the rule in the script header and give the table one row per word-boundary case.
- The `#<pr>: <step> failed` line is the detail a `merge-failed` decline logs; the repeat rule ignores wording, so changing a step name does not re-log.
- Out-of-scope findings: none.

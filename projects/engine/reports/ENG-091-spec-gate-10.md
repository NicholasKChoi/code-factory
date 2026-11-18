# ENG-091 spec gate 10 (re-spec 3)

Verdict: NEEDS_SPEC

Read at origin/main (aa5e663, after fetch): commands/manage.md (Auto-merge, Head pin, Failed merge, Decline line, Stale PR body, Batch gate step 5, babysit GREEN), agents/tech-lead.md steps 1-6, REPO.md, INVARIANTS.md, PROJECT.md strongModelTriggers, grep for `pr create` / `merge fail` across agents, commands, pipelines, references, scripts. The ticket branch was not read; its work is judged only by what the ticket says.

## Gaps

1. Risk (item 10) and untested hotspots (item 16) - Risk is `standard`, but re-spec 3 adds control flow to the Auto-merge path. A preparation step now runs before `gh pr ready`. A preparation failure skips both `gh pr ready` and `gh pr merge`. `merge-failed` is widened, which every caller's decline logging depends on. No merge may run without `--subject` and `--body-file`. That hits the PROJECT.md triggers "order of operations a result depends on" and "changes an existing public ... cross-component contract that current callers depend on". It also touches the irreversible merge guarded by the Merging stays gated invariant. The ticket should be `high` (ENG-088 set the precedent for a Batch gate control-loop change). At `high`, these hotspots have no failing test, because the ticket's criteria are prose-only and met by the implementer's report quoting prose and a reviewer reading it:
   - prepare-before-ready ordering, and no `ready` or `merge` after a preparation failure;
   - `--subject` and `--body-file` passed for squash or merge, and neither for rebase;
   - body-file content (the issue line and `#<n>` skipped, `Source:` reduced to a kind, `Pipeline:` derivation, no id or path left);
   - body-file deletion on every path, including written-but-no-merge-call.
   Proposed fix: move the decision into a script the manager calls, for example `scripts/merge-message.sh <PR> ...`. It reads the PR title and body (`gh pr view --json title,body`) and the graph rows and ticket files, writes the `pr-<n>` body file via the report counter, and prints the title. It exits non-zero on any preparation failure, which the manager logs as `merge-failed`. Add an acceptance spec under tests/acceptance (fixture.py, gh faked on PATH) with these cases:
   - Summary issue-line skipping;
   - `Source` kind stripping, including the omit-when-empty and multi-ticket distinct-kinds cases;
   - the three `Pipeline:` outcomes;
   - the no-id, no-`#<n>`, no-path property over the output;
   - the empty-title, counter-failure and write-failure exits.
   The prose keeps only the call, the `--subject`/`--body-file` pass, and the cleanup. Also set Risk `high`, and add the new script to Scope and LOC (the 55-line prose estimate then changes).

2. Correct as written (item 13) and unverified assumptions (item 15) - Scope step 4 adds only `--title` to `gh pr create --draft --base ... --head ...`. In a non-interactive run, gh as I remember it rejects `gh pr create` that has a title but no `--body` (or `--fill`). Base step 4 passes neither title nor body and nothing in the repo supplies one, so the existing command line is under-specified already. I did not run it, so this is hedged. The implementer would follow the ticket's literal command line. Proposed fix: step 4 passes `--title "<badge> <text>" --body ""` (step 5 then PATCHes the real body), or add the assumption to `Unverified assumptions` and have the implementer confirm it.

3. Docs (item 11) / Rules agree across agents - Scope says "step 3's rewrite on a non-fast-forward stop ... `commands/manage.md` Stale PR body says the same". At base, manage.md Stale PR body line 1210 says "(step 4)", while tech-lead.md puts the non-fast-forward rewrite in step 3. No Scope bullet tells the implementer to correct it. The grep bullet covers only title, merge command line and commit-message content. Proposed fix: add "correct manage.md Stale PR body's `(step 4)` to step 3" to Scope.

4. Open edge on the main path (item 3) - The preparation-failure list is the title read, the counter call and the Write. The body file's inputs are also read from the PR body (`## Summary`) and the ticket files. Not stated: what happens when the PR body read fails, when no `## Summary` exists, or when skipping the issue and `#<digits>` lines leaves zero lines. Proposed fix: a failed PR-body or ticket-file read is a preparation failure (named in the `merge-failed` detail). An empty Summary omits the summary lines and the PR still merges. If the script of gap 1 is adopted, these become test cases.

## Checks that passed

- Grounded scope: Auto-merge's merge line, Head pin, Failed merge, Decline line (class order, `merge-failed` last, repeat rule), the ready-state sentence at line 1302, Batch gate step 5 ("or whose merge fails", line 1194), babysit GREEN ("or its merge fails", line 1405) and tech-lead steps 3-5 all exist as described. No other file states the merge-fail wording (agents, pipelines, references, README grep is empty). The open-PR pass has no such wording at base, which the ticket already covers with "when its wording names merge failure".
- Testable criteria: other than the hotspots above, no stale counts or quoted function names. The criterion 1 example is an input, which is fine. Existing tests only mention `gh pr merge` and `gh pr create` as allow.sh rules (test_checkout.py), so they are unaffected.
- Open questions: none. Q108 is an owner answer for the type order, and the owner decisions on ids and the suffix are in the Context.
- Contracts: no new schema or contract name. The `merge-failed` widening is in Scope, with no new class.
- On merge `none` and the CHANGELOG entry are fine. No REPO.md or state format change, so no migration. No input-validation trigger.
- Invariants listed are the right ones. No criterion contradicts them; Rules agree across agents is the one gap 3 serves.
- No throwaway overlap: ENG-088 touches the Batch gate simplify path, not the Auto-merge merge line or `merge-failed`.

## Notes

- Verified from the base files that the manager supplies the stale-body wording and that the `Stale PR body file pattern` exists as `pr-<n>-stale-body-<k>.md`, so the new `pr-<n>` file name is distinguishable only if it does not end in `-stale-body-<k>`; the ticket says so.
- A ticket title containing an id or `#<n>` would put it in the PR title (noted by gate 6); the implementer should strip such tokens.

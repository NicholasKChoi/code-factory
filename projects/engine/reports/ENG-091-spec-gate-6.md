# ENG-091 spec gate 6

Verdict: READY

Read at origin/main (after fetch): commands/manage.md (Auto-merge, Stale PR body), agents/tech-lead.md (steps 3-6, PR body), REPO.md, INVARIANTS.md, tests/scripts grep for `gh pr merge|create`, `--title`, `--subject`.

## Gaps

None.

## Checks

- Gate-4 gap 1 (title text undefined): closed. Scope and criterion 2 now define the title as `<badge> <text>`, text from the ticket heading, highest-type ticket for multi-ticket PRs with graph-order tie-break. Tech-lead.md step 4 today passes no title (confirmed), and tech-lead already reads the PR's ticket files and graph rows (Issue line rule), so it has the inputs.
- Gate-4 gap 2 (mixed-type order unsourced): closed. The order is recorded as owner answer Q108 (run-20261117-2157.md: "answer: Q108 -> re-spec ENG-091 (order feat>fix>chore>docs)").
- Grounded scope: manage.md Auto-merge merge line (`gh pr merge <n> --<method> --match-head-commit <pin>`, `--admin`), Stale PR body pattern `pr-<n>-stale-body-<k>.md`, `next.sh ... report pr-<n> <agent>` and tech-lead step 5 `gh api ... -F body=@<file>` all exist as described.
- Existing tests: acceptance tests mention `gh pr merge`/`gh pr create` only as allow.sh permission rules (test_checkout.py); unaffected by prose edits.
- Open questions none; Decisions agree; On merge `none` is valid; no migration needed (no REPO.md or state format change).
- Risk `standard`: no criticalPaths symbol touched; prose only. Invariants listed are the right ones and no criterion contradicts them (only adds args to the existing merge).
- Unverified assumptions list the `--subject`/`--body-file`/PATCH `title` behaviors.
- Criterion 1's base-vs-changed prose record is the best available proof for prose-only work.

## Notes

- Edge: a ticket whose own title text contains an id or `#<n>` would put it in the PR title; the "no id" rule then conflicts with "text is the ticket title". Implementer should strip such tokens, same as the Source rule. Non-blocking.
- The "first one or two non-empty lines" Summary rule is a rule, not a stale number; acceptable.
- `allow.sh` comments about `gh pr merge` need no change (they name the command, not its arguments); the Scope grep covers confirming this.
